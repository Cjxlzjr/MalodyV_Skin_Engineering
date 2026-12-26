"""First exact mismatch in two normalized, ordered JSON arrays."""
import json
import sys
from pathlib import Path


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError('duplicate key')
    return obj


def load(path):
    rows = json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=unique)
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise ValueError('expected array of objects')
    json.dumps(rows, allow_nan=False)
    return rows


def compare(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if json.dumps(x, sort_keys=True) != json.dumps(y, sort_keys=True):
            return dict(index=i, expected=x, actual=y)
    if len(a) != len(b):
        return dict(index=min(len(a),len(b)), expected_count=len(a), actual_count=len(b))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: compare_events.py EXPECTED ACTUAL')
    expected, actual = map(load, sys.argv[1:])
    diff = compare(expected, actual)
    print(json.dumps(diff or dict(matched=len(expected))))
    sys.exit(int(diff is not None))
