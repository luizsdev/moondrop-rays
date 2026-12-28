"""Execute the actual RC3 words. The device, timing, native I/O, EQ DSP and DAC are modeled."""
from hardware import *
import wave
a=ref_fps2
b=a[:14]+official(1)[14:240]+a[240:]
expected=a[:12]+half(0x4142)+a[14:16]+record(a,custom_b,a)+a[240:]
assert hashlib.sha256(expected).hexdigest()=='4bb589b2c4ed49bf1eb8c335dbd3061f1fb01beeb196ce638cfeb46703fe2162'
def silent(q):assert not q.get(S+16) and not q.get(S+28)
def hear(q,n,save=False):
 assert q.get(S+16)==1 and q.get(S)==n and q.get(S+12)==4*save
def start(initial=ff,live=a):
 q=Rig(initial=initial);silent(q)
 q.hub(live);silent(q)
 assert q.saved==0 and q.nv==initial
 return q
def preset_tests():
 gestures()
 for live in (a,base[:14]+a[14:240]+base[240:]):
  q=start(live=live)
  before=q.reads
  q.keys('++--')
  assert q.saved==1 and q.nv==expected and q.live()==a and q.reads==before+7
  hear(q,1,True)
  q.tick(5);silent(q);q.keys('++--');hear(q,1,True);assert q.saved==1
  q=Rig(initial=q.nv);q.expect(a);silent(q)
  q.keys('+-+');q.expect(custom_b);hear(q,2)
  q.tick(5);silent(q);q.hub(b);assert not q.saved;silent(q)
  q.keys('--++');hear(q,2,True)
  checked_record(q.nv,a,b,b)
  q=Rig(initial=q.nv);q.expect(b)
  q.keys('+-+');q.expect(a);hear(q,1)
  q.keys('+-+');q.expect(b);hear(q,2)
  assert not q.saved and q.c.csr==8
 print('PASS FF -> RAB1 -> boot -> Music Game -> boot -> FPS2 / Music Game. Exact 476 B and two marker variants.',flush=True)
 q=Rig();q.keys('+-+');q.expect(hifi);hear(q,1)
 q.keys('+-+');q.expect(custom_b);hear(q,2)
 assert q.nv==ff and not q.saved
 q=start();q.keys('--++');silent(q);assert not q.saved
 q=Rig(initial=backup);q.expect(custom_b)
 q.keys('+-+');q.expect(hifi);q.keys('+-+');q.expect(custom_b)
 assert q.nv==backup and not q.saved
 q=Rig(initial=expected)
 for candidate,key,slot in ((hifi,'++--',1),(custom_b,'--++',2)):
  # Only change live EQ as the Hub would do on this unit.
  z=q.live()
  z=z[:10]+candidate[10:240]+z[240:472]+candidate[472:474]+z[474:]
  q.hub(z);assert q.saved==slot-1;silent(q)
  q.keys(key);hear(q,slot,True);q.tick(6)
  assert q.saved==slot
 checked_record(q.nv,hifi,custom_b,custom_b)
 q=Rig(initial=q.nv);q.keys('+-+');q.expect(hifi);q.keys('+-+');q.expect(custom_b)
 assert not q.saved and q.applied==2
 z=bytearray(q.live());z[290]^=4
 q.hub(bytes(z));assert q.saved==1 and q.nv[240:]==z[240:] and q.nv[20:152]==backup[20:152]
 q=Rig(initial=q.nv);assert q.live()[240:]==z[240:]
 print('PASS emergency + real custom A/B (index 7), Hub preview, secondary data, saved gestures. Max modeled curve stack',q.c.top-q.c.low,flush=True)
 for pos in (0,4,10,12,14,40,180,240,300,470,472,475):
  live=bytearray(a);live[pos]^=4
  q=start(live=bytes(live));q.keys('++--');silent(q)
  assert not q.saved and q.nv==ff
 for raw in (b'\x00'+ff[1:],ff[:-1]+b'\x00',expected[:100]+ff[100:],expected[:236]+bytes([expected[236]^8])+expected[237:]):
  q=start(raw);q.keys('++--');q.keys('+-+');silent(q);assert q.nv==raw and not q.saved and not q.applied
 for i in range(1,8):
  q=start();q.mode='short';q.fail=q.reads+i
  q.keys('++--',expected_state=101 if i>=6 else 0)
  silent(q);assert q.saved==int(i>=6) and q.c.csr==8
  if i>=6:
   q.hub(b);assert q.saved==1
 for i,mode in [(1,'ff'),(2,'error'),(3,'different'),(4,'silent'),(5,'short')]:
  q=start(expected,b);q.mode=mode;q.fail=q.reads+i
  q.keys('--++',expected_state=101 if i>=4 else 0)
  silent(q);assert q.saved==int(i>=4)
 for fault in ('erase','torn'):
  q=start();q.mode=fault;q.keys('++--',expected_state=101);silent(q)
  q.hub(b);q.keys('--++');assert q.saved==1
  q=Rig(initial=q.nv);q.keys('+-+')
  if fault=='erase':q.expect(hifi);hear(q,1)
  else:assert not q.applied;silent(q)
  assert not q.saved
 q=start();q.c.csr=0x6000;q.keys('++--');assert q.c.csr==0x6000 and q.nv==expected
 print('PASS wrong reference, bad CRC, failed / partial reads, erase, torn save, no success or retry, interrupt state',flush=True)
