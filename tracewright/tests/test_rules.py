import pytest

from tests.rule_helpers import run


def ev(raw, i=0):
    return raw["events"][i]


def add_prop(name):
    return lambda r: ev(r)["properties"].append({"name": name, "type": "string"})


# (rule, edit that makes it fire, expected evidence key)
CASES = [
    ("SCH-003", lambda r: ev(r)["properties"][0].update(required=False), "events"),
    ("DOC-001", lambda r: ev(r).pop("description"), "events"),
]


@pytest.mark.parametrize(("rule_id", "edit", "key"), CASES)
def test_rule_fires(raw_plan, rule_id, edit, key):
    finding = run(rule_id, raw_plan, edit)
    assert finding is not None
    assert key in finding.evidence


@pytest.mark.parametrize(
    "name",
    ["IP", "IPAddress", "phoneNumber", "SSN", "firstName",
     "fullname", "firstname", "DOB", "BirthDate", "birthday", "passportNumber"],
)
def test_gov_001_sees_camel_case_and_joined_spellings(raw_plan, name):
    assert run("GOV-001", raw_plan, add_prop(name)) is not None




# naming: appmetrica keeps the names the app already sends: PascalCase events, free-form properties
@pytest.mark.parametrize(
    ("naming", "event", "prop", "rule_id", "fires"),
    [
        ("snake_case", "PvPShieldStart", "ID локации", "NAM-001", True),
        ("snake_case", "PvPShieldStart", "ID локации", "NAM-002", True),
        ("appmetrica", "PvPShieldStart", "ID локации", "NAM-001", False),
        ("appmetrica", "PvPShieldStart", "ID локации", "NAM-002", False),
        ("appmetrica", "pvp_shield_start", "ID локации", "NAM-001", True),
        ("free", "sor", "ID локации", "NAM-001", False),
        ("free", "sor", "ID локации", "NAM-002", False),
    ],
)
def test_naming_setting(raw_plan, naming, event, prop, rule_id, fires):
    def edit(r):
        r["naming"] = naming
        ev(r)["name"] = event
        add_prop(prop)(r)

    finding = run(rule_id, raw_plan, edit)
    offenders = (finding.evidence.get("events", []) + finding.evidence.get("properties", [])
                 if finding else [])
    assert ((event if rule_id == "NAM-001" else prop) in offenders) is fires
