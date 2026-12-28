"""Trace ordinary literal require candidates under a confirmed skin root."""
import argparse
import json
import re
from pathlib import Path
from check_lua import MODES, check, mode_for


def trace(root, entry, mode='auto'):
    root = root.resolve(strict=True)
    first = (root / entry).resolve(strict=True)
    if not first.is_relative_to(root) or first.suffix.lower() not in ('.lua', '.elua'):
        raise ValueError('expected an in-root Lua entry')
    mode = mode_for(first, mode)
    stack, seen, rows = [first], set(), {}
    while stack:
        path = stack.pop()
        if path in seen:
            continue
        seen.add(path)
        row = check(path, mode)
        rows[path.relative_to(root).as_posix()] = row
        edges = row['candidates'] = {}
        for name in row['requires']:
            matches = edges[name] = []
            if mode == 'editor':
                if re.fullmatch(r'[\w-]+', name):
                    candidate = (root / 'editor' / (name + '.elua')).resolve()
                    if candidate.is_relative_to(root) and candidate.is_file():
                        matches.append(candidate.relative_to(root).as_posix())
                        stack.append(candidate)
                continue
            if not re.fullmatch(r'[\w-]+(?:[./][\w-]+)*', name):
                continue
            stem = name.replace('.', '/')
            for tail in (stem + '.lua', stem + '/init.lua'):
                candidate = (root / tail).resolve()
                if candidate.is_relative_to(root) and candidate.is_file():
                    matches.append(candidate.relative_to(root).as_posix())
                    stack.append(candidate)
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=MODES, default='auto')
    parser.add_argument('root', type=Path)
    parser.add_argument('entry')
    args = parser.parse_args()
    rows = trace(args.root, args.entry, args.mode)
    print(json.dumps(rows, indent=2))
    raise SystemExit(int(any('error' in r or r['bom'] or r['dynamic'] or
                             any(len(v) != 1 for v in r['candidates'].values())
                             for r in rows.values())))
