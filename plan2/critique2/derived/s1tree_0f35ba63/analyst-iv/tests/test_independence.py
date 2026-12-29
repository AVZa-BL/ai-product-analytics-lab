"""Does the project keep to its boundaries: no lab, no undeclared package, one door to Referee,
and no real credential or network for a test?

The lab's name is searched for in the code, the tests, the project file, the README and the
examples. `docs/` is left out: the design written there names the lab, as it must to say what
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
README = ROOT / "README.md"
# The briefs, tables and saved answers of the demos.
EXAMPLES = sorted(path for path in (ROOT / "examples").rglob("*") if path.is_file())
# The one module that may import Referee.
BRIDGE = ROOT / "src" / "analyst_iv" / "referee_bridge.py"
# Spelled in two parts so that this file does not match itself (a test's name counts too).
LAB = ("analytics" + "_lab", "analytics" + "-lab")
# Referee installs these three, but this project does not declare them: an import would work by
# accident and break the day Referee stops needing them.
NOT_DECLARED = ("numpy", "scipy", "yaml")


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


@pytest.mark.parametrize(
    ("offends", "names", "files", "allowed"),
    [
        pytest.param(
            mentions, LAB, [*SRC, *TESTS, PYPROJECT, README, *EXAMPLES], [], id="lab-not-named"
        ),
        pytest.param(imports, NOT_DECLARED, SRC, [], id="no-numpy-scipy-yaml"),
        pytest.param(imports, ("referee",), SRC, [BRIDGE], id="referee-only-in-bridge"),
    ],
)
def test_the_project_keeps_inside_its_boundaries(offends, names, files, allowed) -> None:
    assert SRC, "no source files found, so the scan would pass on nothing"
    offenders = [
        str(path.relative_to(ROOT))
        for path in files
        if path not in allowed and offends(path, names)
    ]
    assert offenders == []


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
