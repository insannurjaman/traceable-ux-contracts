"""Deterministic evaluator of explicitly declared synthetic interaction contracts."""
import json
from pathlib import Path

TOPIC = {"dialog":"dialog-focus", "form":"field-errors", "retry":"submit-retry"}
QUERIES = {"dialog-focus":"modal keyboard focus restoration after dismiss", "field-errors":"failed form submission error association preserved input", "submit-retry":"pending submission duplicate activation retry after failure"}

def evaluate(f):
    kind = f["kind"]
    issues = []
    def check(ok, code):
        if not ok:
            issues.append(code)
    if kind == "dialog":
        check(f["first"] in f["inside"], "FOCUS_ENTRY")
        check(all(x in f["inside"] for x in f["tabs"] + f["reverse"]), "FOCUS_ESCAPE")
        check(f["tabs"] == f["expected"] and f["reverse"] == f["expected_reverse"], "TAB_SEQUENCE")
        check(f["restored"] == f["expected_restore"], "FOCUS_RESTORE")
    elif kind == "form":
        check(set(f["invalid"]) <= set(f["visible"]), "ERROR_VISIBILITY")
        check(set(f["invalid"]) <= set(f["associated"]), "ERROR_ASSOCIATION")
        check(f["focus"] == f["expected_focus"], "ERROR_FOCUS")
        check(f["preserved"] is True, "INPUT_LOSS")
        check(f["cleared"] is True, "STALE_ERROR")
    elif kind == "retry":
        check(f["initial_dispatches"] == 1, "INITIAL_DISPATCH")
        check(f["duplicate_dispatches"] == f["initial_dispatches"], "DUPLICATE_DISPATCH")
        check(f["failed_feedback"] is True, "FAILURE_FEEDBACK")
        check(f["retry_enabled"] is True, "RETRY_UNAVAILABLE")
        check(f["preserved"] is True, "INPUT_LOSS")
        check(f["after_retry_dispatches"] == f["duplicate_dispatches"] + 1, "RETRY_DISPATCH")
        check(f["resolved"] is True, "UNRESOLVED_PENDING")
    else:
        raise ValueError("Unknown contract")
    return {"fixture":f["id"],"topic":TOPIC[kind],"findings":issues,"status":"pass" if not issues else "fail"}

if __name__ == "__main__":
    print(json.dumps([evaluate(f) for f in json.loads(Path(__file__).with_name("fixtures.json").read_text())], indent=2))
