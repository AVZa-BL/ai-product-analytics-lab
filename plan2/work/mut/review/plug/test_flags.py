import dataclasses, datetime as dt, pytest
from analyst_iv_diagnose import periods

D = dt.date(2026, 1, 1)

def test_daterange_frozen():
    r = periods.DateRange(first=D, last=D)
    with pytest.raises(dataclasses.FrozenInstanceError):
        r.first = D

def test_daterange_kw_only():
    with pytest.raises(TypeError):
        periods.DateRange(D, D)

def test_windows_frozen_and_kw_only():
    fields = [f.name for f in dataclasses.fields(periods.Windows)]
    assert periods.Windows.__dataclass_params__.frozen is True
    assert all(f.kw_only for f in dataclasses.fields(periods.Windows))
