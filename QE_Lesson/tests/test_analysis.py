"""Parser failure-mode tests with explicitly synthetic text, never scientific data."""
import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from analyze import energy
class ParserTests(unittest.TestCase):
    def test_complete(self):
        with tempfile.NamedTemporaryFile(mode='w+',suffix='.synthetic') as f:
            f.write('SYNTHETIC PARSER TEST\nconvergence has been achieved\n! total energy = -1.25 Ry\nJOB DONE.\n'); f.flush()
            self.assertEqual(energy(f.name),-1.25)
    def test_truncated(self):
        with tempfile.NamedTemporaryFile(mode='w+',suffix='.synthetic') as f:
            f.write('SYNTHETIC PARSER TEST\n! total energy = -1.25 Ry\n');f.flush()
            with self.assertRaises(ValueError): energy(f.name)
    def test_not_converged(self):
        with tempfile.NamedTemporaryFile(mode='w+',suffix='.synthetic') as f:
            f.write('SYNTHETIC PARSER TEST\nconvergence NOT achieved\nJOB DONE.\n');f.flush()
            with self.assertRaises(ValueError): energy(f.name)
if __name__=='__main__':unittest.main()
