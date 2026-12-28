"""Assemble a standalone page with the same JS implementation used in tests."""
from argparse import ArgumentParser
from pathlib import Path
from base64 import b64encode
from hashlib import sha256

HERE = Path(__file__).resolve().parent
TARGET = HERE.parents[1] / 'Profile.html'


def assemble():
    text = (HERE/'page.html').read_text(encoding='utf8')
    hashes = []
    for token, fname in [('PROFILE_ENGINE', 'profiles.js'), ('PAIR_ENGINE', 'coupled/pair.js'),
                         ('PROFILE_VIEW', 'view.js')]:
        marker = '/* '+token+' */'
        value = (HERE/fname).read_text(encoding='utf8').rstrip()
        if text.count(marker) != 1 or '</script' in value.lower():
            raise ValueError('Check the source template and script tags')
        text = text.replace(marker, value)
        digest = b64encode(sha256(('\n'+value+'\n').encode('utf8')).digest()).decode('ascii')
        hashes.append("'sha256-"+digest+"'")
    return text.replace('@@SCRIPT_HASHES@@', ' '.join(hashes))


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    body = assemble()
    if args.write:
        TARGET.write_text(body, encoding='utf8', newline='\n')
    if TARGET.read_text(encoding='utf8') != body:
        raise SystemExit('Stale Profile.html, rerun with --write after reviewing changes')
    print('PASS offline page and source files agree.')
