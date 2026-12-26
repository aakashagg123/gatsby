"""Lesson 3: roles, inheritance, separation of duty. A teaching sketch, not production code.

Run:  python3 access-control/code/lesson3_roles.py
"""

ROLE_PERMISSIONS = {
    "viewer": {"report:view"},
    "editor": {"report:edit"},
    "admin": {"report:delete", "user:manage"},
    "payment-requester": {"payment:request"},
    "payment-approver": {"payment:approve"},
    "finance-lead": set(),
}
INHERITS = {"editor": ["viewer"], "admin": ["editor"], "finance-lead": ["payment-approver"]}
CONFLICTS = [{"payment-requester", "payment-approver"}]   # static separation of duty


def expand(roles):
    """The roles held, plus every role they inherit."""
    seen, stack = set(), list(roles)
    while stack:
        role = stack.pop()
        if role not in seen:
            seen.add(role)
            stack.extend(INHERITS.get(role, []))
    return seen


def allowed(roles, permission):
    return any(permission in ROLE_PERMISSIONS.get(r, set()) for r in expand(roles))


def assign(held, new_role):
    """Block a conflicting pair, including one that arrives through inheritance."""
    result = set(held) | {new_role}
    if any(pair <= expand(result) for pair in CONFLICTS):
        raise ValueError("separation of duty violated")
    return result


def blocked(held, new_role):
    try:
        assign(held, new_role)
    except ValueError:
        return True
    return False


def role_count(job_roles, departments, regions, other_roles):
    """One role for every job, department and region, plus the roles left unsplit."""
    return job_roles * departments * regions + other_roles


if __name__ == "__main__":
    assert allowed({"editor"}, "report:view")
    assert not allowed({"viewer"}, "report:edit")
    assert not allowed(set(), "report:view")
    assert blocked({"payment-requester"}, "payment-approver")
    assert blocked({"payment-requester"}, "finance-lead")   # inherited conflict
    assert not blocked({"viewer"}, "payment-approver")
    assert role_count(2, 5, 3, 2) == 32
    assert role_count(2, 6, 3, 2) == 38
    assert role_count(2, 5, 4, 2) == 42
    print("all checks passed")
