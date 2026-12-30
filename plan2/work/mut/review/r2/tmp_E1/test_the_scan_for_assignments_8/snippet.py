from analyst_iv_diagnose import header
header.X = 1
setattr(header, 'X', 1)
patch('analyst_iv_diagnose.header.X', 1)