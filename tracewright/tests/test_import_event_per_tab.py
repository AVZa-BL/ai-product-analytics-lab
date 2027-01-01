"""`import-plan --event-per-tab`: a workbook with one tab per event and no event column."""

import pytest

from tests.sheet_helpers import KW, table
from tracewright.importer import import_plan_tables
from tracewright.sheets.table import TableError

HEADER = "Parameter,Description,Datatypes,Status\n"
LEVEL = (
    "lvl - level_started,,,\n"  # no status on the banner: the event is active, the default
    "Fires,,Sent when a level\u00a0starts.,\n"  # a no-break space is made an ordinary one
    + HEADER
    + ",,,\n"  # a blank row before the first parameter is skipped
    "level_id,Which level,integer,Done\n"
    "mode,Game mode,text,TBD\n"
    "region,Server region,text,Whatever\n"
    ",,,\n"  # the blank row that ends the list
    "Examples,,,\n"
    "More text,,,\n"
)
# A banner and no parameters: the event is kept. A note right of the table (wider than the
# header: the Sheets API leaves out trailing empty cells) is no reason to refuse the tab.
SHOP = "shop - shop_opened,,,,a note\n,,,\n" + HEADER
PLAIN = "plain,,,\n,,,\n" + HEADER  # no hyphen and no title: the whole text is the name
SAME = "same - same,,,\n,,,\n" + HEADER  # a title that repeats the name adds nothing
TITLE = "Item-added" + "." * 150  # a hyphen in the title; long, to be cut in the dry run
# No spaces round the hyphen; a blank row before the text row, which is wider than the header.
CART = f"cart.item_added-{TITLE},,,TBD\n,,,\nNotes,,,,wide\n" + HEADER + "sku,Item code,text,Done\n"


def tabs(*texts, **options):
    tables = [table(text, header_row=3, label=f"t{i}.csv") for i, text in enumerate(texts)]
    return import_plan_tables(tables, **KW, event_per_tab=True, **options)


def test_each_tab_is_one_event_read_from_its_banner():
    result = import_plan_tables(
        [
            table(LEVEL, header_row=3, label="level's.csv"),  # repr shows the quote
            table(SHOP, header_row=3, label="shop.csv"),
            table(PLAIN, header_row=3, label="plain.csv"),
            table(SAME, header_row=3, label="same.csv"),
            table(CART, header_row=4, label="cart.csv"),
        ],
        **KW,
        event_per_tab=True,
        status_map={"TBD": "planned"},
    )
    level, shop, plain, same, cart = result.plan.events
    assert [e.name for e in result.plan.events] == [
        "lvl", "shop", "plain", "same", "cart.item_added"]
    assert level.description == "level_started: Fires: Sent when a level starts."
    assert level.status == "active" and cart.status == "planned"  # the default; TBD, mapped
    assert [(p.name, p.type) for p in level.properties] == [
        ("level_id", "integer"), ("mode", "string"), ("region", "string")]
    assert level.properties[0].description == "Which level"
    assert shop.properties == () and shop.description == "shop_opened:" and shop.status == "active"
    assert plain.description is None and same.description is None
    assert cart.description == f"{TITLE}: Notes: wide"
    assert result.notes == (
        "3 parameter row(s) in 2 tab(s) carry a status other than the event's (an unrecognised "
        "word counts); the plan keeps one status per event, so they were imported as plain "
        "properties: \"level's.csv\" (2), 'cart.csv' (1)",
        "1 tab(s) have text below the blank row that ends the parameter list; it was not read: "
        "\"level's.csv\" (row 9)",
        "status: no status cell for 4 event(s): 'lvl', 'shop', 'plain', 'same'. They are read as "
        "active, the plan default.",
        "2 event(s) have no properties and nothing else: 'plain', 'same'. If one is a section "
        "title, a legend or a note rather than an event, remove its row",
    )
    assert result.mapping[:7] == (
        "level's.csv (header on row 3):",
        "  event <- first text above the header (row 1, column A): 'lvl' from "
        "'lvl - level_started'",
        "  description <- the title and the text rows between the banner and the header "
        "(47 chars): 'level_started: Fires: Sent when a level starts.'",
        "  property <- column A 'Parameter'",
        "  description <- column B 'Description' (a property's description)",
        "  type <- column C 'Datatypes'",
        "  status <- banner row, column D 'Status': parameter rows' status cells are not read",
    )
    assert max(map(len, result.mapping)) < 200  # the long banner and description are cut at 80