def pcm(q,raw,n,save=False,pair=(0,0)):
 hz=q.get(R);step=1 if hz==96000 else 2
 total=(5760 if n==1 else 18240)//step
 assert len(raw)==8*total,(len(raw),total)
 for i,actual in enumerate(struct.iter_unpack('<ii',raw)):
  x=i*step
  pos=x%12480
  amp=max(0,min(512,pos,5759-pos))
  val=round(16384*math.sin(2*math.pi*((x*(1+save))%96)/96))*amp
  result=tuple((max(-(1<<31),min((1<<31)-1,k+val))*q.get(G+4+c*4))>>32 for c,k in enumerate(pair))
  assert actual==result,(i,actual,result)
 return raw
def local(q,n,save=False,cold=False):
 hear(q,n,save)
 q.reset_output();q.pump()
 start=500 if cold else 3
 assert q.events.count('warm')==int(cold) and not any(b''.join(q.sent[:start]))
 assert q.c.mm[0x20138008]&3==3 and q.c.mm[0x20131000]>>16==65535
 assert q.events==['descriptor','start']*start+(['warm'] if cold else [])+['descriptor','start']*(len(q.sent)-start)
 assert q.get(D)==q.get(S+40)
 return pcm(q,b''.join(q.sent[start:]),n,save)
