"""Subset of the Rays RV32IMC and inferred vendor ops. File offsets, pure offline."""
import sys,hashlib,struct
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parent
d=(root/'stock.bin').read_bytes()
assert hashlib.sha256(d).hexdigest()=='45983c5596012b77f84542b06517ea546ee81d4ac232d5e236a7c12c63d32189'
def sx(x,n):return (x^(1<<n-1))-(1<<n-1)
F=0x48000000;L=0xda04;GP=0x1073b0
def pc(i):return i-L if L<=i<0x13380 else F+i
def where(p):return p-F if F<=p<F+0x19fc4 else p+L if p<0x5960 else p
R='z ra sp gp tp t0 t1 t2 s0 s1 a0 a1 a2 a3 a4 a5 a6 a7 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 t3 t4 t5 t6'.split()
def word(i):return int.from_bytes(d[i:i+4],'little')
def decode(i):
 x=word(i);k=x&65535
 op=x&127;f=x>>12&7;rd=x>>7&31;rs=x>>15&31;rt=x>>20&31
 X,A,B=R[rd],R[rs],R[rt]
 imm=sx(x>>20,12)
 sim=sx((x>>25)*32+rd,12)
 def rel(dist):return hex(where((pc(i)+dist)&0xffffffff))
 if x&3!=3:
  q=k&3;h=k>>13;u=k>>2&31;small=u+(k>>12&1)*32
  j=R[8+(k>>7&7)];v=R[8+(u&7)]
  if q==0 and h==0:return f'add {v} sp {(k>>7&15)*64+(k>>11&3)*16+(k>>5&1)*8+(k>>6&1)*4}'
  if q==0 and h in (2,6):
   disp=(k>>10&7)*8+(k>>5&1)*64+(k>>6&1)*4
   return f'{"lw" if h==2 else "sw"} {v} {j} {disp}'
  if q==2 and h==6:return f'sw {R[u]} sp {(k>>7&3)*64+(k>>9&15)*4}'
  if q==2 and h==2:return f'lw {X} sp {(k>>12&1)*32+(k>>4&7)*4+(k>>2&3)*64}'
  if q==1 and h==3 and rd==2:return 'add sp '+str(sx((k>>12&1)*512+(k>>6&1)*16+(k>>5&1)*64+(k>>3&3)*128+(k>>2&1)*32,10))
  if q==1 and h in (0,2,3):
   z=sx(small,6)
   return ('add '+X+' '+str(z) if h==0 else 'li '+X+' '+(str(z) if h==2 else hex(z<<12)))
  if q==1 and h==4:
   mode=k>>10&3
   if mode==3:return ['sub','xor','or','and'][k>>5&3]+' '+j+' '+v
   return ['shr','sar','and'][mode]+' '+j+' '+str(sx(small,6))
  if q==1 and h in (6,7):return ('bz ' if h==6 else 'bnz ')+j+' '+rel(sx((k>>12&1)*256+(k>>10&3)*8+(k>>5&3)*64+(k>>3&3)*2+(k>>2&1)*32,9))
  if q==1 and h in (1,5):return ('call ' if h==1 else 'j ')+rel(sx(sum(((k>>a)&((1<<n)-1))<<b for a,b,n in [(12,11,1),(11,4,1),(9,8,2),(8,10,1),(7,6,1),(6,7,1),(3,1,3),(2,5,1)]),12))
  if q==2 and h==0:return 'shl '+X+' '+str(small)
  if q==2 and h==4:
   if u:return ('add ' if k&4096 else 'mv ')+X+' '+R[u]
   return 'ret' if k==0x8082 else ('jalr ' if k&4096 else 'jr ')+X
  return '?'
 if op==111:return ('call ' if rd else 'j ')+rel(sx((x>>31)*1048576+(x&0xff000)+(x>>20&1)*2048+(x>>21&1023)*2,21))
 if op==23:
  y=word(i+4)
  if y&0x707f==103 and y>>15&31==rd:return ('call ' if y>>7&31 else 'j ')+rel((x&~4095)+sx(y>>20,12))
  return 'auipc '+X+' '+hex((pc(i)+(x&~4095))&0xffffffff)
 if op==103:return 'ret' if x==0x8067 else 'jalr '+X+' '+A+' '+str(imm)
 if op==55:return 'li '+X+' '+hex(x&~4095)
 if op==51:
  t=['mul','mulh','mulhsu','mulhu','div','divu','rem','remu'] if x>>25==1 else ['sub' if x>>30 else 'add','shl','slt','sltu','xor','sar' if x>>30 else 'shr','or','and']
  return f'{t[f]} {X} {A} {B}'
 if op==19:
  if f==0 and not rs:return f'li {X} {imm}'
  if f==0 and not imm:return f'mv {X} {A}'
  return ['add','shl','slt','sltu','xor','sar' if x>>30 else 'shr','or','and'][f]+f' {X} {A} {rt if f in (1,5) else imm}'
 if op==3:return ['lb','lh','lw','?','lbu','lhu','?','?'][f]+f' {X} {A} {imm}'
 if op==35:return ['sb','sh','sw','?','?','?','?','?'][f]+f' {B} {A} {sim}'
 if op==99:return ['beq','bne','??','??','blt','bge','bltu','bgeu'][f]+f' {A} {B} '+rel(sx((x>>31)*4096+(x>>7&1)*2048+(x>>25&63)*32+(x>>8&15)*2,13))
 if op==91 and f in (5,6,7):
  return ['beqi','bnei','bit?'][f-5]+f' {A} {rt} '+rel(sx((x>>31)*1024+(x>>25&31)*32+(x>>8&15)*2,11))
 if op==91 and f==2 and x>>25==30:return f'u16? {X} {A} {rt}'
 if op in (11,43):
  # Vendor addressing is inferred for these exact groups only.
  # Never print a speculative absolute address for unclassified GP ops.
  a=x>>20 if f<4 else ((x>>25)<<5)+rd
  hint=''
  if (op==11 and f==1) or (op==43 and f in (2,4)):
   known={(19,0x258):0x123608,(19,0x214):0x1235c4,(19,0x1fc):0x1235ac,(15,0x719):0x1232c8,(4,0x4f9):0x1090a8}
   if (rs,a) in known:hint=' ~'+hex(known[rs,a])
  return f'gp?{f} {X if f<4 else B} field={rs},{hex(a)}'+hint
 if op==115:return 'csr '+hex(x>>20)+' '+str(f)+f' {X} {A}'
 return '?'
def dump(a,b):
 while a<b:
  x=word(a);n=4 if x&3==3 else 2;s=decode(a)
  if x&127==23 and s.split()[0] in ['call','j']:n=8
  print(f'{a:05x} {d[a:a+n].hex():<8} {s}')
  a+=n
if __name__=='__main__':
 for pair in sys.argv[1:]:
  if ':' in pair:dump(*[int(t,16) for t in pair.split(':')])
  else:
   needle=hex(int(pair,16))
   for i in range(0,0x13362,2):
    if word(i)&127 not in (23,111) and word(i)&0xe003 not in (0x2001,0xa001):continue
    s=decode(i)
    if s in ['call '+needle,'j '+needle]:print(hex(i),s)
