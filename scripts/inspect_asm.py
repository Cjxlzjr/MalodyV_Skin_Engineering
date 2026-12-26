"""Partial wire inspection for raw protobuf SkinFile bytes. No re-encoding."""
import json
import sys
from pathlib import Path


def fields(data):
    pos = 0

    def varint():
        nonlocal pos
        value = 0
        for shift in range(0, 70, 7):
            if pos >= len(data):
                raise ValueError('truncated varint')
            byte = data[pos]
            pos += 1
            if shift == 63 and byte > 1:
                raise ValueError('varint overflow')
            value |= (byte & 127) << shift
            if byte < 128:
                return value
        raise ValueError('invalid varint')

    while pos < len(data):
        tag = varint()
        num, kind = divmod(tag, 8)
        if not 0 < num < 2**29 or kind not in (0, 1, 2, 5):
            raise ValueError(f'unsupported field {num}, wire {kind}')
        if kind == 0:
            value = varint()
        else:
            size = varint() if kind == 2 else {1: 8, 5: 4}[kind]
            if pos + size > len(data):
                raise ValueError('truncated payload')
            value = data[pos:pos+size]
            pos += size
        yield num, kind, value


def inspect(data):
    modules, descs, tags = [], {}, []
    for number, kind, block in fields(data):
        tags.append([number, kind])
        if (number, kind) != (3, 2):
            continue
        item = dict(types=[], desc=[], fields=[])
        index = len(modules)
        for n, k, v in fields(block):
            item['fields'].append([n, k])
            if (n, k) == (2, 0):
                item['types'].append(v)
            if (n, k) == (3, 2):
                for a, b, s in fields(v):
                    if (a, b) == (3, 2):
                        name = s.decode('utf-8')
                        item['desc'].append(name)
                        if name:
                            descs.setdefault(name, set()).add(index)
        modules.append(item)
    return dict(fields=tags, modules=modules,
                duplicate_desc={k: sorted(v) for k,v in descs.items() if len(v)>1})


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('usage: inspect_asm.py INFO.ASM')
    print(json.dumps(inspect(Path(sys.argv[1]).read_bytes()), indent=2))
