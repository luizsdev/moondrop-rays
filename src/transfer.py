"""Rays RC3: stock transfer trace. All addresses are dictionary keys only."""
from pathlib import Path
import hashlib
d=(Path(__file__).resolve().parent.parent/'stock.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='45983c5596012b77f84542b06517ea546ee81d4ac232d5e236a7c12c63d32189'
M=0xffffffff
F=0x48000000
D=0x123608
def sx(v,n):return (v^(1<<(n-1)))-(1<<(n-1))
def run(mem,off,*args,stop=None,packet=0):
 pc=off-0xda04 if off>=0xda04 else F+off
 r=[0]*32
 r[9]=packet
 r[1]=M-1;r[2]=0x140000
 r[10:10+len(args)]=args
 trace=[]
 def store(a,x):
  assert a%4==0
  mem[a]=x&M
  if a>=0x10000000:trace.append((a,x&M))
 def read(a):
  assert a in mem or a>=0x10000000,hex(a)
  return mem.get(a,0)
 for _ in range(600):
  i=pc-F if pc>=F else pc+0xda04
  if pc==M-1 or i==stop:
   assert r[2]==0x140000
   return trace
  x=int.from_bytes(d[i:i+4],'little');k=x&65535
  op=x&127;f=x>>12&7;rd=x>>7&31;rs=x>>15&31;rt=x>>20&31
  a=r[rs];b=r[rt];nxt=pc+(4 if x&3==3 else 2)
  def fail():raise ValueError(hex(i),hex(x))
  if x&3!=3:
   q=k&3;h=k>>13;u=k>>2&31;small=u+(k>>12&1)*32
   j=8+(k>>7&7);v=8+(u&7)
   if q==0 and h==0:r[v]=r[2]+(k>>7&15)*64+(k>>11&3)*16+(k>>5&1)*8+(k>>6&1)*4
   elif q==0 and h in (2,6):
    addr=r[j]+(k>>10&7)*8+(k>>5&1)*64+(k>>6&1)*4
    if h==6:store(addr,r[v])
    else:r[v]=read(addr)
   elif q==2 and h==6:store(r[2]+(k>>7&3)*64+(k>>9&15)*4,r[u])
   elif q==2 and h==2:r[rd]=read(r[2]+(k>>12&1)*32+(k>>4&7)*4+(k>>2&3)*64)
   elif q==1 and h==3 and rd==2:r[2]+=sx((k>>12&1)*512+(k>>6&1)*16+(k>>5&1)*64+(k>>3&3)*128+(k>>2&1)*32,10)
   elif q==1 and h in (0,2,3):
    z=sx(small,6)
    r[rd]=((r[rd]+z) if h==0 else z if h==2 else z<<12)&M
   elif q==1 and h==4:
    mode=k>>10&3
    if mode==0:r[j]>>=small
    elif mode==2:r[j]&=sx(small,6)
    elif mode==3:r[j]=[r[j]-r[v],r[j]^r[v],r[j]|r[v],r[j]&r[v]][k>>5&3]&M
    else:fail()
   elif q==1 and h in (6,7):
    if (r[j]==0)==(h==6):nxt=pc+sx((k>>12&1)*256+(k>>10&3)*8+(k>>5&3)*64+(k>>3&3)*2+(k>>2&1)*32,9)
   elif q==1 and h in (1,5):
    if h==1:r[1]=nxt
    nxt=pc+sx(sum(((k>>a)&((1<<n)-1))<<b for a,b,n in [(12,11,1),(11,4,1),(9,8,2),(8,10,1),(7,6,1),(6,7,1),(3,1,3),(2,5,1)]),12)
   elif q==2 and h==0:r[rd]=(r[rd]<<small)&M
   elif q==2 and h==4:
    if u:r[rd]=(r[u]+(r[rd] if k&4096 else 0))&M
    else:nxt=r[rd]&~1
   else:fail()
  elif x==0x2589a7ab:r[15]=mem[D]
  elif x==0x71d7a5ab:r[11]=mem[0x1232cc]
  elif x==0x4f92150b:r[10]=mem['buffer'] # test pointer
  elif x==0x3c07275b:r[14]&=0xffff
  elif op==51 and f==5 and x>>25==1:r[rd]=a//b
  elif x==0x6584150b:r[10]=0x109a08 # GP hypothesis
  elif op==51 and f==3 and x>>25==1:r[rd]=(a*b)>>32
  elif op==55:r[rd]=x&~4095
  elif op==23:r[rd]=(pc+(x&~4095))&M
  elif op==103:r[rd]=nxt;nxt=(a+sx(x>>20,12))&0xfffffffe
  elif op==111:r[rd]=nxt;nxt=pc+sx((x>>31)*1048576+(x&0xff000)+(x>>20&1)*2048+(x>>21&1023)*2,21)
  elif op==3 and f==2:r[rd]=read(a+sx(x>>20,12))
  elif op==35 and f==2:store(a+sx((x>>25)*32+rd,12),b)
  elif op==19:
   t=sx(x>>20,12)
   if f not in (0,1,5,6,7):fail()
   r[rd]={0:a+t,1:a<<rt,5:a>>rt,6:a|t,7:a&t}[f]&M
  elif op==51 and f==1:r[rd]=(a<<(b&31))&M
  elif op==99:
   if [a==b,a!=b,False,False,sx(a,32)<sx(b,32),sx(a,32)>=sx(b,32),a<b,a>=b][f]:nxt=pc+sx((x>>31)*4096+(x>>7&1)*2048+(x>>25&63)*32+(x>>8&15)*2,13)
  elif op==91 and f in (5,6):
   if (a==rt)==(f==5):nxt=pc+sx((x>>31)*1024+(x>>25&31)*32+(x>>8&15)*2,11)
  elif x==0xf14027f3:r[15]=0 # assumed hart zero
  elif x==0x3c07a7db:r[15]&=0xffff # inferred narrow
  elif x in (0x7cc3d073,0x7ccbD073):pass # CSR not modeled
  else:fail()
  r[0]=0;pc=nxt
 raise RuntimeError('step limit')

def check():
 for hz in (44100,48000,96000,192000):
  m={}
  run(m,0xe1a8,hz)
  assert m[0x20020210]+1==(192 if hz==44100 else hz//250)
  print("alternate",hz,hex(m[0x20020200]),m[0x20020210]+1)
 for state in range(5):
  m={D:state,D+24:0}
  hits=[]
  for i in range(1,504):
   writes=run(m,0x10964,D)
   if writes:
    assert writes==[(0x20138008,3),(0x20131000,0xffff0000)]
    hits.append(i)
  assert hits==([500] if state==1 else [])
  print(state,hits,m[D+24])
 for bits in (16,24,32):
  m={D:1,0x1232cc:bits,'buffer':0x110000,0x20020210:383,0x20020218:383}
  writes=run(m,0x112ac,packet=96*bits//8,stop=0x112f0)
  assert m[0x20020210]==383 and writes[-1]==(0x20021000,0x40004)
  assert m[0x20020208]==0x20170024
  m[0x20020218]=382
  assert not run(m,0x112ac,packet=96*bits//8,stop=0x11204)
  m[0x20020218]=383
  for s in [0,2,3,4]:
   m[D]=s
   assert not run(m,0x112ac,packet=96*bits//8,stop=0x11204)
 print("stock channel 2, packet widths, state gate, busy rejection PASS")
if __name__=='__main__':check()
