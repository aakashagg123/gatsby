"""Run every check behind the access-control lessons. Teaching code, not production code.

The Python examples need only the standard library. The policy tables in lesson 5 also need:
  * cedarpy 4.12.3           pip install cedarpy==4.12.3
  * an OPA 1.23.3 binary     on PATH as `opa`, or named in the OPA_BIN variable
The Keycloak checks behind lessons 2, 6, 7 and 8 are in keycloak_checks.py and need a local Keycloak 26.8.4.
An engine or server that is missing, or a different version, is reported as SKIP and nothing is claimed for it.

Run:  OPA_BIN=/path/to/opa python3 access-control/code/test_examples.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from importlib import metadata
from pathlib import Path

HERE = Path(__file__).resolve().parent
CEDARPY_VERSION = "4.12.3"
OPA_VERSION = "1.23.3"

# Lesson 5 table: (request, roles, department, suspended, action, first draft allows, safe allows).
# Every request is against a finance report. suspended=None means the field is missing.
ROWS = [
    ("Priya edit", ["editor"], "finance", False, "edit", True, True),
    ("Sam edit", ["viewer"], "support", False, "edit", False, False),
    ("Dana edit, suspended", ["editor"], "finance", True, "edit", False, False),
    ("Lee edit", ["editor"], "support", False, "edit", False, False),
    ("Priya delete", ["editor"], "finance", False, "delete", False, False),
    ("no suspended field, edit", ["editor"], "finance", None, "edit", True, False),
]


def user(roles, department, suspended):
    record = {"roles": roles, "department": department}
    if suspended is not None:
        record["suspended"] = suspended
    return record


def run_python_examples():
    scripts = sorted(HERE.glob("lesson*.py"))
    assert len(scripts) == 4, scripts
    for script in scripts:
        subprocess.run([sys.executable, str(script)], check=True, capture_output=True)
        print(f"PASS  {script.name}")


def run_cedar():
    try:
        import cedarpy
        version = metadata.version("cedarpy")
    except ImportError:
        return print(f"SKIP  Cedar: cedarpy {CEDARPY_VERSION} is not installed")
    if version != CEDARPY_VERSION:
        return print(f"SKIP  Cedar: found cedarpy {version}, need {CEDARPY_VERSION}")
    drafts = {"first": "lesson5_report_UNSAFE_first_draft.cedar", "safe": "lesson5_report.cedar"}
    for label, name in drafts.items():
        policy = (HERE / name).read_text()
        for request, roles, dept, suspended, action, first, safe in ROWS:
            entities = [
                {"uid": {"type": "User", "id": "u"}, "attrs": user(roles, dept, suspended), "parents": []},
                {"uid": {"type": "Report", "id": "r"}, "attrs": {"department": "finance"}, "parents": []},
            ]
            query = {"principal": 'User::"u"', "action": f'Action::"{action}"',
                     "resource": 'Report::"r"', "context": {}}
            result = cedarpy.is_authorized(query, policy, entities)
            want = first if label == "first" else safe
            assert (result.decision.value == "Allow") is want, (name, request, result.decision.value)
            if label == "first" and suspended is None:    # the forbid errored and was skipped
                assert any("suspended" in str(e) for e in result.diagnostics.errors)
        print(f"PASS  {name}: {len(ROWS)} rows")


def opa_eval(opa, policy_path, request):
    """Return the value of data.app.authz.allow, or None when it is undefined."""
    done = subprocess.run(
        [opa, "eval", "--stdin-input", "--data", str(policy_path), "--format", "json", "data.app.authz.allow"],
        input=json.dumps(request), capture_output=True, text=True, check=True)
    out = json.loads(done.stdout)
    return out["result"][0]["expressions"][0]["value"] if "result" in out else None


def run_opa():
    opa = os.environ.get("OPA_BIN") or shutil.which("opa")
    if not opa or not shutil.which(opa):
        return print(f"SKIP  OPA: no opa binary (set OPA_BIN to an OPA {OPA_VERSION} binary)")
    banner = subprocess.run([opa, "version"], capture_output=True, text=True, check=True).stdout
    found = banner.splitlines()[0].split(":", 1)[1].strip()
    if found != OPA_VERSION:
        return print(f"SKIP  OPA: found {found}, need {OPA_VERSION}")
    drafts = {"first": "lesson5_report_UNSAFE_first_draft.rego", "safe": "lesson5_report.rego"}
    for label, name in drafts.items():
        for request, roles, dept, suspended, action, first, safe in ROWS:
            value = opa_eval(opa, HERE / name, {"action": action, "user": user(roles, dept, suspended),
                                                "resource": {"department": "finance"}})
            assert value is (first if label == "first" else safe), (name, request, value)
        print(f"PASS  {name}: {len(ROWS)} rows")
    # Without the `default` line, a request that does not match has no answer at all.
    with tempfile.TemporaryDirectory() as tmp:
        no_default = Path(tmp) / "no_default.rego"
        text = (HERE / "lesson5_report.rego").read_text()
        assert "default allow := false\n" in text
        no_default.write_text(text.replace("default allow := false\n", ""))
        assert opa_eval(opa, no_default, {}) is None
    print("PASS  Rego without `default` gives an undefined result")


if __name__ == "__main__":
    run_python_examples()
    run_cedar()
    run_opa()
    subprocess.run([sys.executable, str(HERE / "keycloak_checks.py")], check=True)
