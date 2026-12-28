"""Run python -B evals/test_tools.py from the skill root."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from check_lua import check
from inspect_skin import trace
from inspect_asm import inspect
from compare_events import compare, load
from verify_deployment import verify


class Tests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root = Path(d.name)
        self.file = self.root / 'main.lua'

    def test_lua(self):
        self.file.write_bytes(b'\xef\xbb\xbffunction Init() end\nfunction Init() end')
        row = check(self.file)
        self.assertTrue(row['bom'])
        self.assertEqual(row['duplicate_functions'], ['Init'])
        self.file.write_bytes(b'\xff')
        self.assertIn('error',check(self.file))
        self.file.write_text('function Init(')
        self.assertEqual(check(self.file)['syntax'],'rejected')

    def test_entry(self):
        graph = trace(ROOT/'evals/skin','main.lua')
        self.assertEqual(set(graph),{'main.lua','report/clock.lua'})
        self.assertTrue(graph['report/clock.lua']['top_level_return'])
        self.assertFalse(graph['main.lua']['top_level_return'])

    def test_cycle_ambiguity_dynamic(self):
        self.file.write_text('-- require("comment")\nrequire "a"\nrequire(x)\nrequire("missing")')
        (self.root/'a.lua').write_text('require("main")')
        (self.root/'a').mkdir()
        (self.root/'a/init.lua').write_text('return {}')
        graph = trace(self.root,'main.lua')
        self.assertEqual(len(graph),3)
        self.assertEqual(graph['main.lua']['dynamic'],1)
        self.assertEqual(graph['main.lua']['candidates'],{'missing':[], 'a':['a.lua','a/init.lua']})
        with self.assertRaises(ValueError):
            trace(self.root,ROOT/'evals/skin/main.lua')

    def test_editor_trace(self):
        editor = self.root / 'editor'
        editor.mkdir()
        (editor / 'main.elua').write_text('require("util"); require("../bad")')
        (editor / 'util.elua').write_text('Game:WriteFile("x","y")')
        (self.root / 'util.lua').write_text('return {}')
        rows = trace(self.root, 'editor/main.elua')
        self.assertEqual(set(rows), {'editor/main.elua', 'editor/util.elua'})
        self.assertEqual(rows['editor/main.elua']['candidates']['../bad'], [])
        self.assertEqual(rows['editor/util.elua']['scope_warnings'], ['Game.WriteFile'])

    def test_scope_hints(self):
        self.file.write_text('-- Play:SetHP(0)\nfunction OnEditorSeek(t) end\nPlay:IsAuto()')
        self.assertEqual(check(self.file)['scope_warnings'], [])
        self.assertEqual(check(self.file, 'basic')['scope_warnings'], ['OnEditorSeek','Play.IsAuto'])
        self.assertEqual(check(self.file, 'free')['scope_warnings'], ['OnEditorSeek'])
        self.assertEqual(check(self.file, 'editor')['scope_warnings'], ['Play.IsAuto'])

    def test_editor_example(self):
        p = self.root / 'sample.elua'
        p.write_text('function OnEditorNote(n,v) v:SetColor("main",1,2,3) end')
        row = check(p)
        self.assertEqual(row['syntax'], 'parsed')
        self.assertEqual(row['mode'], 'editor')
        self.assertEqual(row['scope_warnings'], [])

    def test_wire(self):
        # SkinFile.module{type:7, meta{desc:"x"}, scenes:{}, triggers:{}}
        sample = bytes.fromhex('1a 0b 10 07 1a 03 1a 01 78 22 00 2a 00')
        r = inspect(sample*2 + bytes.fromhex('78 01'))
        self.assertEqual(r['duplicate_desc'], {'x':[0,1]})
        self.assertEqual(r['modules'][0]['types'],[7])
        self.assertEqual(r['fields'][-1],[15,0])
        self.assertEqual(r['modules'][1]['fields'][-2:],[[4,2],[5,2]])

    def test_malformed(self):
        for b in [b'\0',b'\x1a\x04x',b'\x80'*10,b'\x0b',b'\x10\x80']:
            with self.assertRaises(ValueError):
                inspect(b)

    def test_events(self):
        head, tail = dict(note=7,phase='head'),dict(note=7,phase='tail')
        self.assertIsNone(compare([head,tail],[head,tail]))
        self.assertEqual(compare([head,tail],[head,head,tail])['index'],1)
        self.assertEqual(compare([head,tail],[head])['index'],1)
        self.assertIsNotNone(compare([dict(x=0)],[dict(x=False)]))
        self.assertIsNotNone(compare([dict(x=0)],[dict(x=None)]))

    def test_bad_json(self):
        for bad in ['[{"x":1,"x":2}]','[{"x":NaN}]','[null]','{}']:
            self.file.write_text(bad)
            with self.assertRaises(ValueError):
                load(self.file)

    def test_deployment(self):
        other = self.root/'dest'
        other.mkdir()
        def same():
            return verify(self.root,other,['main.lua'])['main.lua']['match']
        self.assertFalse(same())
        self.file.write_bytes(b'a')
        self.assertFalse(same())
        (other/'main.lua').write_bytes(b'a')
        self.assertTrue(same())
        (other/'main.lua').write_bytes(b'b')
        self.assertFalse(same())
        with self.assertRaises(ValueError):
            verify(self.root,other,['../main.lua'])


if __name__ == '__main__':
    unittest.main()
