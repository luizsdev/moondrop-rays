"""Fetch only the pinned standard Rays 0.6 update and build RC3 locally."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STOCK = ROOT / 'stock.bin'
SHA = '45983c5596012b77f84542b06517ea546ee81d4ac232d5e236a7c12c63d32189'
PRODUCT = '23d46ee2-3926-4c84-8b40-2fc6f08e12f0'
CATALOG = ('https://cdn-service.moondroplab.tech/api/v1/ota-configs/all'
           f'?productUuid={PRODUCT}&appVersion=web-app')
HOSTS = ('kaigai.cdn.moondroplab.tech', 'cdn.moondroplab.tech')


def get(url):
    # Disable user curl configuration and never follow a redirect.
    return subprocess.run(
        ['curl', '-q', '--proto', '=https', '-fsS', '--max-time', '45',
         '--connect-timeout', '12', '--max-filesize', '1048576', url],
        stdout=subprocess.PIPE, check=True).stdout


def valid(blob):
    return len(blob) == 443320 and hashlib.sha256(blob).hexdigest() == SHA


def fetch():
    if STOCK.is_symlink():
        raise ValueError('Refusing a symbolic link for stock.bin')
    if STOCK.exists():
        if not valid(STOCK.read_bytes()):
            raise ValueError('Existing stock.bin differs. Preserved it. Use a fresh folder.')
        print('Reusing verified stock.bin', flush=True)
        return
    print('Checking the MOONDROP Hub catalog for standard Rays 0.6…', flush=True)
    catalog = json.loads(get(CATALOG))
    if not isinstance(catalog, dict) or catalog.get('code') != 0 or not isinstance(catalog.get('data'), list):
        raise ValueError('Unexpected catalog response')
    matching = [item.get('file') for item in catalog['data']
                if isinstance(item, dict) and item.get('name') == 'Rays 0.6'
                and item.get('version') == '0.6' and item.get('status') == 1
                and item.get('type') == 'CONFIG' and item.get('isSeparatedVersion') is False]
    if len(matching) != 1 or not isinstance(matching[0], str) or not re.fullmatch(
            r'ota-config-file/[A-Za-z0-9_-]+\.bin', matching[0]):
        raise ValueError('No unique compatible Rays 0.6 file in the Hub catalog')
    for host in HOSTS:
        print('Downloading from', host, flush=True)
        try:
            data = get('https://' + host + '/' + matching[0])
        except subprocess.CalledProcessError:
            continue
        if valid(data):
            with STOCK.open('xb') as out:
                out.write(data)
            print('Verified stock.bin SHA-256', SHA, flush=True)
            return
    raise ValueError('No verified download. Check connectivity or use a matching stock.bin.')


if __name__ == '__main__':
    try:
        fetch()
        subprocess.run([sys.executable, '-B', str(ROOT / 'build.py')], check=True)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f'Stopped. Do not use a stale installer. {exc}')
