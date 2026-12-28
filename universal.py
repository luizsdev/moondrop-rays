"""Maintainer build. Export patch bytes only, never the vendor image or report stream."""
import base64
import hashlib
import json
import sys
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root/'src'))
from candidate import im, used

# Factory coefficient arrays are reconstructed by the browser from stock.bin.
offsets = set(used)
for pos in (0xb4bc+16, 0xb4bc+242):
    offsets.difference_update(range(pos+4, pos+212))
runs = []
for i in sorted(offsets):
    if not runs or runs[-1][1] != i:
        runs.append([i, i])
    runs[-1][1] += 1
patch = [[a, base64.b64encode(im[a:b]).decode()] for a,b in runs]
assert sum(b-a for a,b in runs) < 7000
folder = root/'installer'
js = (folder/'install.js').read_text()
start = js.index('const data =')
end = js.index('const hex =')
js = js[:start] + 'const data = new Uint8Array(1128 * 512)\n' + js[end:]
prep = (folder/'universal.js').read_text().replace('@@PATCHES@@', json.dumps(patch))
assert 'const ready = check()' in js
js = js.replace('const ready = check()', prep + '\nconst ready = prepare()')
html = (folder/'template.html').read_text()
html = html.replace("default-src 'none';", "default-src 'none'; connect-src https://cdn-service.moondroplab.tech https://cdn.moondroplab.tech https://kaigai.cdn.moondroplab.tech;")
html = html.replace('</h1>', '''</h1>
<p>Windows and macOS · Use desktop Chrome, or Edge on Windows. This page fetches official 0.6 from MOONDROP and prepares RC3 in memory. No device access until step 1. Wait for verification below.</p>''')
html = html.replace('@@JS@@',js)
assert '@@' not in html and len(html)<50000
out = root/'build'
out.mkdir(exist_ok=True)
page = out/'Rays-RC3-Universal.html'
page.write_bytes(html.encode())
archive = page.with_suffix('.zip')
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for path, name in [(page, page.name), (folder/'universal.txt','START-HERE.txt')]:
        info = zipfile.ZipInfo(name)
        info.external_attr = 0o100644 << 16
        z.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
print(archive.name,hashlib.sha256(archive.read_bytes()).hexdigest())
