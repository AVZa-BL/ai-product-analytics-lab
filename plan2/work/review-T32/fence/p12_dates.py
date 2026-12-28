from analyst_iv_diagnose.periods import parse_day, PeriodError
for t in ["20261123", "2026-W48-1", "2026W481", "２０２６-１１-２３", "2026-11-23 ", "0000-01-01", "2026-1-3", "٢٠٢٦-١١-٢٣", "2026-11-23\n", "+2026-11-23", "9999-12-31", "0001-01-01"]:
    try:
        print(repr(t), "->", parse_day(t))
    except PeriodError as e:
        print(repr(t), "-> PeriodError")
    except Exception as e:
        print(repr(t), "-> OTHER", type(e).__name__, e)
