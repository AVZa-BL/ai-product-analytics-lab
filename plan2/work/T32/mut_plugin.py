"""Pytest plugin of the mutation runs: the case folder is written once, here, not per process."""
import os
from pathlib import Path


def pytest_configure(config):
    import tests.case_data as case_data

    folder = Path(os.environ["CASE_FOLDER"])
    case_data._written = lambda seed: folder
