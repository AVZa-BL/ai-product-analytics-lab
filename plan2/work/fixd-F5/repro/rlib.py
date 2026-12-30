import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))   # verifier1/ holds lib.py and the attack modules
from lib import *   # noqa
def show(label, accepted, detail=''):
    print(('ACCEPTED  ' if accepted else 'refused   ') + label + ('' if accepted else '   <- ' + detail[:110]))
def go(label, text, cites, **kw):
    acc, det = attempt('repro', label, text, cites, **kw)
    show(label + ' :: ' + text[:130], acc, det)
    return acc
