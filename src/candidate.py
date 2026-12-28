"""Offline build and structural checks. No writes, no USB."""
import sys,math,hashlib,struct
from pathlib import Path
work=Path(__file__).resolve().parent
from fixtures import *
from vm import sign
rc=work
assert hashlib.sha256(ref_fps2).hexdigest()=='de16f9d80aac299c5e39249ab179c91f96a5365fec27495bfe476e0470e7043c'
assert ref_fps2==b'\x01'+official(4)[1:]
S=0x13fe20;B=S+96;TOP=0x13fe00
assert B+384==0x140000
# Only the always-live main frame expands. The code at 49A8 sets
# sp to 140000, calls 4CCC and 4C88 then 1C0C, which never returns.
assert stock[0x49a8:0x49bc].hex()=='97b213b8938282651681292ed12cefd06fa501a0'
assert stock[0x1c28:0x1c30].hex()=='e7000000e700001e'
assert stock[0x1c30:0x1c32].hex()=='f5bf'
assert stock[ILM:ILM+4].hex()=='411106c6'
assert stock[0xdf0c:0xdf10].hex()=='ef209025'
hooks=[(0x2740,'011106ce','j press'),(0x1ae8,'5c4999e3','j dispatch'),
 (0x1b32,'63e5e702','j route'),(0xda54,'97600048e780003e','xcall boot'),
 (0xf8cc,'411106c622c426c2','xj hubsave'),
 (0x1c0c,'411106c6','raw 0xc6067101'),
 (0x111f4,'0b15924fef200014','xcall usb'),
 (0xdf04,'8b9549210b958925','xcall irq2')]
src='\n'.join(x.read_text() for x in [work/'controller.rv',work/'audio.rv',rc/'math.rv'])
spans=[(44,48),(256,4096),(0xb434,0xc000)]
for i,expected,op in hooks:
 n=len(expected)//2
 assert stock[i:i+n]==bytes.fromhex(expected)
 src+='\norg '+hex(i-ILM if i>=ILM else F+i)+'\n'+op+'\n'
 spans.append((i,i+n))
ops,sy=assemble(src)
assert sy['endcode']<=sy['signs'] and sy['mathend']<=F+4096 and sy['end_audio']<=F+0xc000
assert not any(stock[256:4096]+stock[0xb434:0xc000])
out=bytearray(stock)
used=set()
def put(i,p):
 assert any(a<=i and i+len(p)<=b for a,b in spans)
 extent=set(range(i,i+len(p)))
 assert not used.intersection(extent)
 used.update(extent)
 out[i:i+len(p)]=p
for pc,x in ops.items():
 put(pc-F if pc>=F else pc+ILM,word(x))
# 1/256 peak before the original gain, plus a 5.33 ms ramp.
tone=[round(16384*math.sin(2*math.pi*i/96)) for i in range(96)]
for key,payload in [('defaults',backup[16:152]),('ref_fps2',ref_fps2),('sine',struct.pack('<96h',*tone))]:
 put(sy[key]-F,payload)
put(44,word(sum(out[:44])+sum(out[48:106436])))
im=bytes(out)
digest=hashlib.sha256(im).hexdigest()
assert len(im)==443320 and im[106436:]==stock[106436:]
assert all(i in used for i,(x,y) in enumerate(zip(stock,im)) if x!=y)
def u32(i):return int.from_bytes(im[i:i+4],'little')
def jal(pc,x):return pc+sign(((x>>31)<<20)|(x&0xff000)|((x>>9)&2048)|((x>>20)&2046),21)
for i,expected,op in hooks:
 x=u32(i)
 if op.startswith('j '):
  assert x&0xfff==111 and jal(F+i,x)==sy[op.split()[1]]
 elif op.startswith('x'):
  y=u32(i+4)
  assert x&4095==0x297 and y&0xfffff==(0x28067|int(op.startswith('xcall'))<<7)
  assert (i-ILM+(x&0xfffff000)+sign(y>>20,12))&0xfffffffe==sy[op.split()[1]]
 else:
  assert x==0xc6067101
  k=x&65535
  assert k&0xef83==0x6101 and sign(((k>>12&1)<<9)|((k>>6&1)<<4)|((k>>5&1)<<6)|((k>>3&3)<<7)|((k>>2&1)<<5),10)==-512
for pos in [32,48]:
 addr,n,checksum=struct.unpack_from('<III',im,pos+4)
 assert sum(im[addr-F:addr-F+n])-(sum(im[44:48]) if pos==32 else 0)==checksum
assert 0x137008<TOP and int.from_bytes(stock[8:12],'little')+int.from_bytes(stock[16:20],'little')==F+0xc000
assert sy['end_recovery']==sy['publish']
# Check every RV32 direct PC-relative transfer in our assembly.
external={F+i for i in [0x2744,0x1af0,0x1b36,0x1b50,0x1b5c,0x61ec,0x6430,0x4bf8]}|{0x5934,0x66c,0x1ed0,0x1fec}
for pc,x in ops.items():
 op=x&127
 if op==111:target=jal(pc,x)
 elif op==99:target=pc+sign((x>>31)*4096+((x>>7)&1)*2048+((x>>25)&63)*32+((x>>8)&15)*2,13)
 elif op==23:
  y=ops[pc+4];assert y&0x707f==103 and y>>15&31==x>>7&31
  target=(pc+(x&~4095)+sign(y>>20,12))&0xfffffffe
 else:continue
 assert target in ops or target in external,(hex(pc),hex(target))
assert digest=='7acd687994db259bd309f0538a2fa7cfba0a5b873e468c2b3128811d54b3639e'
if __name__=='__main__':
 target=root/'build'/'Rays-RC3.bin'
 target.parent.mkdir(exist_ok=True)
 target.write_bytes(im)
 print(target.name,digest)
