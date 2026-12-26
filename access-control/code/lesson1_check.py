"""Lesson 1: the missing check. A teaching sketch, not production code.

It has no real login, database or durable audit log.
Run:  python3 access-control/code/lesson1_check.py
"""

INVOICES = {4821: "maya", 4822: "another-customer"}   # invoice id -> owning account
AUDIT = []


class Forbidden(Exception):
    pass


def may(user, action, invoice_id):
    """Deny by default: only an exact match on a known invoice allows a read."""
    owner = INVOICES.get(invoice_id)
    return action == "read" and owner is not None and owner == user


def get_invoice(user, invoice_id):
    """`user` must come from the verified login, never from the request."""
    allowed = may(user, "read", invoice_id)
    AUDIT.append((user, "read", invoice_id, allowed))  # log allows and denials
    if not allowed:
        raise Forbidden()                              # same answer for "not yours" and "not there"
    return {"id": invoice_id, "account": INVOICES[invoice_id]}


def denied(user, invoice_id):
    try:
        get_invoice(user, invoice_id)
    except Forbidden:
        return True
    return False


if __name__ == "__main__":
    assert get_invoice("maya", 4821) == {"id": 4821, "account": "maya"}
    assert denied("maya", 4822)                        # someone else's invoice
    assert denied("maya", 9999)                        # no such invoice
    assert denied(None, 4821)                          # nobody logged in
    assert [entry[3] for entry in AUDIT] == [True, False, False, False]
    print("all checks passed")
