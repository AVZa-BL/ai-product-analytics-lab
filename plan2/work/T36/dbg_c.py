import tempfile, io, contextlib
from pathlib import Path
from tests import test_retention_replay as t
from tests.case_data import file_set
from analyst_iv_diagnose.cli import main
files = file_set("C")
run = t.prepared(files)
folder = Path(tempfile.mkdtemp())
replay = t.written(run, 1, folder, times=3)
flags = [arg for role, path in files.items() for arg in (f"--{role}", str(path))]
err = io.StringIO()
with contextlib.redirect_stderr(err):
    status = main(["diagnose", *flags, "--replay", str(replay), "--out", str(folder / "out")])
print(status)
print(err.getvalue()[:6000])
