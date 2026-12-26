"""Compare explicitly selected file pairs. Never write or infer the active copy."""
import argparse
import hashlib
import json
from pathlib import Path, PureWindowsPath


def digest(root, name):
    root = root.resolve(strict=True)
    path = (root / name).resolve()
    if PureWindowsPath(name).anchor or not name or ':' in name or '..' in PureWindowsPath(name).parts or not path.is_relative_to(root):
        raise ValueError('expected in-root relative file')
    if not path.is_file():
        return None
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify(source, target, names):
    results = {}
    for name in names:
        a, b = digest(source,name), digest(target,name)
        results[name] = dict(source=a, destination=b, match=a is not None and a == b)
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('files', nargs='+')
    args = parser.parse_args()
    rows = verify(args.source, args.destination, args.files)
    print(json.dumps(rows, indent=2))
    raise SystemExit(int(any(not row['match'] for row in rows.values())))
