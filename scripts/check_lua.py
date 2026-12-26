"""Static checks only. Never execute the inspected Lua."""
import json
import sys
from pathlib import Path


def check(path):
    data = path.read_bytes()
    result = dict(bom=data.startswith(b'\xef\xbb\xbf'), syntax='unverified',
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
    if len(sys.argv) < 2:
        sys.exit('usage: check_lua.py FILE ...')
    rows = {p: check(Path(p)) for p in sys.argv[1:]}
    print(json.dumps(rows, indent=2))
    sys.exit(int(any(r['bom'] or 'error' in r for r in rows.values())))
