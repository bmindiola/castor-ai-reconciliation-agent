"""Test runner script for PyCharm compatibility."""

import sys
import pytest

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "all"

    if target == "unit":
        sys.exit(pytest.main(["tests/unit/", "-v"]))
    elif target == "integration":
        sys.exit(pytest.main(["tests/integration/", "-v"]))
    elif target == "eval":
        sys.exit(pytest.main(["tests/evaluation/", "-v", "-m", "evaluation"]))
    else:
        sys.exit(pytest.main(["tests/", "-v", "--ignore=tests/evaluation", "-k", "not evaluation"]))
