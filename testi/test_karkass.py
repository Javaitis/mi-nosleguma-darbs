"""U0: pārbauda, ka testu palaišana darbojas."""
import sys
import unittest


class TestKarkass(unittest.TestCase):
    def test_python_versija(self):
        self.assertGreaterEqual(sys.version_info[:2], (3, 10))


if __name__ == "__main__":
    unittest.main()
