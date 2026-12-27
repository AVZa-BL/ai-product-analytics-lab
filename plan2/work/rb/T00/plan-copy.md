## Task T00 — Scaffold: package, CI job, independence guard

**Why.** This task creates the project every later task builds on: the package `analyst_iv_diagnose`, the environment every later command assumes (slice 1 installed from its folder, then this project) and the CI job, in the same change as the first code. It also adds the tests that keep the independence rule true: the lab is named nowhere in the project, nothing imports Referee, numpy, scipy or yaml, no file assigns to an attribute of a slice 1 module, the part of slice 1 that the project imports (the package root and `analyst_iv.proposers`) loads with those four and the SDK blocked, and no test can see a credential or reach a network (the guard of `tests/conftest.py`).

**Files.**
- Create: `analyst-iv-diagnose/pyproject.toml`, `analyst-iv-diagnose/.gitignore`, `analyst-iv-diagnose/src/analyst_iv_diagnose/__init__.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/readers/__init__.py`, `analyst-iv-diagnose/tests/__init__.py`
- Create, whole files derived from slice 1's plan tree (their first lines name the origin): `analyst-iv-diagnose/tests/conftest.py` (kept whole), `analyst-iv-diagnose/tests/test_independence.py` (adapted)
- Modify: `.github/workflows/ci.yml` (outside `analyst-iv-diagnose/`; quoted as a patch)

**Depends on.** nothing in this plan; slice 1 must be built (see *Environment*).

This is the one task that does not begin with a failing test. The environment needs the project files (the editable install stops with `'src' does not exist or is not a directory` when `src/` is missing), and the tests need the environment, so the order is: project files, environment, tests, passing run. The evidence record of Step 5 is what shows that the tests fail when a boundary is crossed.

### Step 1 — create the project files and the CI job

`pyproject.toml` is slice 1's with this project's name, description and console script. Its `dependencies` hold `defusedxml>=0.7,<1`, which the Word reader of the door task imports: slice 1 declares it too, and this project declares it because it imports it itself. Slice 1 is a sibling in this repository, on no index, installed from its folder first in the same command (Step 2) and not declared; the SDK comes with its `llm` extra, which is also why this project has no `llm` extra of its own. python-docx and lxml are not used: the Word reader reads the file as a zip with `defusedxml`. Referee is neither installed nor imported. The ruff and pytest settings are slice 1's. `[project.scripts]` registers `analyst-iv-diagnose`, which points at the module the command-line task writes: until then the script fails with `ModuleNotFoundError` (the install does not mind). There is no `readme` key: the README is written by a later task. `.gitignore` holds `/out/` because the demo commands of later tasks write there; it is created here so that no later task edits it. `readers/__init__.py` is here so that no reader task owns the package file.

<!-- file: analyst-iv-diagnose/pyproject.toml -->
```toml
[build-system]
requires = ["setuptools>=75"]
build-backend = "setuptools.build_meta"

[project]
name = "analyst-iv-diagnose"
version = "0.1.0"
description = "Reads the strict files of a metric that moved between two windows and writes a diagnosis of where it moved, in which code checks the numbers, the citations and the listed words of every sentence"
requires-python = ">=3.12,<3.13"
# Analyst's IV (slice 1) is a sibling in this repository and is installed from its folder first, in
# the same command: uv pip install -e "../analyst-iv[llm]" -e '.[dev]'. It is on no index, so it is
# not listed here, and neither is the SDK, which the `llm` extra of slice 1 brings. Referee is
# neither installed nor imported.
dependencies = ["defusedxml>=0.7,<1"]

[project.optional-dependencies]
dev = [
  "pytest>=8.3,<9",
  "ruff>=0.12,<1",
]

[project.scripts]
analyst-iv-diagnose = "analyst_iv_diagnose.cli:main"

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-ra"

[tool.ruff]
target-version = "py312"
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]
```

<!-- file: analyst-iv-diagnose/.gitignore -->
```
# Results written by the demo commands
/out/
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/__init__.py -->
```python
"""Analyst's IV Diagnose: where a metric moved, with every figure computed by code."""

__version__ = "0.1.0"
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/readers/__init__.py -->
```python
"""Readers of the strict input files: rows to typed tables."""
```

