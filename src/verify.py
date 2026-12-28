from candidate import *
from vm import CPU, sign, MASK
import itertools
E=0x126630
P=0x1262a4
M=P-44
C=P-88
D=0x123608
flag=D+20

assert len(im)==443320 and im[106436:]==stock[106436:]
assert int.from_bytes(im[44:48],'little')==sum(im[:44])+sum(im[48:106436])
assert im[0x1b36:0x1ba8]==stock[0x1b36:0x1ba8]
assert im[0xf798:0xf8cc]==stock[0xf798:0xf8cc]
assert im[0xf9f0:0xfa74]==stock[0xf9f0:0xfa74]
# Decode only the restore loop actually present at offsets f80e..f8cc.
# Flash read is represented by a 476-byte buffer at sp+4.
def native_load(image,persisted,base):
 assert len(persisted)==len(base)==476
 b=bytearray(base)
 r=[0]*32;r[2]=0x1000;r[8]=0x2000
 p=0xf80e
 def read(a,n):return int.from_bytes(persisted[a-4100:a-4100+n],'little')
 def write(a,n,v):
  i=a-8192;assert 0<=i<=476-n
  b[i:i+n]=word(v)[:n]
 for _ in range(1000):
  if p==0xf83c:return bytes(b)
  x=int.from_bytes(image[p:p+4],'little')
  k=x&65535;op=x&127;rd=x>>7&31;a=r[x>>15&31];v=r[x>>20&31]
  nxt=p+(4 if x&3==3 else 2)
  if k==0x4792:r[15]=read(r[2]+4,4)
  elif x&3==0 and k>>13==0:
   r[8+(k>>2&7)]=r[2]+(k>>7&15)*64+(k>>11&3)*16+(k>>5&1)*8+(k>>6&1)*4
  elif x&3==0 and k>>13 in (2,6):
   q=8+(k>>2&7);addr=r[8+(k>>7&7)]+(k>>10&7)*8+(k>>5&1)*64+(k>>6&1)*4
   if k>>13==2:r[q]=read(addr,4)
   else:write(addr,4,r[q])
  elif k&0xe003==1:r[rd]+=sign(((k>>12&1)<<5)+(k>>2&31),6)
  elif k&0xe003==0xa001:
   nxt=p+sign(sum(((k>>a)&((1<<n)-1))<<b0 for a,b0,n in [(12,11,1),(11,4,1),(9,8,2),(8,10,1),(7,6,1),(6,7,1),(3,1,3),(2,5,1)]),12)
  elif op==91 and x>>12&7==5:
   if a==(x>>20&31):nxt=p+sign(((x>>31)<<10)|((x>>25&31)<<5)|((x>>8&15)<<1),11)
  elif op==3:r[rd]=read(a+sign(x>>20,12),1<<(x>>12&3))
  elif op==35:write(a+sign((x>>25)*32+rd,12),1<<(x>>12&3),v)
  elif op==19:r[rd]=a+sign(x>>20,12)
  elif op==99 and (x>>12&7)==1:
   if a!=v:nxt=p+sign((x>>31)*4096+((x>>7)&1)*2048+((x>>25)&63)*32+((x>>8)&15)*2,13)
  elif op==111:nxt=p+sign((x&0xff000)|((x>>20)&1)*2048|((x>>21)&1023)*2|(x>>31)*1048576,21)
  else:raise AssertionError((hex(p),hex(x)))
  p=nxt
 raise AssertionError('restore loop')
