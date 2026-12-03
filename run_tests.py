import sys
from pathlib import Path

import pytest

if __name__ == "__main__":
    tests_dir = Path(__file__).resolve().parent / "tests"
    sys.exit(pytest.main([str(tests_dir), "-v", *sys.argv[1:]]))