The CI job is written for this project, in the manner of the other jobs of `ci.yml`: it installs slice 1 with its `llm` extra and then the project, not Referee, and it is appended after the last job of the file (`ci.yml` has no job for slice 1). The patch adds the output `analyst_iv_diagnose` to the `changes` job, with the lines that set it, and appends the job `analyst-iv-diagnose-quality-gate`; no other flag changes. The output is named `analyst_iv_diagnose` because it is also a shell variable, and a variable cannot hold a hyphen; the job id keeps the hyphens. The output is set on a push, on a change under `.github/`, and on a pull request that touches `analyst-iv-diagnose/` or `analyst-iv/`: a change to slice 1 runs this project's tests too, and the trailing slash keeps a look-alike folder such as `analyst-iv-diagnosex/` out. A change under `referee/` does not set it, because this project does not use Referee. The diff is applied with `git apply`, from the repository root.

<!-- patch: .github/workflows/ci.yml -->
```diff
--- a/.github/workflows/ci.yml
+++ b/.github/workflows/ci.yml
@@ -32,6 +32,7 @@
       referee: ${{ steps.filter.outputs.referee }}
       tracewright: ${{ steps.filter.outputs.tracewright }}
       specwright: ${{ steps.filter.outputs.specwright }}
+      analyst_iv_diagnose: ${{ steps.filter.outputs.analyst_iv_diagnose }}
     steps:
       - uses: actions/checkout@v4
         with:
@@ -42,26 +43,29 @@
           BASE_SHA: ${{ github.event.pull_request.base.sha }}
           HEAD_SHA: ${{ github.event.pull_request.head.sha }}
         run: |
-          lab=false; referee=false; tracewright=false; specwright=false
+          lab=false; referee=false; tracewright=false; specwright=false; analyst_iv_diagnose=false
           if [ "$EVENT_NAME" != "pull_request" ]; then
-            lab=true; referee=true; tracewright=true; specwright=true
+            lab=true; referee=true; tracewright=true; specwright=true; analyst_iv_diagnose=true
           else
             files=$(git diff --name-only "$BASE_SHA...$HEAD_SHA")
             echo "$files"
             if echo "$files" | grep -q '^\.github/'; then
-              lab=true; referee=true; tracewright=true; specwright=true
+              lab=true; referee=true; tracewright=true; specwright=true; analyst_iv_diagnose=true
             fi
             if echo "$files" | grep -q '^analytics-lab/'; then lab=true; fi
             if echo "$files" | grep -q '^referee/'; then referee=true; fi
             if echo "$files" | grep -q '^tracewright/'; then tracewright=true; fi
             # Specwright builds on Referee and Tracewright, so a change to either runs its tests too
             if echo "$files" | grep -q '^\(specwright\|referee\|tracewright\)/'; then specwright=true; fi
+            # Analyst's IV Diagnose imports Analyst's IV and not Referee, so a change to Analyst's IV runs its tests too
+            if echo "$files" | grep -q '^\(analyst-iv-diagnose\|analyst-iv\)/'; then analyst_iv_diagnose=true; fi
           fi
           {
             echo "lab=$lab"
             echo "referee=$referee"
             echo "tracewright=$tracewright"
             echo "specwright=$specwright"
+            echo "analyst_iv_diagnose=$analyst_iv_diagnose"
           } >> "$GITHUB_OUTPUT"
 
   shared-quality-gate:
@@ -199,3 +203,22 @@
         run: ruff check src tests
       - name: Test
         run: python -m pytest -q
+
+  analyst-iv-diagnose-quality-gate:
+    needs: changes
+    if: needs.changes.outputs.analyst_iv_diagnose == 'true'
+    runs-on: ubuntu-latest
+    defaults:
+      run:
+        working-directory: analyst-iv-diagnose
+    steps:
+      - uses: actions/checkout@v4
+      - uses: actions/setup-python@v5
+        with:
+          python-version: "3.12"
+      - name: Install projects
+        run: python -m pip install uv && uv pip install --system -e "../analyst-iv[llm]" -e '.[dev]'
+      - name: Lint
+        run: ruff check src tests
+      - name: Test
+        run: python -m pytest -q
```

### Step 2 — create the environment

