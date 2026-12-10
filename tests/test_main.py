import json, subprocess, sys, tempfile, unittest
from pathlib import Path
from main import analyze, parse_json

class ProjectTests(unittest.TestCase):
    def test_result_01(self):
        self.assertEqual(analyze({'reviewers': ['r1', 'r2'], 'items': ['a'], 'submitted': [['r1', 'a']]}), {'expected': 2, 'submitted': 1, 'missing': [['r2', 'a']]})

    def test_result_02(self):
        self.assertEqual(analyze({'reviewers': [], 'items': ['a'], 'submitted': []}), {'expected': 0, 'submitted': 0, 'missing': []})

    def test_result_03(self):
        self.assertEqual(analyze({'reviewers': ['r'], 'items': [], 'submitted': []}), {'expected': 0, 'submitted': 0, 'missing': []})

    def test_result_04(self):
        self.assertEqual(analyze({'reviewers': ['r'], 'items': ['x'], 'submitted': [['r', 'x']]}), {'expected': 1, 'submitted': 1, 'missing': []})

    def test_result_05(self):
        self.assertEqual(analyze({'reviewers': ['z', 'a'], 'items': ['b', 'a'], 'submitted': []}), {'expected': 4, 'submitted': 0, 'missing': [['a', 'a'], ['a', 'b'], ['z', 'a'], ['z', 'b']]})

    def test_result_06(self):
        self.assertEqual(analyze({'reviewers': ['r'], 'items': ['a', 'b'], 'submitted': [['r', 'b']]}), {'expected': 2, 'submitted': 1, 'missing': [['r', 'a']]})

    def test_invalid_01(self):
        with self.assertRaises(ValueError): analyze({'reviewers': ['r', 'r'], 'items': [], 'submitted': []})

    def test_invalid_02(self):
        with self.assertRaises(ValueError): analyze({'reviewers': ['r'], 'items': ['a'], 'submitted': [['z', 'a']]})

    def test_invalid_03(self):
        with self.assertRaises(ValueError): analyze({'reviewers': ['r'], 'items': ['a'], 'submitted': [['r', 'a'], ['r', 'a']]})

    def test_invalid_04(self):
        with self.assertRaises(ValueError): analyze({'reviewers': ['r'], 'items': ['a'], 'submitted': [['r']]})

    def test_cli_demo(self):
        run=subprocess.run([sys.executable,'main.py','examples/input.json'],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(run.stdout),json.loads(Path('examples/output.json').read_text()))

    def test_cli_invalid_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'bad.json'; path.write_text('{')
            run=subprocess.run([sys.executable,'main.py',str(path)],capture_output=True,text=True)
            self.assertEqual(run.returncode,2)

    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError): parse_json('{"a":1,"a":2}')
