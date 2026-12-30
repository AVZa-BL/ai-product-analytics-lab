# Origin: slice 1's tests/test_independence.py as its plan tree wrote it (commit d9a6907; not on
# main): the block `analyst-iv/tests/test_independence.py`, lines 529 to 682 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: `imports` and the guard half, from the comment above REAL_HOME to the end
# of the file.
# Adapted here: `mentions` (any letter case, a space, a hyphen, an underscore or nothing between the
# two words, and a pattern in place of a substring).
"""Does the project keep to its boundaries: no lab, no Referee, nothing undeclared, slice 1 left as
it is, and no real credential or network for a test?

What the scans read: the import statements of the `.py` files of `src` and `tests` (a lazy import
inside a function counts), and text. The lab's name is searched for in the code, in every file under
`tests/` (the data and the replays too), in the project file, the README and the examples. `docs/`
is left out: the documents written there name the lab, as they must to say what this project does
not depend on. What the scans do not see: an import made at run time (`importlib`, `__import__`, a
name put together as a string), and `import anthropic`, which only the load test below checks, and
only for the modules of slice 1.
"""

import ast
import os
import re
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


def files_under(folder: Path) -> list[Path]:
    """Every file under the folder, the data and the replays too, but not the compiled files that
    a run leaves: they are not text, and they hold the path of the checkout, which may name the
    lab."""
    return sorted(
        path for path in folder.rglob("*") if path.is_file() and "__pycache__" not in path.parts
    )


EXAMPLES = files_under(ROOT / "examples")
TEST_FILES = files_under(ROOT / "tests")
LAB_FILES = [*SRC, *TEST_FILES, PYPROJECT, *READMES, *EXAMPLES]
# Spelled in parts so that this file does not match itself (a test's name counts too). A pattern:
# a space, a hyphen, an underscore or nothing between the two words, in any letter case.
LAB = ("analytics" + r"[\s_-]?" + "lab",)
# The nine names that this project imports from slice 1, as `module.name`, and no others.
SLICE_1_NAMES = frozenset(
    {
        "analyst_iv.__version__",
        "analyst_iv.proposers.AnthropicProposer",
        "analyst_iv.proposers.DEFAULT_MODEL",
        "analyst_iv.proposers.Proposer",
        "analyst_iv.proposers.ProposerError",
        "analyst_iv.proposers.ReplayProposer",
        "analyst_iv.proposers.Request",
        "analyst_iv.proposers.Response",
        "analyst_iv.proposers.text_block",
    }
)
# Slice 1 reaches Referee, and Referee brings numpy and scipy; slice 1 itself installs yaml. This
# project imports none of the four, whatever is installed on the machine that runs the tests.
NOT_INSTALLED = ("referee", "numpy", "scipy", "yaml")
# The modules of slice 1 that this project imports, besides the package itself.
IMPORTED = ("proposers",)
# The calls that set or remove an attribute of the object, or of the dotted name, given first: the
# built-ins, pytest's `monkeypatch`, and `patch` and `patch.object` of `unittest.mock`.
PATCHERS = ("setattr", "delattr", "patch", "object")


def mentions(path: Path, patterns: tuple[str, ...]) -> bool:
    """The file holds a match of one of the patterns, in any letter case, in code, a comment or a
    string; a file may be a picture."""
    data = path.read_bytes()
    return any(re.search(pattern.encode(), data, re.IGNORECASE) for pattern in patterns)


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


def slice_1_names(path: Path) -> set[str]:
    """Every name that the file imports from slice 1, at any depth, as `module.name`. A module
    imported whole (`import analyst_iv.x`) is given as the module and a star as `module.*`, so
    neither is one of the nine."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found |= {
                alias.name for alias in node.names if alias.name.split(".")[0] == "analyst_iv"
            }
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            if (node.module or "").split(".")[0] == "analyst_iv":
                found |= {f"{node.module}.{alias.name}" for alias in node.names}
    return found


def imports_beyond(path: Path, allowed: frozenset[str]) -> bool:
    """The file imports a name of slice 1 that is not one of the names allowed."""
    return not slice_1_names(path) <= allowed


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
        pytest.param(mentions, LAB, LAB_FILES, id="lab-not-named"),
        pytest.param(imports, NOT_INSTALLED, [*SRC, *TESTS], id="no-referee-numpy-scipy-yaml"),
        pytest.param(imports_beyond, SLICE_1_NAMES, [*SRC, *TESTS], id="no-tenth-name-of-slice-1"),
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


@pytest.mark.parametrize(
    "source",
    [
        pytest.param("from analyst_iv.ledger import Ledger", id="a-name-of-another-module"),
        pytest.param(
            "from analyst_iv.proposers import Proposer, Tenth", id="another-name-of-proposers"
        ),
        pytest.param("import analyst_iv.ledger", id="a-module-imported-whole"),
        pytest.param("from analyst_iv import proposers", id="a-module-imported-as-a-name"),
        pytest.param("def f():\n    from analyst_iv.ledger import Ledger", id="a-lazy-import"),
    ],
)
def test_the_scan_for_names_of_slice_1_refuses_each_way_to_import_a_tenth(tmp_path, source) -> None:
    # The project imports only the nine, so on the real files alone a scan that stopped seeing one
    # form of import would go on passing.
    snippet = tmp_path / "snippet.py"
    snippet.write_text(source, encoding="utf-8")

    assert imports_beyond(snippet, SLICE_1_NAMES) is True


@pytest.mark.parametrize(
    "spelling",
    [
        pytest.param("Analytics" + " Lab", id="capitals-and-a-space"),
        pytest.param("analytics" + "_lab", id="an-underscore"),
        pytest.param("analytics" + "-lab", id="a-hyphen"),
        pytest.param("Analytics" + "Lab", id="no-separator"),
    ],
)
def test_the_scan_for_the_labs_name_sees_each_spelling(tmp_path, spelling) -> None:
    # The project names the lab nowhere, so on the real files alone a needle that had narrowed
    # would go on passing.
    note = tmp_path / "note.json"
    note.write_text(f'{{"brief": "built beside the {spelling} projects"}}', encoding="utf-8")

    assert mentions(note, LAB)


def test_the_files_scanned_for_the_labs_name_are_all_but_the_compiled_ones(tmp_path) -> None:
    for name in ("test_a.py", "data/rows.json", "replays/deep/answer.txt", "__pycache__/a.pyc"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_bytes(b"x")

    found = [str(path.relative_to(tmp_path)) for path in files_under(tmp_path)]

    assert found == ["data/rows.json", "replays/deep/answer.txt", "test_a.py"]
    # and the scan of the project is given every one of them under tests/, not only the code
    assert set(files_under(ROOT / "tests")) <= set(LAB_FILES)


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