This needs `uv` and a Python 3.12 on the machine. From `analyst-iv-diagnose/`:

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -e "../analyst-iv[llm]" -e '.[dev]'
```

The second command installs slice 1 from its folder with its `llm` extra (the SDK comes as the extra, defusedxml as one of its dependencies, which this project declares too), then this project with its `dev` extra (pytest and ruff). From here on every command is typed with the venv active (`source .venv/bin/activate`, or `.venv/bin` first on the PATH). One import line checks the install: this project, slice 1, and two libraries that slice 1 brings with it (defusedxml and the SDK).

```text
$ python -c "import analyst_iv_diagnose, analyst_iv, defusedxml, anthropic; print(analyst_iv_diagnose.__version__, analyst_iv.__version__)"
0.1.0 0.1.0
```

### Step 3 — write the tests

| Test | Guards | Missed without it |
| --- | --- | --- |
| `test_the_project_keeps_inside_its_boundaries[lab-not-named]` | No `*.py` file of `src/` or `tests/`, no `pyproject.toml`, no `README.md` (once the file exists) and no file of `examples/` (read as bytes, so a picture counts) names the analytics lab, in either spelling. The needles are written in halves, so this file does not match itself. | A lab import, a lab dependency, or a brief, a table or a README that names the lab passes CI. `docs/` is left out: the design written there names the lab to say what the project does not depend on. |
| `test_the_project_keeps_inside_its_boundaries[no-referee-numpy-scipy-yaml]` | No file of `src/` or `tests/` imports Referee, numpy, scipy or yaml, at any depth: a lazy import inside a function counts. | An import that works only on a machine where Referee is installed, and breaks for anyone else. |
| `test_the_project_keeps_inside_its_boundaries[no-assignment-to-slice-1]` | No file of `src/` or `tests/` sets, deletes or patches an attribute of a slice 1 module: by assignment, through an alias or a name imported from the module, or by `setattr`, `delattr`, `patch` or `patch.object`. Slice 2 calls slice 1 and does not change it. | A test or a module that patches slice 1 at run time, so that the slice 1 the tests see is not the one that ships. |
| the three rows above, first assertion | The scan found source files. | A moved or renamed `src/` makes the three rows pass on nothing. |
| `test_the_scan_for_assignments_to_slice_1_sees_each_way_to_assign` (9 rows) | The scan of the row above, run on nine short snippets: an assignment through the package name, through an alias, a `del`, `setattr`, `delattr`, `patch` and `patch.object` are seen; a read of an attribute, and an assignment to an attribute of this project's own package (whose name starts with slice 1's), are not. | The row above is run on a tree that has nothing to patch, so a branch of the scan that stopped working would go on passing. |
| `test_the_modules_of_slice_1_that_are_imported_load_without_referee_or_the_sdk` | In a fresh interpreter with Referee, numpy, scipy, yaml and the SDK set to `None` in `sys.modules`, the module this project imports from slice 1 (`analyst_iv.proposers`, and the package root that every import runs first) loads. | A change to slice 1 that makes `analyst_iv.proposers`, a module it imports or the package root import Referee, numpy, scipy, yaml or the SDK: on a machine where Referee is installed a plain import of that module still succeeds, so only the blocked load fails (shown by Step 5). |
| `test_a_test_sees_no_credential_and_has_no_way_out` (13 rows) | The fixture `isolated_from_real_credentials` of `conftest.py` (autouse), seen from inside a test: no `ANTHROPIC_*` variable, no proxy variable, and each of thirteen ways out refused with the guard's message. | A guard that lets one of them through is one a developer weakens to run a live test. |
| `test_the_guard_holds_on_a_machine_with_a_key_a_proxy_and_a_home_set` | The same thirteen rows in a fresh pytest run that starts with a key, a token, eight spellings of a proxy variable and the three home variables set. | A fixture that stops removing a credential, a profile or a spelling of a proxy variable: the rows above pass on a machine that has none of them. |

`conftest.py` is slice 1's guard, kept whole: its first lines name the file of slice 1's plan tree that it comes from. `test_independence.py` keeps `mentions`, `imports` and the whole guard half (the last two rows of the table) from slice 1's file, and adds the scan for assignments, the test of that scan and the load of the package root and `analyst_iv.proposers`; its first lines name the file it comes from and what is kept. `tests/__init__.py` is empty: it lets later tests import shared helpers as `tests.<name>`.

<!-- file: analyst-iv-diagnose/tests/__init__.py -->
```python
```

<!-- file: analyst-iv-diagnose/tests/conftest.py -->
```python
# Origin: slice 1's tests/conftest.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept whole.
"""Fixtures shared by the Analyst's IV test modules."""

import os
import socket

import pytest


