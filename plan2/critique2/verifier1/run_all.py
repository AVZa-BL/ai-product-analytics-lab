import importlib, sys, io, contextlib, json
mods = ['a8_ids_logged','a1_direction','a2_riseentry','a3_swap','a4_binding','a5_premise','a6_trust','b1_formats','b2_words','b3_struct','a4_retention','a4b_retention','a4c_retention','a4d_retention','a4e_retention','a4f_reversal','a5_hidden','a6_split','a7_cites','a7b_dates','a9_seg','a10_kinds','a11_mut','a12_pp']
import lib
for m in mods:
    n0 = len(lib.LOG)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            importlib.import_module(m)
    except SystemExit:
        pass
    except Exception as e:
        print('ERR', m, type(e).__name__, str(e)[:100])
    print(m, len(lib.LOG)-n0)
print('TOTAL', len(lib.LOG))
json.dump([{k:v for k,v in a.items() if k!='kw'} for a in lib.LOG], open('log_all.json','w'), default=str)
