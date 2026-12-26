"""Lesson 5: access as a path through stored relationships. A teaching sketch, not production code.

It has no caching, consistency tokens, depth limit or storage.
The rules are written into `has()`; a real system reads them from a model.
Run:  python3 access-control/code/lesson5_relationships.py
"""

TUPLES = [                                   # (object, relation, subject)
    ("group:finance", "member", "user:priya"),
    ("folder:q3", "viewer", "group:finance#member"),
    ("folder:q3", "editor", "user:lee"),
    ("doc:plan", "parent", "folder:q3"),
]


def has(tuples, obj, relation, user, seen=frozenset()):
    """Is there a path that gives `user` this relation on `obj`? No path means no."""
    if (obj, relation) in seen:                              # stop loops
        return False
    seen = seen | {(obj, relation)}
    for o, r, subject in tuples:
        if (o, r) == (obj, relation):
            if subject == user:
                return True
            if "#" in subject:                               # e.g. group:finance#member
                other, other_relation = subject.split("#")
                if has(tuples, other, other_relation, user, seen):
                    return True
    if relation == "viewer":
        if has(tuples, obj, "editor", user, seen):           # editors can also view
            return True
        for o, r, parent in tuples:                          # inherit from the folder
            if (o, r) == (obj, "parent") and has(tuples, parent, "viewer", user, seen):
                return True
    return False


if __name__ == "__main__":
    assert has(TUPLES, "doc:plan", "viewer", "user:priya")
    assert has(TUPLES, "doc:plan", "viewer", "user:lee")
    assert not has(TUPLES, "doc:plan", "viewer", "user:sam")
    assert not has(TUPLES, "doc:plan", "editor", "user:priya")
    removed = [t for t in TUPLES if t != ("group:finance", "member", "user:priya")]
    assert not has(removed, "doc:plan", "viewer", "user:priya")
    assert not has(removed, "folder:q3", "viewer", "user:priya")
    print("all checks passed")
