"""Rays only. No USB access. Fixtures from captured responses and stock tables."""
from pathlib import Path
import struct,hashlib
if not __debug__:raise RuntimeError('Assertions required')
here=Path(__file__).resolve().parent
root=here.parent
stock=(root/'stock.bin').read_bytes()
assert hashlib.sha256(stock).hexdigest()=='45983c5596012b77f84542b06517ea546ee81d4ac232d5e236a7c12c63d32189'
def u16(b,i):return int.from_bytes(b[i:i+2],'little')
def half(v):return struct.pack('<H',v&65535)
def word(v):return struct.pack('<I',v&0xffffffff)
def table(p):
 return word(65535)+stock[p+48:p+208]+stock[p+32:p+48]+stock[p+16:p+32]+stock[p:p+16]+bytes([2])*8

from rv import assemble, F, W
import zlib
ILM=0xda04
def official(n):
 r=bytearray(476)
 for i in (0,4,12,240,466,470):r[i:i+2]=half(2)
 r[468:470]=half(1)
 r[242:462]=table(0x13478)
 r[14:16]=half(n)
 r[16:236]=table([0xc354,0xc284,0xc0e4,0xc014,0xc1b4][n])
 return bytes(r)
def identity(r):return r[10:12]+r[14:236]+r[472:474]

def pack(r):return r[180:236]+r[14:16]+r[472:474]+r[10:12]+r[16:20]
def record(a,b,current):
 p=(b'RAB1'+pack(a)+pack(b)+pack(current)).ljust(220,bytes(1))
 return p+word(zlib.crc32(p))

# Embedded emergency EQ parameters. Recreate the fixture from the stock tables.
profiles=bytes.fromhex('140058004a018d041c0cce18e425bc3400019a00cd001a01e600800200014d010000e6fc0000cd019afd4d0100fe00000202020202020202070080fe0000ffff0000320078004001e803280a50140429a438cd000001660133016601cd01cd0000010003000280fe0001000280fd000200000202020202020202070080fc0000ffff0000')
ref_fps2=b'\x01'+official(4)[1:]
current=profiles[66:]
body=b'RAB1'+profiles+current+bytes(18)
backup=(ref_fps2[:12]+half(0x4142)+current[56:58]+body+word(zlib.crc32(body))+
        ref_fps2[240:472]+current[58:60]+bytes(2))
assert hashlib.sha256(backup).hexdigest()=='62e68d6f4055811b12a12820d940135cc926d7d4d523fd31a9dd2154e5204b7b'
coeff=bytes.fromhex('00000040ec7515804391ea3f148aea7fbd6e15c035f2e33fc477bb805f20613f3c88447f6cedbac000000040bef3bb81bd964b3e420c447e4369b4c13535724087473c84f8d6ad3b79b8c37bd3f3dfc3517f3d3ef3abe790cf6e2e330d54186fe01194ce2161b840981c0f93b78e5b3668e3f06c2810ecc804bdb63ca868abb254a354235897544da79ff4df00000040e33f68c1d162aa221dc0973e2f9d55dd')
hifi=(official(0)[:14]+half(7)+word(65535)+coeff+profiles[:56]+bytes(4)+
      official(0)[240:472]+profiles[58:60]+bytes(2))
ff=bytes([255])*476