@pytest.fixture(autouse=True)
def isolated_from_real_credentials(monkeypatch, tmp_path_factory):
    """No test may reach a real API, whatever is installed on the machine running it.

    Credentials can come from ANTHROPIC_* variables or from a profile under the home directory
    (`ant auth login`), so both are removed. ANTHROPIC_CONFIG_DIR is deliberately not set: the SDK
    treats it as an explicit choice and fails differently. A proxy variable is removed too, in every
    spelling: the HTTP library the SDK uses reads it, and a SOCKS one makes it import a package that
    this project does not install, so a developer's proxy must not decide whether the suite passes.
    As a last line of defence, a test that connects or sends to an address, or looks a name up,
    fails, this machine included, so that a proxy on it is no way out either (the HTTP library is
    replaced by a mock transport wherever a test needs a response, and a mock opens no socket).
    """
    for name in [n for n in os.environ if n.startswith("ANTHROPIC_")]:
        monkeypatch.delenv(name, raising=False)
    for name in [n for n in os.environ if n.lower().endswith("_proxy")]:
        monkeypatch.delenv(name, raising=False)
    home = tmp_path_factory.mktemp("home")
    for name in ("HOME", "USERPROFILE", "XDG_CONFIG_HOME"):
        monkeypatch.setenv(name, str(home))

    def refuse_address(self, *args, **kwargs):
        pytest.fail(f"a test tried to reach {args[-1]!r} over the network")

    def refuse_lookup(host, *args, **kwargs):
        pytest.fail(f"a test tried to look up {host!r} on the network")

    for method in ("connect", "connect_ex", "sendto"):
        monkeypatch.setattr(socket.socket, method, refuse_address)
    monkeypatch.setattr(socket, "getaddrinfo", refuse_lookup)
```

<!-- file: analyst-iv-diagnose/tests/test_independence.py -->
```python
# Origin: slice 1's tests/test_independence.py as its plan tree wrote it (commit d9a6907; not on
# main). Kept as written there: `mentions`, `imports` and the guard half, from the comment above
# REAL_HOME to the end of the file.
"""Does the project keep to its boundaries: no lab, no Referee, nothing undeclared, slice 1 left as
it is, and no real credential or network for a test?

The lab's name is searched for in the code, the tests, the project file, the README and the
examples. `docs/` is left out: the documents written there name the lab, as they must to say what
this project does not depend on.
"""

import ast
import os
import socket
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parent.parent
SRC = sorted((ROOT / "src").rglob("*.py"))
TESTS = sorted((ROOT / "tests").rglob("*.py"))
PYPROJECT = ROOT / "pyproject.toml"
# The README is written by a later task: until the file exists there is nothing in it to scan.
READMES = [path for path in (ROOT / "README.md",) if path.exists()]
EXAMPLES = sorted(path for path in (ROOT / "examples").rglob("*") if path.is_file())
# Spelled in two parts so that this file does not match itself (a test's name counts too).
LAB = ("analytics" + "_lab", "analytics" + "-lab")
# Slice 1 reaches Referee, and Referee brings numpy and scipy; slice 1 itself installs yaml. This
# project imports none of the four, whatever is installed on the machine that runs the tests.
NOT_INSTALLED = ("referee", "numpy", "scipy", "yaml")
# The modules of slice 1 that this project imports, besides the package itself.
IMPORTED = ("proposers",)
# The calls that set or remove an attribute of the object, or of the dotted name, given first: the
# built-ins, pytest's `monkeypatch`, and `patch` and `patch.object` of `unittest.mock`.
PATCHERS = ("setattr", "delattr", "patch", "object")


def mentions(path: Path, names: tuple[str, ...]) -> bool:
    """The file holds one of the names, in code, a comment or a string; a file may be a picture."""
    data = path.read_bytes()
    return any(name.encode() in data for name in names)


def imports(path: Path, names: tuple[str, ...]) -> bool:
    """The file imports a package of one of the names, at any depth (a lazy import counts)."""
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            modules = [node.module or ""]
        else:
            continue
        if any(module.split(".")[0] in names for module in modules):
            return True
    return False


