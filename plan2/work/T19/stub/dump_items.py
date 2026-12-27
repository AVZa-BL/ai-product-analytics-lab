"""A pytest plugin: write, for every collected item, a key (the node id with the V2 and V6 of the
old rule names read as D2 and D4), the repr of its parameters and the source of its function."""

import inspect
import json
import os
import re


def pytest_collection_modifyitems(session, config, items):
    out = {}
    for item in items:
        name = item.nodeid.split("::", 1)[-1]
        name = name.replace("test_V2_", "test_D2_").replace("test_V6_", "test_D4_")
        params = repr(sorted(item.callspec.params.items())) if hasattr(item, "callspec") else ""
        try:
            source = inspect.getsource(item.function)
        except (OSError, TypeError):
            source = ""
        source = re.sub(r"\bV2\b", "D2", re.sub(r"\bV6\b", "D4", source))
        out[name] = [params, source]
    with open(os.environ["DUMP_ITEMS_TO"], "w") as handle:
        json.dump(out, handle)
