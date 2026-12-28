"""Software model only. No host I/O. Execute assembled firmware paths in a VM."""
from verify import *
from vm import CPU
from transfer import run
from faults import Fault

R=0x1232c8
G=0x1235ac
U=0x1090a8
CH=0x20020200
GAIN=1<<31
def mmcall(c,off,*args):
 m=dict(c.mm)
 writes=run(m,off,*args)
 c.mm.update((k,z) for k,z in m.items() if isinstance(k,int) and k>=0x10000000)
 return writes
class Rig(Fault):
 def __init__(self,initial=ff,hz=48000,state=4,warm=False):
  super().__init__(initial,0,'ok')
  self.c.mem[S:S+96]=bytes([0xcd])*96
  self.c.mem[TOP:S]=b'H'*32
  self.c.mem[B:B+384]=bytes([0xab])*384
  self.c.mocks.update({0x66c:self.setup,F+0x4bf8:self.send,0x10964-ILM:self.on_done})
  self.boot()
  assert self.mem[S:S+96]==bytes(96)
  self.c.mm={0x20003000:1<<23,0x20002074:0x21,CH+16:0,CH+24:0,0x20021008:0,0x20138008:3 if warm else 0,0x20131000:0xffff0000 if warm else 0}
  self.set(D,state);self.set(D+44,1);self.set(D+24,501 if warm else 0)
  self.set(R,hz);self.set(R+4,24)
  self.mem[R+34:R+36]=half(-15360)
  self.set(G+4,GAIN);self.set(G+8,GAIN)
  self.sent=[];self.flight=False;self.events=[];self.irq_count=0
 def set(self,a,n):self.mem[a:a+4]=word(n)
 def get(self,a):return int.from_bytes(self.mem[a:a+4],'little')
 def status(self):return [self.get(S+i) for i in range(0,64,4)]
 def read_nv(self,c):
  assert not c.csr&8
  assert c.r[18]==c.r[2]+(476 if c.r[11]==476 else 492)
  super().read_nv(c)
 def write_nv(self,c):
  assert not c.csr&8
  super().write_nv(c)
 def setup(self,c):
  assert c.csr&8==0 and not self.flight
  assert c.r[10:13]==[B,384,2]
  assert self.get(S+16)==3 and self.get(S+28)==0
  assert c.mm[CH+24]&65535>=c.mm[CH+16]&65535
  assert not c.mm[0x20021008]&4
  mmcall(c,0xe070,*c.r[10:13])
  assert [c.mm[CH+i] for i in (0,8,16)]==[B,0x20170024,383]
  self.events.append('descriptor')
 def send(self,c):
  assert not self.flight and not c.csr&8
  assert c.r[10:12]==[2,1] and self.get(S+28)==1
  assert mmcall(c,0x4bf8,2,1)[-1]==(0x20021000,0x40004)
  self.sent.append(bytes(self.mem[B:B+384]))
  self.flight=True;c.mm[CH+24]=0
  self.events.append('start')
 def on_done(self,c):
  p=c.r[10];assert p in (D,S+32) and c.r[11]==0x1235c4
  m={p:self.get(p),p+24:self.get(p+24)}
  m.update(c.mm)
  writes=run(m,0x10964,p)
  if writes:
   assert self.get(p)==1 and self.get(p+24)==499
   self.events.append('warm')
  self.set(p+24,m[p+24])
  c.mm.update(writes)
  self.irq_count+=1
 def irq(self,progress=383):
  if self.flight:assert self.mem[B:B+384]==self.sent[-1]
  self.flight=False
  # Stock DEFC acknowledges bit 2 before DF04.
  self.c.mm[CH+24]=progress;self.c.mm[0x20021008]&=~4
  self.c.run(0x500,stops=[0x50c])
  assert self.c.r[2]==TOP and self.c.r[1]==0x50c
 def tick(self,delta=0):
  self.c.clock=(self.c.clock+delta)&MASK
  csr=self.c.csr
  self.c.run(F+0x1ae8,D,E)
  assert self.c.csr==csr and self.mem[TOP:S]==b'H'*32
  if self.flight:assert self.mem[B:B+384]==self.sent[-1]
 def usb(self,n=48,pair=(0,0),delta=0):
  assert 0<n<=300
  self.c.clock=(self.c.clock+delta)&MASK
  self.mem[U:U+n*8]=struct.pack('<ii',*pair)*n
  self.mem[U+n*8:U+n*8+4]=b'STOP'
  args=(0,n,0,0,self.get(G+4),self.get(G+8),123,321)
  self.c.run(0x37f0,*args,stops=[0x37f8])
  assert self.c.r[1]==0x37f8 and self.c.r[2]==TOP
  assert self.c.r[10:12]==[U+8*n,0] and tuple(self.c.r[12:18])==args[2:]
  assert self.mem[U+n*8:U+n*8+4]==b'STOP'
  return bytes(self.mem[U:U+n*8])
 def pump(self,limit=960):
  self.tick(2)
  for j in range(limit):
   if not self.get(S+16):break
   self.tick(int(j%10==9))
   assert self.flight, (j,self.status())
   self.irq()
  assert not self.get(S+16) and not self.get(S+28)
 def reset_output(self):
  self.sent.clear();self.events.clear()
