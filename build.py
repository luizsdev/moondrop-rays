"""Build an offline installer with the exact RC3 HID reports. Never opens USB."""
import base64
import hashlib
import struct
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STOCK = ROOT / 'stock.bin'
OUTPUT = ROOT / 'build'
SOURCE = ROOT / 'installer'
EXPECTED = '9b8dbf4050c89472e9236c7196381ccba2a95fd481eca63b86673dcb3b58705d'


def reports(image):
    packets = []

    def add(cmd, content=b'', flag=0):
        header = struct.pack('<4sBBBBH', b'BUXX', cmd, 1, len(packets) % 256,
                             flag, len(content))
        packet = header + struct.pack('<I', zlib.crc32(header))
        if content:
            packet += content + struct.pack('<I', zlib.crc32(content))
        packets.append(packet.ljust(512, b'\0'))

    add(16, flag=1)
    for start, size in [(0, 106436), (262144, 181176)]:
        add(32, struct.pack('<4I', 0x48000000 + start, size, 256, 0))
        section = image[start:start+size]
        for i in range(0, size, 256):
            add(33, section[i:i+256])
    add(36)
    result = b''.join(packets)
    if len(packets) != 1128 or hashlib.sha256(result).hexdigest() != EXPECTED:
        raise ValueError('Unexpected RC3 report stream')
    return result


if __name__ == '__main__':
    if not STOCK.is_file() or hashlib.sha256(STOCK.read_bytes()).hexdigest() != '45983c5596012b77f84542b06517ea546ee81d4ac232d5e236a7c12c63d32189':
        sys.exit('Missing or incompatible stock.bin. See README.md for the required 0.6 file.')
    subprocess.run([sys.executable, '-B', str(ROOT/'src/candidate.py')], check=True)
    stream = reports((OUTPUT/'Rays-RC3.bin').read_bytes())
    html = (SOURCE/'template.html').read_text(encoding='utf-8')
    js = (SOURCE/'install.js').read_text(encoding='utf-8')
    page = html.replace('@@JS@@', js).replace('@@DATA@@', base64.b64encode(stream).decode())
    (OUTPUT/'Install.html').write_bytes(page.encode())
    launcher = OUTPUT/'Open.command'
    launcher.write_bytes((SOURCE/'open.sh').read_bytes().replace(b'@@SHA@@', hashlib.sha256(page.encode()).hexdigest().encode()))
    launcher.chmod(0o755)
    print('Built build/Install.html and build/Open.command. No USB access.')
