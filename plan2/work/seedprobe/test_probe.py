def test_order():
    found = {k: (("D",), 0) for k in ("verdict", "direction", "share_coincidence", "closed_world", "premise_agreement")}
    assert found == {"verdict": (("D14", "D15"), 42), "direction": (("D6",), 21), "share_coincidence": (("D9", "D13"), 7),
                     "closed_world": (("D12",), 95), "premise_agreement": (("D18",), 10)}
