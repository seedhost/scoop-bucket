"""Point bucket/seedhost.json at a release: update.py <release.json from GitHub> <its SHA256SUMS.txt>."""
import json
import re
import sys
from pathlib import Path

MANIFEST = Path(__file__).resolve().parent / 'bucket' / 'seedhost.json'


def updated(manifest: dict, release: dict, sums: str) -> dict:
    """The manifest for this release, or the same one when it is not a newer, complete, stable release."""
    match = re.fullmatch(r'v(\d+)\.(\d+)\.(\d+)', release.get('tag_name') or '')
    if not match or release.get('draft') is not False or release.get('prerelease') is not False:
        return manifest
    new = tuple(map(int, match.groups()))
    if new <= tuple(map(int, re.match(r'(\d+)\.(\d+)\.(\d+)', manifest['version']).groups())):
        return manifest
    version = '.'.join(match.groups())
    name = f'SeedHost-{version}-win32-x64.zip'
    if not any(a.get('name') == name and a.get('state') == 'uploaded' for a in release.get('assets') or []):
        return manifest
    found = re.findall(rf'^([0-9a-f]{{64}}) [ *]{re.escape(name)}$', sums, re.M)
    if len(found) != 1:
        raise SystemExit(f'SHA256SUMS.txt has no single checksum for {name}')
    url = f'https://github.com/seedhost/seedhost/releases/download/v{version}/{name}'
    return {**manifest, 'version': version, 'architecture': {'64bit': {'url': url, 'hash': found[0]}}}


if __name__ == '__main__':
    old = json.loads(MANIFEST.read_text(encoding='utf-8'))
    new = updated(old, json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')), Path(sys.argv[2]).read_text(encoding='utf-8'))
    if new != old:
        MANIFEST.write_text(json.dumps(new, indent=4, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print(f"{old['version']} -> {new['version']}")