base=bytearray(official(0))
for j in [0,4,12,470]:base[j]=1
base=bytes(base)
assert native_load(stock,hifi,base)==hifi
class Device:
 def __init__(self,initial=hifi):
  self.c=CPU(im);self.mem=self.c.mem
  self.nv=initial;self.saved=0;self.reads=0;self.gains=[];self.applied=0
  self.c.mocks={0x1fec:self.read_nv,0x1ed0:self.write_nv,F+0x6430:self.initialize,F+0x61ec:self.gain,F+0x1af0:self.dsp}
  self.mem[E:E+476]=initial
  for i,k in [(P,41),(M,42),(C,40)]:self.mem[i+4]=k
 def live(self):return bytes(self.mem[E:E+476])
 def read_nv(self,c):
  a,n,p=c.r[10:13]
  offset=a-0x80000
  assert (offset,n) in [(0,476),(0,240),(240,236)]
  assert p==c.r[2]+(0 if n==476 else 492)
  self.mem[p:p+n]=self.nv[offset:offset+n];self.reads+=1;c.r[10]=0
 def write_nv(self,c):
  # Only reached after actual displaced c.addi sp,-16 / swsp block.
  ptr=c.r[10];sp=c.r[2]
  assert ptr in [E,sp+16]
  self.nv=bytes(self.mem[ptr:ptr+476]);self.saved+=1
  for reg,offset in [(1,12),(8,8),(9,4)]:c.r[reg]=c.get(sp+offset,4)
  c.r[2]+=16;c.r[10]=0
 def initialize(self,c):
  assert c.r[10]==E
  self.mem[E:E+476]=base
 def gain(self,c):
  self.gains.append(c.r[13])
 def dsp(self,c):
  assert c.r[10:12]==[D,E] and self.mem[M+5]==100
  self.applied+=1
  # Verify that the patched branch reaches the native coefficient path.
  temp=CPU(im);temp.mem=self.mem;temp.mocks[F+0x61ec]=self.gain;temp.top=c.r[2]-16
  temp.run(F+0x1b32,stops=[F+0x1b50,F+0x1b36,F+0x1b5c])
  assert temp.pc==F+0x1b50 and temp.r[2]==temp.top
 def boot(self):
  self.mem[M+5:M+8]=bytes(3);self.mem[P+5:P+8]=bytes(3)
  self.c.run(0x50,E,stops=[0x58])
  self.mem[E:E+476]=native_load(im,self.nv,self.live())
 def hub(self,r):
  self.mem[E:E+476]=r
  self.c.run(0x1ec8,E)
 def keys(self,s,step=34,expected_state=0):
  for key in s:
   self.c.clock=(self.c.clock+step)&MASK
   self.c.run(F+0x2740,{"+":P,"-":M,"x":C}[key],stops=[F+0x2744])
   assert self.c.r[2]==self.c.top-32 and self.c.get(self.c.top-4,4)==0x7ffffffe
   if self.c.get(flag,4):
    self.c.run(F+0x1ae8,D,E)
    assert self.c.get(flag,4)==0 and self.mem[M+5]==expected_state
 def expect(self,r):
  assert identity(self.live())==identity(r),(u16(self.live(),14),u16(r,14))
  assert self.live()[240:466]==r[240:466]
def checked_record(nv,a,b,cur):
 assert nv[16:240]==record(a,b,cur)
 assert u16(nv,12)==0x4142 and nv[240:]==cur[240:]
 rolled=native_load(stock,nv,base)
 assert rolled[12:240]==base[12:240] and rolled[240:474]==cur[240:474]
ref=Device(backup)
ref.boot()
custom_b=ref.live()
assert pack(custom_b)==backup[86:152] and custom_b[14:16]==half(7)
def gestures():
 q=Device()
 for n in range(1,5):
  for parts in itertools.product('+-',repeat=n):
   s=''.join(parts);q.mem[P+5]=q.mem[M+5]=0;q.mem[flag:flag+4]=bytes(4)
   got=[]
   for k in s:
    q.c.clock+=30
    q.c.run(F+0x2740,P if k=='+' else M,stops=[F+0x2744])
    if q.mem[flag]:
     got.append(q.mem[M+5]);q.mem[M+5]=q.mem[flag]=0
   expected=[82] if s=='++--' else [83] if s=='--++' else [81] if '+-+' in s else []
   assert got==expected,(s,got,expected)
 for s in ['+-x+','++x--','--x++','+','-']:
  q.mem[P+5]=0;q.keys(s)
 assert q.saved==q.applied==0
 q.mem[P+5]=0;q.keys('+-+',151);assert q.applied==0
 q.mem[P+5]=0;q.c.clock=0xffffff00;q.keys('+-+',150);assert q.applied==1
 for i in range(8):
  c=CPU(im)
  c.run(F+0x1b32,0,0,0,0,i,4,stops=[F+0x1b36,F+0x1b5c])
  assert c.pc==F+(0x1b36 if i<=4 else 0x1b5c)
 print('30 short sequences, cancellation, time boundaries, wrap and 8 stock routes OK',flush=True)
