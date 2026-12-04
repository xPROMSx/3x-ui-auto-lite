"""Retained cover resource checks; no publication or services."""
import subprocess
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'assets/cover-sites'

class CoverResources(unittest.TestCase):
    def test_common_content_and_resources(self):
        content=subprocess.run(['python3',str(SOURCE/'tools/test_content.py')],capture_output=True,text=True,timeout=120)
        self.assertEqual(content.returncode,0,content.stderr)
        tracked=subprocess.check_output(['git','-c','safe.directory='+str(ROOT),'ls-files','assets/cover-sites'],cwd=ROOT,text=True)
        self.assertNotIn('__pycache__',tracked);self.assertNotIn('.pyc',tracked)
        self.assertEqual(set(p.name for p in (SOURCE/'templates').iterdir()),{'A1','A2','A3','B1','B2','B3'})


class CoverVariants(unittest.TestCase):
    def check_variant(self, site):
        result = subprocess.run(
            ['python3', str(SOURCE / 'tools/test_variants.py'), site],
            capture_output=True, text=True, timeout=572,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'{site}: 432 combinations', result.stdout)

    def test_a1(self):
        self.check_variant('A1')

    def test_a2(self):
        self.check_variant('A2')

    def test_a3(self):
        self.check_variant('A3')

    def test_b1(self):
        self.check_variant('B1')

    def test_b2(self):
        self.check_variant('B2')

    def test_b3(self):
        self.check_variant('B3')
