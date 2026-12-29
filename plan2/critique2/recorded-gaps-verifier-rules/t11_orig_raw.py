import sys; sys.path.insert(0,'.')
exec(open('t11_range.py').read().split('R = [')[0])
R = ["range.current","range.n","range.median","range.p_min","looks.m","retention.definition"]
go("ORIGINAL, raw median 0.004727", "The change of -2.08 pp in D1 retention of installs is larger than all 4 earlier changes, measured from the median of the 4 and this change, 0.004727; the smallest p this check can give with 4 earlier changes is 0.2000.", R)
go("ORIGINAL, no median clause, within-shaped", "The change of -2.08 pp in D1 retention of installs is within the range of the 4 earlier changes; the smallest p this check can give with 4 earlier changes is 0.2000.", ["range.current","range.n","range.p_min","looks.m","retention.definition"])
go("ORIGINAL, short phrase", "The change of -2.08 pp in D1 retention of installs cannot be judged: history too short.", ["range.current","range.n","looks.m","retention.definition"])
