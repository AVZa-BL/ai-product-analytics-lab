from p4_dupe import *
ver = [
    ("2026-11-17", "", "release", "platform=iOS", "", "iOS 3.4: new tutorial"),
    ("2026-11-19", "", "release", "platform=iOS", "", "iOS 3.4.1: hotfix"),
]
print("=== versions")
run(ver, "version prefix", ["ev1","ev2"], "platform=iOS", text)
