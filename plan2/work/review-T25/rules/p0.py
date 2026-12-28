from lib import *
probe("base-pass", "ok", "Daily active players changed by -7.99% week over week.", [mv("change_pct")])
probe("base-pass2", "ok", "Daily active players fell 7.99% from 5,688.7 to 5,234.4.", [mv("change_pct"), mv("base"), mv("current")])
