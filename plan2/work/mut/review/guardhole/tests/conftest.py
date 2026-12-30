# Origin: slice 1's tests/conftest.py as its plan tree wrote it (commit d9a6907; not on main): the
# block `analyst-iv/tests/conftest.py`, lines 487 to 524 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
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
