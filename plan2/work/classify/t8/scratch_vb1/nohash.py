import sys, os
sys.path.insert(0, os.getcwd())
import pytest
from analyst_iv_diagnose import verify_binding as vb

calls = []
def boom(self):
    calls.append(type(self).__name__)
    raise AssertionError("hashed " + type(self).__name__)
vb._Cited.__hash__ = boom
vb._Event.__hash__ = boom
code = pytest.main(["tests/test_verify_binding.py", "tests/test_event_frames.py", "-q", "-x", "-p", "no:cacheprovider", "-o", "addopts="])
print("pytest exit", code, "hash calls:", calls)
