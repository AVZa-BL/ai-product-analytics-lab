from pathlib import Path
import ref, ref2, harness
orig = ref.z_for
ref.z_for = lambda level: orig(level) + 1e-9   # a deliberate error of 1e-9 in z
HERE = Path(__file__).parent
h = (HERE / "case44/header.md").read_text()
d, n = harness.compare_all("mutated-z", HERE / "case44/retention6w.csv", h)
print("with a z off by 1e-9:", len(d), "differences of", n, "checks; first:", d[:1])
ref.z_for = orig
orig_r = ref2.installs_onset
ref2.installs_onset = lambda daily, b, c, direction: orig_r(daily, b, c, "rise" if direction=="fall" else "fall")
d, n = harness.compare_all("mutated-onset", HERE / "case44/retention6w.csv", h, directions=("fall",))
print("with the onset direction flipped:", len(d), "differences; first:", d[:1])
