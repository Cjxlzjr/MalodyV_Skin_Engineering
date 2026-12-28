"""Static checks only. Never execute the inspected Lua."""
import argparse
import json
import sys
from pathlib import Path


MODES = ('auto', 'basic', 'free', 'editor')


def mode_for(path, mode):
    if mode == 'auto':
        return 'editor' if path.suffix.lower() == '.elua' else 'auto'
    return mode


def scope_warnings(tree, mode, ast, n):
    """Name-based hints only. Bindings may be shadowed or aliased."""
    if mode == 'auto':
        return []
    suspect = {'Editor'}
    if mode != 'free':
        suspect.update(('Play', 'Note', 'Network'))
    if mode == 'basic':
        suspect.add('Chart')
    callbacks = {'OnEditorNote', 'OnEditorSeek'} if mode != 'editor' else set()
    if mode != 'free':
        callbacks.update(('OnDrawNote', 'OnProcessNote', 'OnNoteMove', 'OnResponse'))
    if mode == 'editor':
        callbacks.update(('OnInput', 'OnHit', 'OnKey', 'OnFinish'))
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, n.Function) and isinstance(node.name, n.Name):
            if node.name.id in callbacks:
                found.add(node.name.id)
        if isinstance(node, n.Invoke):
            owner, method = node.source, node.func
        elif isinstance(node, n.Index):
            owner, method = node.value, node.idx
        else:
            continue
        if isinstance(owner, n.Name) and isinstance(method, n.Name):
            if owner.id in suspect or (mode == 'editor' and owner.id == 'Game'
                    and method.id in {'WriteFile', 'WriteFileChart', 'SetFieldMeta'}):
                found.add(owner.id + '.' + method.id)
    return sorted(found)


def check(path, mode='auto'):
    mode = mode_for(path, mode)
    data = path.read_bytes()
    result = dict(mode=mode, scope_warnings=[], bom=data.startswith(b'\xef\xbb\xbf'), syntax='unverified',
                  requires=[], dynamic=0, duplicate_functions=[])
    try:
        source = data.decode('utf-8-sig')
    except UnicodeDecodeError as exc:
        return dict(result, error=str(exc))
    try:
        from luaparser import ast, astnodes as n
    except ImportError:
        return dict(result, error='luaparser unavailable')
    try:
        tree = ast.parse(source)
    except Exception as exc:
        return dict(result, error=str(exc), syntax='rejected')
    result['syntax'] = 'parsed'
    result['scope_warnings'] = scope_warnings(tree, mode, ast, n)
    defined = set()
    for item in tree.body.body:
        if isinstance(item, n.Function) and isinstance(item.name, n.Name):
            if item.name.id in defined:
                result['duplicate_functions'].append(item.name.id)
            defined.add(item.name.id)
    result['top_level_return'] = any(isinstance(x, n.Return) for x in tree.body.body)
    for node in ast.walk(tree):
        if isinstance(node, n.Call) and isinstance(node.func, n.Name) and node.func.id == 'require':
            if len(node.args) == 1 and isinstance(node.args[0], n.String):
                result['requires'].append(node.args[0].s.decode('utf8','replace'))
            else:
                result['dynamic'] += 1
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=MODES, default='auto')
    parser.add_argument('files', nargs='+')
    args = parser.parse_args()
    rows = {p: check(Path(p), args.mode) for p in args.files}
    print(json.dumps(rows, indent=2))
    sys.exit(int(any(r['bom'] or 'error' in r for r in rows.values())))
