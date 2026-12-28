# mutation c: a kept set is only dropped from once (a single pass, no loop) AND conditions not read -> the old behaviour of drop_failed once
import analyst_iv_diagnose.verify as v
real = v.run_draft
