"""Decode a read_record capture locally. No device access or write operations."""
import hashlib
import struct
import sys
import zlib
from pathlib import Path


def decode(rows):
    if len(rows) != 12:
        raise ValueError('Expected 12 complete reports')
    for i, row in enumerate(rows):
        address = 0x80000 + min(40 * i, 436)
        if len(row) != 63 or row[:7] != struct.pack('<3BI', 128, 13, 4, address):
            raise ValueError(f'Unexpected report or address at row {i+1}')
    if rows[10][43:47] != rows[11][7:11]:
        raise ValueError('Overlapping reads disagree')
    data = b''.join(x[7:47] for x in rows[:-1]) + rows[-1][11:47]
    print('476-byte settings SHA-256', hashlib.sha256(data).hexdigest())
    if data == bytes([255])*476:
        print('All FF. No saved pair visible. Repeat the read before drawing conclusions.')
        return
    if data[12:14] != b'BA' or data[16:20] != b'RAB1':
        print('No RC3 pair identified. This may be a stock record.')
        return
    if zlib.crc32(data[16:236]) != int.from_bytes(data[236:240], 'little'):
        raise ValueError('Invalid RAB1 CRC. Stop before saving.')
    print('RAB1 CRC verified')
    for name, pos in [('A',20), ('B',86), ('Saved current',152)]:
        index, pre, gain = struct.unpack_from('<Hhh', data, pos+56)
        print(f'{name}   index {index}   preamp {pre/256:.2f} dB   global {gain/256:.2f} dB')
        print('   Hz       Q      dB    Type')
        for i in range(8):
            hz = struct.unpack_from('<H', data, pos+2*i)[0]
            q = struct.unpack_from('<H', data, pos+16+2*i)[0]
            db = struct.unpack_from('<h', data, pos+32+2*i)[0]
            print(f'{hz:5}   {q/256:5.2f}  {db/256:6.2f}    {data[pos+48+i]}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 tools/inspect_record.py capture.hex')
    try:
        decode([bytes.fromhex(line) for line in Path(sys.argv[1]).read_text().splitlines()])
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
