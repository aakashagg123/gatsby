"""Lesson 4: an attribute rule. A teaching sketch, not production code.

The caller must load every attribute from a trusted source, never from the request body.
Run:  python3 access-control/code/lesson4_abac.py
"""


def decide(subject, action, report, env):
    """Return (allowed, reason). Anything unknown or missing ends in a deny."""
    if env.get("device_compliant") is not True:              # refusals come first
        return False, "device not confirmed as managed"
    if "editor" not in subject.get("roles", ()):
        return False, "not an editor"
    dept = subject.get("department")
    if not dept:
        return False, "subject has no department"
    if action == "edit":
        if dept != report.get("department"):
            return False, "different department"
        level, clearance = report.get("sensitivity"), subject.get("clearance")
        if level is None or clearance is None or level > clearance:
            return False, "clearance too low or unknown"
        return True, "same department and cleared"
    if action == "delete" and dept == "finance":
        return True, "finance editor may delete"
    return False, "no rule matched"


if __name__ == "__main__":
    report = {"department": "support", "sensitivity": 2}
    priya = {"roles": ["editor"], "department": "finance", "clearance": 3}
    sam = {"roles": ["editor"], "department": "support", "clearance": 2}
    new_hire = {"roles": ["editor"], "clearance": 3}
    ok = {"device_compliant": True}

    assert decide(sam, "edit", report, ok) == (True, "same department and cleared")
    assert decide(priya, "edit", report, ok) == (False, "different department")
    assert decide(priya, "delete", report, ok) == (True, "finance editor may delete")
    assert decide(sam, "delete", report, ok) == (False, "no rule matched")
    assert decide(new_hire, "edit", report, ok) == (False, "subject has no department")
    assert decide(sam, "edit", {"department": "support", "sensitivity": 3}, ok)[0] is False
    assert decide(sam, "edit", report, {"device_compliant": False})[0] is False
    assert decide(sam, "edit", report, {})[0] is False        # no device signal
    print("all checks passed")
