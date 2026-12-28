"""RV32IM subset interpreter. Reads the actual generated words. No hardware I/O."""
from fixtures import *
MASK=0xffffffff
def sign(x,n):return (x^(1<<(n-1)))-(1<<(n-1))
def signed(x):return sign(x,32)
class CPU:
 def __init__(self,image):
  self.rom=image
  self.mem=bytearray(0x140000)
  self.mocks={}
  self.clock=0
  self.r=[0]*32
  self.top=0x13fe00
  self.csr=8
  self.mm={}
  self.observe=None
  self.low=self.top
  self.count=0
  self.writes=[]
 def get(self,a,n):
  assert a%n==0,(hex(a),n,hex(self.pc))
  if a>=0x48000000:return int.from_bytes(self.rom[a-0x48000000:a-0x48000000+n],'little')
  if a<0x5960:return int.from_bytes(self.rom[0xda04+a:0xda04+a+n],'little')
  if a>=0x20000000:
   assert n==4 and a in self.mm,hex(a)
   return self.mm[a]
  assert 0x100000<=a<=0x140000-n,hex(a)
  return int.from_bytes(self.mem[a:a+n],'little')
 def run(self,entry,*args,stops=(),limit=8000000):
  r=self.r=[0]+[0x700000+i*4 for i in range(1,32)]
  r[1]=0x7ffffffe;r[2]=self.top;r[3]=0x1073b0
  r[10:10+len(args)]=args
  orig=r[:]
  self.pc=entry
  gp={0x4f92150b:0x1090a8,0x7197970b:0x1232c8,0x1fc9970b:0x1235ac,0x2589950b:0x123608,0x2589978b:0x123608,0x2149958b:0x1235c4}
  for step in range(limit):
   pc=self.pc
   if pc==0x7ffffffe or pc in stops:
    self.count+=step
    if pc not in stops:
     for j in [2,3,4,8,9,*range(18,28)]:assert r[j]==orig[j],(hex(pc),j)
    return r[10]
   if self.observe:self.observe(self)
   if pc in self.mocks:
    self.mocks[pc](self)
    self.pc=r[1]
    continue
   assert pc&1==0
   off=pc-0x48000000 if pc>=0x48000000 else pc+0xda04
   x=int.from_bytes(self.rom[off:off+4],'little')
   self.pc=pc+4
   op=x&127;f=x>>12&7;rd=x>>7&31
   a=r[x>>15&31];b=r[x>>20&31];imm=sign(x>>20,12)
   # Test mapping for original ADDIGP. The real address is not used.
   if x in gp:r[rd]=gp[x];continue
   if op==115:
    assert x>>20==0x300
    if f==7:
     assert (x>>15&31)==8
     r[rd]=self.csr;self.csr&=~8
    else:
     assert f==2 and rd==0 and a in (0,8)
     self.csr|=a
    continue
   if x==0x0ff0000f:continue
   if pc==0x595c and x&65535==0x8082:self.pc=r[1];continue
   if pc==0x593c and x&65535==0x15fd:r[11]-=1;self.pc=pc+2;continue
   if pc==0x5956 and x&65535==0x0521:r[10]+=8;self.pc=pc+2;continue
   if x in (0x00c292ff,0x00d3137f):
    # Only the zero-shift case is modeled as identity, not verified on silicon.
    assert b==0
    continue
   if x in (0xce061101,0xc6061141):
    size=32 if x==0xce061101 else 16
    r[2]-=size;self.mem[r[2]+size-4:r[2]+size]=word(r[1])
    continue
   if x==0xc226c422:
    self.mem[r[2]+4:r[2]+12]=word(r[9])+word(r[8])
    continue
   if x==0x8cffa7ab:r[15]=self.clock;continue
   if op==55:v=x&0xfffff000
   elif op==23:v=pc+(x&0xfffff000)
   elif op==111:
    self.pc=pc+sign((x&0xff000)|((x>>20)&1)*2048|((x>>21)&1023)*2|(x>>31)*1048576,21)
    v=pc+4
   elif op==103:
    assert f==0
    self.pc=(a+imm)&0xfffffffe;v=pc+4
   elif op==99:
    if (a==b,a!=b,False,False,signed(a)<signed(b),signed(a)>=signed(b),a<b,a>=b)[f]:
     self.pc=pc+sign((x>>31)*4096+((x>>7)&1)*2048+((x>>25)&63)*32+((x>>8)&15)*2,13)
    continue
   elif op==3:
    n=1<<(f&3);v=self.get(a+imm,n)
    if f<4:v=sign(v,8*n)
   elif op==35:
    addr=a+sign((x>>25)*32+rd,12);n=1<<f
    assert addr%n==0 and (r[2]<=addr<=self.top-n or 0x126630<=addr<=0x12680c-n or 0x12627d<=addr<=0x126280-n or 0x1262a9<=addr<=0x1262ac-n or addr==0x12361c or 0x1090a8<=addr<=0x109a08-n or 0x13fe20<=addr<0x13fe80 or 0x13fe80<=addr<=0x140000-n or addr==0x126251),(hex(addr),hex(pc))
    self.mem[addr:addr+n]=word(b)[:n]
    if addr<0x13e000:self.writes.append((addr,n))
    continue
   elif op==19:
    if f==0:v=a+imm
    elif f==1:v=a<<imm
    elif f==3:v=int(a<(imm&MASK))
    elif f==4:v=a^imm
    elif f==5:v=(signed(a) if imm&1024 else a)>>(imm&31)
    elif f==6:v=a|imm
    elif f==7:v=a&imm
    else:raise AssertionError
   elif op==51:
    kind=(x>>25,f)
    if kind==(0,0):v=a+b
    elif kind==(32,0):v=a-b
    elif kind==(0,3):v=int(a<b)
    elif kind==(0,4):v=a^b
    elif kind==(0,6):v=a|b
    elif kind==(0,7):v=a&b
    elif kind==(1,0):v=a*b
    elif kind==(1,2):v=(signed(a)*b)>>32
    elif kind==(1,3):v=(a*b)>>32
    elif kind==(1,5):v=a//b
    else:raise AssertionError(kind)
   else:raise AssertionError((hex(pc),hex(x)))
   if rd:r[rd]=v&MASK
   if rd==2:self.low=min(self.low,r[2])
  raise AssertionError(('step limit',hex(self.pc)))
