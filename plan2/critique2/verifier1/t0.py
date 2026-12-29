from lib import *
# sanity: the contract's passing sentence and a failing one
print(attempt('sanity','pass','Daily active players fell 7.99% from 5,688.7 to 5,234.4.',
   [mov('change_pct'),mov('base'),mov('current')],section='what_moved',metric=DAU,segment='all'))
print(attempt('sanity','rose','Daily active players rose 7.99% from 5,688.7 to 5,234.4.',
   [mov('change_pct'),mov('base'),mov('current')],section='what_moved',metric=DAU,segment='all'))