ABOVE = ",,\n,,\n"
COLUMNS = "Parameter,Description,Status\n"
SHIFTED = ",Parameter,Status\n"  # the property column is B: the banner is read there


@pytest.mark.parametrize(
    ("texts", "options", "message"),
    [
        pytest.param([ABOVE + "Event,Parameter\n"], {},
                     r"t0.csv: column A 'Event' is read as the event name.*#gid",
                     id="event column"),
        pytest.param(["Overview - x,\n,\nOverview,Status\n"], {},  # before the leftover refusal
                     r"t0.csv: no column looks like the property name.*A 'Overview', B 'Status'"
                     r".*left out of the run", id="no property column"),
        pytest.param([ABOVE + COLUMNS], {},
                     r"t0.csv: there is no text above the header \(row 3\).*--header-row N",
                     id="nothing above the header"),
        pytest.param([",,Done\n,,\n" + COLUMNS], {},  # the status word is not an event name
                     r"t0.csv: cell A1 is ''.*'code - title'", id="empty banner cell"),
        pytest.param([",lvl\u200b - x,\n,,\n" + SHIFTED], {},
                     r"cell B1 is 'lvl\\u200b - x'", id="invisible character"),
        pytest.param(["caf\u00e9 - x,,\n,,\n" + COLUMNS], {},
                     "cell A1 is 'caf\u00e9 - x'", id="non-ASCII letter"),
        pytest.param(["two words - x,,\n,,\n" + COLUMNS], {},
                     "cell A1 is 'two words - x'", id="space in the name"),
        pytest.param([",,\nlvl - x,,Blocked\n" + COLUMNS], {},
                     r"t0.csv, row 2: unknown status 'Blocked'.*--status-map", id="bad status"),
        pytest.param(["lvl - a,,\n,,\n" + COLUMNS + "p,,\np,,\n", "lvl - b,,\n,,\n" + COLUMNS], {},
                     r"'t0.csv' and 't1.csv' are both the event 'lvl'.*#gid", id="duplicate event"),
        pytest.param(["lvl - x,,\n,,\n" + COLUMNS], {"fill_down": True},
                     r"--fill-down fills the event column", id="fill-down"),
        pytest.param(["lvl - x,,\n,,\n" + COLUMNS + "p,d,\n,orphan,\n"], {},
                     r"t0.csv, row 5: the property cell is empty but other cells are filled in",
                     id="row without a property"),
        pytest.param(["lvl - x,,\n,,\n" + COLUMNS + "p,d,,extra\n"], {},
                     r"t0.csv, row 4: has 4 cells but the header has 3", id="wide parameter row"),
        pytest.param(["lvl - x,,\nNotes,\x07" + "x" * 100 + ",\n" + COLUMNS], {},
                     r"t0.csv, row 2, column B: holds a control.*: '\\x07" + "x" * 79 + "'$",
                     id="control character in text"),
        pytest.param([",lvl - x\x07,\n,,\n" + SHIFTED], {},
                     r"t0.csv, row 1, column B: holds a control", id="control character in banner"),
        pytest.param(["a" * 65 + " - " + "t" * 100 + ",,\n,,\n" + COLUMNS], {},
                     "cell A1 is '" + "a" * 65 + " - " + "t" * 12 + "'",
                     id="name over 64 characters, shown cut at 80"),
    ],
)
def test_what_cannot_be_read_as_a_tab_is_refused_with_its_place(texts, options, message):
    with pytest.raises(TableError, match=message):
        tabs(*texts, **options)