def audiotest(preview):
 q=Rig();q.keys('+-+');one=local(q,1,cold=True)
 assert not q.get(D+24) and q.nv==ff
 q=Rig(state=3,warm=True);q.keys('+-+');q.keys('+-+');two=local(q,2)
 q.hub(a);q.keys('++--');savedA=local(q,1,True)
 assert q.nv==expected
 q.hub(b);q.keys('--++');savedB=local(q,2,True)
 checked_record(q.nv,a,b,b)
 print('PASS no USB modeled, states 4 and 3, 500 cold IRQs, 3 warm IRQs, toggle A/B and save A/B, stereo 48 kHz',flush=True)
 if preview:
  with wave.open(str(root/'build'/'tones.wav'),'wb') as w:
   w.setparams((2,2,48000,0,'NONE','not compressed'))
   for raw in [one,two,savedA,savedB]:
    w.writeframes(bytes(48000*4//3))
    w.writeframes(b''.join(struct.pack('<hh',l>>16,r>>16) for l,r in struct.iter_unpack('<ii',raw)))
   w.writeframes(bytes(48000*4//3))
 for rate,state in [(44100,3),(96000,1)]:
  q=Rig(hz=rate,state=state,warm=True);q.keys('+-+');local(q,1)
 for rate,pulses,save in [(44100,1,False),(48000,2,False),(48000,1,True),(96000,2,True)]:
  q=Rig(hz=rate,state=1,warm=True,initial=expected if save else ff)
  if save:
   q.hub(b);q.keys('++--' if pulses==1 else '--++')
  else:
   for i in range(pulses):q.keys('+-+')
  hear(q,pulses,save)
  pair=(2147483630,-2147483630) if rate==44100 else (6701021,-129765)
  count=96 if rate==96000 else 48
  q.set(G+8,0x40000000)
  out=[]
  for i in range(60 if pulses==1 else 190):
   out.append(q.usb(count,pair,delta=1))
   q.tick()
  pcm(q,b''.join(out),pulses,save,pair)
  silent(q);assert not q.sent
  assert q.usb(count,pair)==struct.pack('<ii',pair[0]>>1,pair[1]>>2)*count
 print('PASS local and USB 44.1/48/96 kHz, sample comparison, unequal gains, saturation, unchanged pass-through',flush=True)
def guardtests():
 def ready():
  q=Rig(state=3,warm=True);q.keys('+-+');q.tick(2)
  assert q.get(S+16)==3 and not q.sent
  return q
 for addr,val in [(D,0),(D,2),(D+4,1),(D+8,1),(D+44,0),(G+4,0),(G+8,0),(R,192000),(R,44100),(R+50,-15360),(R+52,-15360),(CH+16,383),(0x20021008,4),(0x20003000,0),(0x20002074,0)]:
  q=ready()
  if addr>=0x20000000:q.c.mm[addr]=val
  elif addr in (R+50,R+52):q.mem[addr:addr+2]=half(val)
  else:q.set(addr,val)
  q.tick();silent(q);assert not q.sent
 for addr in [0x20138008,0x20131000]:
  q=ready()
  for j in range(3):q.tick();q.irq()
  q.c.mm[addr]=0;q.tick();silent(q);assert not any(b''.join(q.sent))
 for addr,val in [(S+16,0),(R,96000),(D+8,1),(G+4,1),(CH+16,383)]:
  q=ready()
  def race(c):
   if c.pc==sy['precall']:
    if addr==CH+16:c.mm[addr]=val
    else:q.set(addr,val)
  q.c.observe=race;q.tick();silent(q);assert not q.sent and q.c.csr==8
 q=ready();q.tick();q.tick(5)
 assert q.get(S+16)==0 and q.get(S+28)==1 and len(q.sent)==1
 q.irq();q.tick();silent(q);assert len(q.sent)==1
 for addr in (CH,CH+8,CH+16,CH+24):
  q=ready();q.tick()
  q.c.mm[addr]^=4;q.irq(382 if addr==CH+24 else 383)
  assert q.get(S+28)==2 and not q.get(S+16) and len(q.sent)==1
 q=ready()
 for i in range(4):q.tick();q.irq()
 q.tick();assert any(q.sent[-1])
 assert not any(q.usb());q.irq();q.tick();silent(q)
 assert len(q.sent)==5 and not any(q.usb())
 q=Rig(state=1,warm=True);q.c.clock=0xffffff99;q.keys('+-+');q.tick(2);q.tick()
 assert q.flight;q.irq();assert q.get(S+36)==1
 q=Rig(state=1,warm=True);q.keys('+-+');q.usb();q.tick(5);silent(q);assert not any(q.usb()) and not q.sent
 for rate in [192000,384000]:
  q=Rig(hz=rate,state=1,warm=True);q.keys('+-+');assert not any(q.usb());silent(q)
 q=Rig(state=1,warm=True);q.keys('+-+');q.set(G+4,0);assert not any(q.usb());silent(q)
 print('PASS channel, gain, enable, pending IRQ, stale clock, mismatched or absent completion, mid-render changes, USB resume',flush=True)
if __name__=='__main__':
 print('Testing',digest,flush=True)
 preset_tests();guardtests();audiotest('--preview' in sys.argv)
 print('PASS',digest,flush=True)