def assigns(path: Path, names: tuple[str, ...]) -> bool:
    """The file sets, deletes or patches an attribute of a package of one of the names, or of
    something it imports from one. What it imports is a module or a class, and both are slice 1's:
    the scan does not tell them apart."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    bound: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            bound |= {
                alias.asname or alias.name.split(".")[0]
                for alias in node.names
                if alias.name.split(".")[0] in names
            }
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] in names:
                bound |= {alias.asname or alias.name for alias in node.names}

    def theirs(node: ast.expr) -> bool:
        # `a.b.c` leads back to the name `a`, and the string "a.b.c" to the package `a`.
        while isinstance(node, ast.Attribute):
            node = node.value
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value.split(".")[0] in names
        return isinstance(node, ast.Name) and node.id in bound

    for node in ast.walk(tree):
        if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store | ast.Del):
            if theirs(node.value):
                return True
        elif isinstance(node, ast.Call):
            func = node.func
            called = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            if called in PATCHERS and any(theirs(target) for target in node.args[:1]):
                return True
    return False


@pytest.mark.parametrize(
    ("offends", "names", "files"),
    [
        pytest.param(
            mentions, LAB, [*SRC, *TESTS, PYPROJECT, *READMES, *EXAMPLES], id="lab-not-named"
        ),
        pytest.param(imports, NOT_INSTALLED, [*SRC, *TESTS], id="no-referee-numpy-scipy-yaml"),
        pytest.param(assigns, ("analyst_iv",), [*SRC, *TESTS], id="no-assignment-to-slice-1"),
    ],
)
def test_the_project_keeps_inside_its_boundaries(offends, names, files) -> None:
    assert SRC, "no source files found, so the scan would pass on nothing"
    offenders = [str(path.relative_to(ROOT)) for path in files if offends(path, names)]
    assert offenders == []


@pytest.mark.parametrize(
    ("source", "offends"),
    [
        pytest.param(
            "import analyst_iv.readers.text\nanalyst_iv.readers.text.read_text = None",
            True,
            id="the-package-name",
        ),
        pytest.param(
            "import analyst_iv.proposers as p\np.DEFAULT_MODEL = 'x'", True, id="an-alias"
        ),
        pytest.param(
            "from analyst_iv import proposers as p\ndel p.DEFAULT_MODEL", True, id="a-delete"
        ),
        pytest.param(
            "from analyst_iv.readers import text\nsetattr(text, 'X', 1)", True, id="setattr"
        ),
        pytest.param("from analyst_iv import vocab\ndelattr(vocab, 'X')", True, id="delattr"),
        pytest.param("patch('analyst_iv.vocab.X', 1)", True, id="patch"),
        pytest.param(
            "from analyst_iv import vocab\npatch.object(vocab, 'X', 1)", True, id="patch-object"
        ),
        pytest.param("from analyst_iv import vocab\nunits = vocab.UNITS", False, id="a-read"),
        pytest.param(
            "from analyst_iv_diagnose import header\n"
            "header.X = 1\nsetattr(header, 'X', 1)\npatch('analyst_iv_diagnose.header.X', 1)",
            False,
            id="slice-2-itself",
        ),
    ],
)
def test_the_scan_for_assignments_to_slice_1_sees_each_way_to_assign(
    tmp_path, source, offends
) -> None:
    # The scan is code with branches and the project has nothing to patch, so on the real files
    # alone a branch that stopped working would go on passing.
    snippet = tmp_path / "snippet.py"
    snippet.write_text(source, encoding="utf-8")

    assert assigns(snippet, ("analyst_iv",)) is offends


def test_the_modules_of_slice_1_that_are_imported_load_without_referee_or_the_sdk() -> None:
    # A fresh interpreter: this process has loaded some of them already. A name set to None in
    # sys.modules is refused by the import system whether or not the package is installed, so a
    # change of slice 1 that makes one of them reach Referee fails here on any machine.
    blocked = ("referee", "numpy", "scipy", "yaml", "anthropic")
    code = "import sys\n"
    code += "".join(f"sys.modules[{name!r}] = None\n" for name in blocked)
    code += "".join(f"import analyst_iv.{name}\n" for name in IMPORTED)

    done = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, check=False
    )

    assert done.returncode == 0, done.stderr


# What a test may not do: see a credential or a profile of the machine, or leave it. The guard of
# conftest.py is tried from inside a test, with a proxy on this machine, a lookup of the API's own
# name and a connection to its port among the ways out (a guard that let one of them through is a
# guard that a developer weakens to run a live test), and below from a fresh pytest run on a machine
# that has a key, a profile and every spelling of a proxy set, a SOCKS one too (the HTTP library
# then wants a package that is not installed).
REAL_HOME = "/home/a-real-user"
OUTSIDE, PROXY = ("192.0.2.1", 80), ("127.0.0.1", 3128)
API = ("api.anthropic.com", 443)
HOMES = ("HOME", "USERPROFILE", "XDG_CONFIG_HOME")
# The HTTP library reads a proxy variable in any case, so two spellings that no one writes are here.
PROXIES = (
    "ALL_PROXY",
    "all_proxy",
    "All_Proxy",
    "HTTPS_PROXY",
    "https_proxy",
    "https_Proxy",
    "HTTP_PROXY",
    "http_proxy",
)
SOCKS = "socks5://127.0.0.1:1080"


def with_a_socket(family: int, kind: int, address: Any) -> Callable[[socket.socket], None]:
    """A way out through a socket of another family or type than the one the test is given. The
    guard replaces the methods of the class, so an object with these two attributes is refused as a
    socket is: none is opened, and a machine without IPv6 can still say what IPv6 does."""

    def way_out(sock: socket.socket) -> None:
        socket.socket.connect(SimpleNamespace(family=family, type=kind), address)  # type: ignore[arg-type]

    return way_out


WAYS_OUT = {
    "connect": lambda sock: sock.connect(OUTSIDE),
    "connect-to-a-proxy-on-this-machine": lambda sock: sock.connect(PROXY),
    "connect-to-the-api-port": lambda sock: sock.connect(API),
    "connect-to-localhost-by-name": lambda sock: sock.connect(("localhost", PROXY[1])),
    "connect-to-the-ipv6-loopback-by-name": lambda sock: sock.connect(("::1", PROXY[1])),
    "connect-to-another-loopback-address": lambda sock: sock.connect(("127.0.0.2", PROXY[1])),
    "connect-with-a-stream-socket": with_a_socket(socket.AF_INET, socket.SOCK_STREAM, OUTSIDE),
    "connect-over-ipv6": with_a_socket(socket.AF_INET6, socket.SOCK_STREAM, ("::1", PROXY[1])),
    "connect-over-a-unix-socket": with_a_socket(socket.AF_UNIX, socket.SOCK_STREAM, "/run/x.sock"),
    "connect_ex": lambda sock: sock.connect_ex(OUTSIDE),
    "sendto": lambda sock: sock.sendto(b"x", OUTSIDE),
    "name-lookup": lambda sock: socket.getaddrinfo("example.invalid", 443),
    "name-lookup-of-the-api": lambda sock: socket.getaddrinfo(*API),
}


@pytest.mark.parametrize("way_out", WAYS_OUT.values(), ids=WAYS_OUT)
def test_a_test_sees_no_credential_and_has_no_way_out(way_out) -> None:
    assert [name for name in os.environ if name.startswith("ANTHROPIC_")] == []
    assert [name for name in PROXIES if name in os.environ] == []
    assert REAL_HOME not in [os.environ[name] for name in HOMES]
    with socket.socket(type=socket.SOCK_DGRAM) as sock:
        with pytest.raises(pytest.fail.Exception, match="a test tried to"):
            way_out(sock)


def test_the_guard_holds_on_a_machine_with_a_key_a_proxy_and_a_home_set() -> None:
    # This process is clean already, so only a fresh one shows what the guard hides.
    proxy = f"http://{PROXY[0]}:{PROXY[1]}"
    env = {
        **os.environ,
        "ANTHROPIC_API_KEY": "sk-ant-not-a-key",
        "ANTHROPIC_AUTH_TOKEN": "not-a-token",  # a key is not the only credential of the prefix
        **{name: SOCKS if name.lower() == "all_proxy" else proxy for name in PROXIES},
        **dict.fromkeys(HOMES, REAL_HOME),
    }
    probe = f"{__file__}::test_a_test_sees_no_credential_and_has_no_way_out"
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", probe]

    done = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, check=False)

    assert done.returncode == 0, done.stdout
```

### Step 4 — run the tests and lint and watch them pass

CI runs `python -m pytest -q` and `ruff check src tests` over the whole tree. Each task of the plan first runs its own files and quotes the output, so that each quoted command means the same thing at its own point of the plan, and then types the whole-suite line, whose output changes with every task and is not quoted.

```text
$ python -m pytest tests/test_independence.py -q
...........................                                              [100%]
27 passed in 0.XXs
```

```text
$ ruff check src/analyst_iv_diagnose/__init__.py src/analyst_iv_diagnose/readers/__init__.py tests/__init__.py tests/conftest.py tests/test_independence.py
All checks passed!
```

The whole suite and the linter over everything built so far, which also run the tests of the earlier tasks, so that a task that crosses a boundary of an earlier one fails here and not only in CI. The output is not quoted: it changes with every task.

```bash
python -m pytest -q && ruff check src tests
```

### Step 5, evidence (a record, not a step)

The writers made **57 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, with the task's tests run against it and the change undone. Every one was refused by at least one test.
The changes are to the files that the scans read (the lab named in a README, in a comment of `src`, in `pyproject.toml`, in a test and in an example file; numpy imported lazily in `src`, yaml in a test, Referee and scipy in `src`; a source file and a test that patch slice 1; `src/` emptied), to the scan for assignments itself (each way to assign and each way to name slice 1 made blind or too wide, one at a time), to slice 1 (a copy in which `proposers.py`, the `documents.py` that it imports, or the `__init__.py` of the package imports Referee, numpy, scipy, yaml or the SDK) and to the guard of `tests/conftest.py` (each variable group not cleared, each home variable not repointed, each of `connect`, `connect_ex`, `sendto` and `getaddrinfo` left open, a loopback address or name, port 443, a lookup of the API's name and each of an IPv6, a unix and a stream socket let through, the fixture no longer applied to every test). Each change is refused in both a machine's own environment and a bare environment (no key, no proxy, only the search path and a home folder set). One row of the test for the scan, `monkeypatch.setattr` given a dotted name, is not in the task, as redundant: every change it refuses is refused by another row, and all of them are refused without it.

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add .github/workflows/ci.yml analyst-iv-diagnose/.gitignore analyst-iv-diagnose/pyproject.toml analyst-iv-diagnose/src/analyst_iv_diagnose/__init__.py analyst-iv-diagnose/src/analyst_iv_diagnose/readers/__init__.py analyst-iv-diagnose/tests/__init__.py analyst-iv-diagnose/tests/conftest.py analyst-iv-diagnose/tests/test_independence.py &&
  git commit -m "feat(analyst-iv-diagnose): scaffold the project, its CI job and its boundary tests"
)
```

**Limits.**
- Not built here: `cli.py` (the console script fails with `ModuleNotFoundError` until the command-line task) and the READMEs, which the last built task writes; the scan for the lab's name reads `analyst-iv-diagnose/README.md` as soon as the file exists.
- Left out, each because nothing would break or be missed without it: a test of `__version__`, a test that reads `ci.yml`, and a test that pins the names of slice 1 (a rename fails at collection of the tests that use it, and CI runs this job on any change under `analyst-iv/`).
- The guard refuses `connect`, `connect_ex` and `sendto` on any socket, whatever the address, and `getaddrinfo`; it does not refuse `sendmsg` with an address, `gethostbyname`, `getnameinfo` or a call of the C-level socket class. It has met a dummy key and a made-up proxy, not a real key, profile or proxy.
- The scans read import statements, so an `importlib.import_module("referee")` passes them, and the lab's name is searched only in `*.py` files, `pyproject.toml`, `README.md` and `examples/`. The scan for assignments follows a slice 1 module by its name, an alias or a name imported from it, and a dotted string given to a patching call; it does not follow one through another variable (`m = vocab`), through `sys.modules` or `vars()`, or through `patch.dict` or `monkeypatch.setitem`, and does not see an in-place change of a value that slice 1 holds (a list appended to). `mentions` and `imports`, kept from slice 1, were shown to refuse an offending file and were not tried against a broken version of themselves; the scan for assignments, which is new, was. The load test shows that `analyst_iv.proposers` and the package root load without the four packages and the SDK, not that every function of them works without; it does not look at the other modules of slice 1, which this project does not import.
- Not run: the workflow on GitHub's runners, and `uv pip install --system`, the install form CI uses (it would install into the machine's own Python). The patch was applied to a copy of main's file with `git apply` and the result parsed as YAML, and the `changes` step was run against ten simulated events, a push and nine pull requests (a push and a change under `.github/` set every output, a change under `analyst-iv-diagnose/` or under `analyst-iv/` sets this project's output and no other, a change under `referee/`, `analytics-lab/` or `tracewright/` does not set it, a change under `analyst-iv-diagnosex/`, `analyst-ivory/` or to the root `README.md` sets nothing). None of this is part of the replay.
- Versions: the install resolves whatever is current within the ranges of `pyproject.toml`, so no version of a dependency appears in a replayed block.
