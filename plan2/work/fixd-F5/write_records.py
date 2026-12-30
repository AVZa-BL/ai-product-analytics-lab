import json

P = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/"
new = json.load(open(P + "work/fixd-F5/new_records.json"))


def dump(path, data):
    """Each file keeps its own layout: indent 1, and a final newline except in T30.result.json."""
    end = "" if path.endswith("T30.result.json") else "\n"
    open(path, "w").write(json.dumps(data, indent=1, ensure_ascii=False) + end)


def load(path):
    return json.load(open(path))


for task in ("T19", "T30"):
    work = P + f"work/{task}/mutations.json"
    old_text = open(work).read()
    records = load(work)
    # keep the file's own layout: find how it was written
    result_path = P + f"status/{task}.result.json"
    result = load(result_path)
    assert result["mutations"] == records, task
    assert not any(m["change"] == new[task][0]["change"] for m in records), "already added"
    records = records + new[task]
    result["mutations"] = records
    if task == "T19":
        result["collected_tests"] = 674
        result["cuts"].append(
            "figures.json, test_verify_figures.py (review of the figure scan): the row of the rules for 01.01.2025, "
            "two sentences with other words in front of `down` (`came out`, a colon) and a footnote marker `[1]` "
            "named as one were not added or were taken out again. Evidence: each runs a pattern that a row which "
            "stays runs, and each of the 25 changes to the dotted dates, to the words read after a figure and to "
            "the advice for a sign (11 in figures.py, 14 in verify_figures.py) is refused by a row that stays; "
            "four changes to the branch that named a footnote marker survived, so the branch was cut."
        )
        result["deviations_from_task"].append(
            "verify_figures.py as quoted by this task carries the change of the review of the figure scan (the "
            "words read after a figure, the advice for a sign) although T30 quotes the file last: the rows that "
            "guard it are in this task's files, which run against this task's text of the file."
        )
        result["notes_for_later_tasks"].append(
            "verify_claims.py is unchanged by the figure-scan fix: it defers each word of verify_figures._DIRECTION "
            "that stands beside an unsigned figure to D2, and D2 now reads `up` and `down` on both sides of the "
            "figure, so the deferral holds in both places and a word is told once."
        )
        before = result["unverified"][2]
        assert "below 5%" in before, before
        result["unverified"][2] = before.rstrip() + (
            " `up` and `down` after a figure are read the same way: `5.1% down from 7.0%` with no comma is a "
            "fall of 5.1."
        )
    dump(result_path, result)
    # the work file: same list
    dump(work, records)
    print(task, len(records))
