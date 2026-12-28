import re
import p7_action as P
# Same as p7 but the model writes the name as the ledger shows it: line breaks as spaces.
src = open("p7_action.py").read()
src = src.replace("{gate.name}; \"", "{' '.join(gate.name.splitlines())}; \"")
src = src.split("scenario(\"iOS 3.4: new tutorial and SDK update\", \"baseline\")")[0]
exec(compile(src, "p7b", "exec"))
print("=== the model writes the name as the ledger shows it")
scenario("iOS 3.4\n# Heading: new tutorial", "newline in name, model sees a space")
scenario("iOS 3.4 \u2028 ls: new tutorial", "U+2028 in name, model sees a space")
