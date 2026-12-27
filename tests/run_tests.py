"""Запуск всех офлайн-тестов без pytest: python3 tests/run_tests.py"""

import importlib
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]


def collect() -> unittest.TestSuite:
    suite = unittest.TestSuite()
    for path in sorted((ROOT / "tests").glob("test_*.py")):
        module = importlib.import_module(path.stem)
        for name in sorted(dir(module)):
            if name.startswith("test_") and callable(getattr(module, name)):
                suite.addTest(unittest.FunctionTestCase(getattr(module, name)))
    return suite


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=1).run(collect())
    sys.exit(0 if result.wasSuccessful() else 1)
