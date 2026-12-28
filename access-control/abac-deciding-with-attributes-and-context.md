# ABAC: deciding with attributes and context

*Part of [Access control for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

A customer's requirements document says that editors may change reports in their own department, and only on a company-managed laptop. Your roles can express "editor". They have no good place for "own department" or "managed laptop", and somebody on the team is about to suggest a role called `editor-finance-managed`.

**Attribute-based access control** (ABAC) answers a request by looking at facts. NIST's definition is that authorization is decided "by evaluating attributes associated with the subject, object, requested operations, and, in some cases, environment conditions against policy, rules, or relationships that describe the allowable operations for a given set of attributes." In plain words, the rule reads facts about who's asking and what they're asking for. It also looks at what they want to do and, at times, the setting, and then it decides.

## What goes into the rule

```mermaid
flowchart LR
  SUB["Subject<br/>department, clearance"] --> POL["Policy:<br/>rules over these facts"]
  OBJ["Resource<br/>department, sensitivity"] --> POL
  ACT["Action<br/>read, edit, export"] --> POL
  ENV["Environment<br/>time, location, device"] --> POL
  POL --> DEC{"Allow or deny"}
```

**Subject** attributes describe the person or program, such as department or clearance. **Resource** attributes describe the thing, such as which department owns a report and how sensitive it is. **Environment conditions** are circumstances that belong to neither one, and NIST's examples include the current time, a user's location and the threat level. A rule can then say "allow edit if the person's department matches the report's department and the report's sensitivity is no higher than the person's clearance". It names no role and no department, so a new department needs new data and no new rule.

## What you trade for that

| Question | Roles | Attributes |
| --- | --- | --- |
| "Only your own department's records" | A role per department | One rule |
| "Only from a managed device" | Nowhere natural to put it | One condition |
| "Who can edit this report?" | List the role holders, if roles are all that decides | Evaluate the rules against every user |
| "Why was I denied?" | Check the role | Check each attribute the rule read |

NIST's RBAC pages put the other side bluntly, calling ABAC a rule-based approach "that can be easy to set up but complex to manage." Writing the first rule is the quick part. Keeping the facts behind it right is a job that never ends, and somebody has to own it. You can also combine the two, with a role for the job and an attribute rule that narrows where the job applies.

## An attribute is a field with an owner

A rule is only as trustworthy as the facts it reads. If people can edit their own `department` on a profile screen, then a rule built on department is a rule they can rewrite. For each attribute, find out who sets it, how quickly a change arrives, and what the rule does when the value is empty.

Keycloak, an open-source identity server, shows why this needs planning. Its 26.8.4 documentation says that by default it "will only recognize the attributes defined in your user profile configuration", and that "the server ignores any other attribute not explicitly defined there." So a `department` value needs to be declared in the user profile before you build a rule on it, and you should decode a real token to confirm the value arrives. Adding an attribute is closer to adding a database column that security depends on than to typing a note on a record.

## Worked example: one requirement, two designs

*This example is invented, to show the method.*

The requirement has four rules:

1. Editors may edit reports only in their own department.
2. An editor may edit a report only if its sensitivity is no higher than their clearance.
3. Of all editors, only those in finance may delete reports, whichever department owns them.
4. Every request must come from a managed device.

There are three departments: finance, support and legal.

With roles alone you'd create `editor-finance`, `editor-support` and `editor-legal`, plus a `report-deleter` that you hand to finance editors. Those cover rules 1 and 3, and the clearance and device rules would need still more roles or code of their own. A fourth department means a fourth role, and a person who moves needs their roles swapped by hand.

With one `editor` role plus attributes, the policy has one check on the device and then two ways to say yes. An editor may edit a report when the report's department equals theirs and their clearance is high enough, and may delete one when their own department is finance. A move now changes one field, as long as that field comes from a source you trust.

| Person | Department, clearance | Action on a support report at sensitivity 2 | Result |
| --- | --- | --- | --- |
| Sam | support, 2 | edit | Allow |
| Priya | finance, 3 | edit | Deny, different department |
| Priya | finance, 3 | delete | Allow, finance editor |
| Sam | support, 2 | delete | Deny, no rule matched |
| New hire | missing, 3 | edit | Deny, no department |

All five assume a managed device. Read the last row twice, because a new hire whose record hasn't synced yet is an ordinary Monday, and the rule has to fail closed for her. She'll file a ticket, which is far better than the alternative. Priya's delete on another department's report is also worth a second look, since the requirement as written permits it and the customer may not have meant that.

## Where it goes wrong

- **The user can set the fact.** Self-service fields and data passed in by a partner are the places to look.
- **A missing value slips through.** Some rule languages treat "no value" in surprising ways, and [lesson 5](./rebac-and-policy-engines.md) shows two that did.
- **Stale facts.** Someone changes teams and keeps the old access until a token or cache expires.
- **Two spellings of one value.** HR sends "Finance", the app stores "finance", and an exact comparison says no.
- **Rules in the wrong order.** In first-match code like the function below, a refusal placed after an allow that has already returned never runs. A device check is easy to lose this way.
- **No reason recorded.** Support can't explain a denial, so someone "fixes" it by widening the rule.

## Run it yourself

`access-control/code/lesson4_abac.py` implements the four rules. It's a sketch, and in real code every attribute must be loaded by the server from a trusted source.

```python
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
```

Look at the first line of the body. It asks for proof that the device is managed, so a request that carries no device signal at all is refused. The file asserts that case, along with every row of the table above. Each answer also comes with a reason, which you can write to the log and show to support.

Keycloak can express a claim rule without custom code. Its 26.8.4 documentation describes a regex-based policy, where you name a target claim and a pattern, such as `department` and `^finance$`. Before you rely on one, test a user who has no such claim and confirm that your release refuses them. [Keycloak Authorization Services](./keycloak-authorization-services.md) covers how policies fit together.

## What to do next

- [ ] For each attribute in a rule, name who sets it and whether the user can change it.
- [ ] Write a test where the attribute is missing, and expect a refusal.
- [ ] Keep attribute values to a controlled list.
- [ ] Return a reason with every decision.
- [ ] Decide how stale a fact may be before it matters.

Then ask your engineering team: which attribute would hurt most if it were wrong, and who would notice?

## Related lessons

- [RBAC: roles, groups and where it breaks](./rbac-roles-groups-and-where-it-breaks.md): the model ABAC extends.
- [ReBAC and policy engines](./rebac-and-policy-engines.md): relationships, and policy kept outside the code.
- [Keycloak Authorization Services](./keycloak-authorization-services.md): policies and permissions on a real server.
- [Memory: session, user & organizational](../memory-and-context/session-user-and-organizational-memory.md): keeping one user's or organization's data out of another's.

## Sources

- NIST, Special Publication 800-162, [*Guide to Attribute Based Access Control (ABAC) Definition and Considerations*](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-162.pdf): the quoted definition (Abstract), and subject, object and environment attributes with the examples of environment conditions (section 2.2) (as of 2026-12-26).
- NIST, [*Role Based Access Control* project page](https://csrc.nist.gov/projects/role-based-access-control), "RBAC vs. ABAC" (marked archived): the quoted remark on managing ABAC (as of 2026-12-26).
- Keycloak 26.8.4 documentation source, [*user-profile.adoc*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/server_admin/topics/users/user-profile.adoc), "Understanding Managed and Unmanaged Attributes": the two quoted sentences (as of 2026-12-26).
- Keycloak 26.8.4 documentation source, [*Regex-Based Policy*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/authorization_services/topics/policy-regex-policy.adoc): the target claim and regex pattern settings (as of 2026-12-28).
- The requirement, people, values and code are invented, and the code's cases are checked in `access-control/code/lesson4_abac.py`.
