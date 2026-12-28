"""Small two-pass RV32IM assembler for the Rays patch. All locations are VM addresses."""
import struct
U=0xffffffff
def W(n):return struct.pack('<I',n&U)
F=0x48000000
regs=dict(zip('z ra sp gp tp t0 t1 t2 s0 s1 a0 a1 a2 a3 a4 a5 a6 a7 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 t3 t4 t5 t6'.split(),range(32)))
btypes={'beq':0,'bne':1,'blt':4,'bge':5,'bltu':6,'bgeu':7}
rtypes={'add':0,'sub':256,'sll':1,'slt':2,'sltu':3,'xor':4,'srl':5,'or':6,'and':7,'mul':8,'mulhu':11,'divu':13}
itypes={'addi':0,'sltiu':3,'xori':4,'ori':6,'andi':7,'slli':1,'srli':5,'srai':5,'lb':0,'lh':1,'lw':2,'lbu':4,'lhu':5,'jalr':0}
def num(x):return int(x,0)
def ins(pc,l,sy):
 op,*a=l.split()
 r=lambda i:regs[a[i]]
 def target(n):return sy[n] if n in sy else num(n)
 if op=='raw':return num(a[0])
 if op=='mv':return ins(pc,'addi '+a[0]+' '+a[1]+' 0',sy)
 if op=='ret':return 0x8067
 if op in ('j','call'):
  x=target(a[0])-pc
  assert x%2==0 and -1048576<=x<1048576
  return (x>>20&1)<<31|(x>>1&1023)<<21|(x>>11&1)<<20|(x>>12&255)<<12|(op=='call')<<7|111
 if op in ('hi','lo','xhi','xlo'):
  x=target(a[1])-(pc-(4 if op=='xlo' else 0) if op.startswith('x') else 0)
  if op.endswith('hi'):return ((x+2048)&0xfffff000)|r(0)<<7|(23 if op=='xhi' else 55)
  if op=='lo':return (x&4095)<<20|r(0)<<15|r(0)<<7|19
  return (x&4095)<<20|r(0)<<15|regs[a[2]]<<7|103
 if op in btypes:
  x=target(a[2])-pc
  assert x%2==0 and -4096<=x<4096
  return (x>>12&1)<<31|(x>>5&63)<<25|r(1)<<20|r(0)<<15|btypes[op]<<12|(x>>1&15)<<8|(x>>11&1)<<7|99
 if op in rtypes:
  v=rtypes[op]
  return (v>>3)<<25|r(2)<<20|r(1)<<15|(v&7)<<12|r(0)<<7|51
 n=num(a[2]);assert -2048<=n<2048
 if op in ('sb','sh','sw'):
  return (n>>5&127)<<25|r(0)<<20|r(1)<<15|['sb','sh','sw'].index(op)<<12|(n&31)<<7|35
 if op in ('srai','srli','slli'):assert 0<=n<=31
 if op=='srai':n+=1024
 return (n&4095)<<20|r(1)<<15|itypes[op]<<12|r(0)<<7|(3 if op.startswith('l') else 103 if op=='jalr' else 19)
def assemble(src):
 sy={};ops={};pc=0
 def emit(l):
  nonlocal pc
  assert pc not in ops
  ops[pc]=l;pc+=4
 for line in src.splitlines():
  line=line.split('#')[0].strip()
  if not line:continue
  op,*a=line.split()
  if op=='org':pc=num(a[0])
  elif op.endswith(':'):
   assert op[:-1] not in sy
   sy[op[:-1]]=pc
  elif op=='li':
   try:n=num(a[1])
   except ValueError:n=2048
   if -2048<=n<2048:emit('addi '+a[0]+' z '+a[1])
   else:
    emit('hi '+' '.join(a));emit('lo '+' '.join(a))
  elif op in ('xcall','xj'):
   emit('xhi t0 '+a[0]);emit('xlo t0 '+a[0]+(' ra' if op=='xcall' else ' z'))
  elif op in ('push','pop'):
   size=num(a[0]);assert size%16==0 and size>=4*(len(a)-1)
   if op=='push':emit('addi sp sp -'+a[0])
   for i,r in enumerate(a[1:]):emit(('sw ' if op=='push' else 'lw ')+r+' sp '+str(size-4-4*i))
   if op=='pop':emit('addi sp sp '+a[0])
  else:emit(line)
 result={}
 for pc,line in ops.items():
  try:result[pc]=ins(pc,line,sy)
  except Exception as e:raise RuntimeError(hex(pc),line) from e
 return result,sy
