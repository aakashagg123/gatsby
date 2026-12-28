# Keycloak Authorization Services

*Part of [Access control for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

A customer asks that editors be able to change the handbook, but that only finance editors touch the finance report. You already run Keycloak for login, and someone points out that it can make this decision too. That's true, and whether you want it to depends on how many questions like this you expect and what happens to them when Keycloak is slow.

**Authorization Services** is the part of Keycloak that answers "may this user do this to that?". You describe what's protected, write the conditions, and Keycloak evaluates them. In the language of [lesson 1](./authentication-authorization-and-the-access-control-model.md), it's a decision point inside your identity server.

## Four words to learn

| Term | In the documentation's words | In yours |
| --- | --- | --- |
| **Resource** | "part of the assets of an application and the organization" | The thing protected, such as a report |
| **Scope** | "a bounded extent of access that is possible to perform on a resource" | A verb such as view, edit or delete |
| **Policy** | "defines the conditions that must be satisfied to grant access to an object" | "Is an editor", "is in Finance" |
| **Permission** | It "associates the object being protected with the policies that must be evaluated" | The join between the two |

```mermaid
flowchart LR
  RES["Resources<br/>report, handbook"] --> PERM["Permission<br/>edit-report"]
  SC["Scopes<br/>view, edit, delete"] --> PERM
  POL1["Policy: is-editor<br/>(role)"] --> PERM
  POL2["Policy: in-finance<br/>(group)"] --> PERM
  PERM -->|"decision strategy:<br/>unanimous, affirmative or consensus"| DEC{"Allow or deny"}
```

The application that owns the resources is registered as a confidential client with authorization switched on, and Keycloak calls it the **resource server**.

A fresh 26.8.4 server offered policies based on role, group, user, client, client scope, time, a regular expression (regex) and a combination of other policies. It offered no script policy, and the documentation says that by default JavaScript policies can't be uploaded to the server.

## The two settings that decide who gets in

When a permission has several policies, its **decision strategy** says how to combine them. **Unanimous**, the default, requires all of them to pass, so it works like "and". **Affirmative** needs only one, like "or". **Consensus** counts votes, and a tie is a refusal.

The resource server also has a **policy enforcement mode**. The default is Enforcing, where "requests are denied by default even when there is no policy associated with a given resource." Permissive allows those requests, and Disabled stops evaluating policies and allows everything. Check which one production uses, because a mode changed during debugging is easy to forget.

The server has a decision strategy of its own for combining permissions. It was Unanimous on the test server, and the documentation says that under Unanimous a single refusing permission is enough to refuse. Switching it to Affirmative means any granting permission wins, which can quietly undo a restriction you added on purpose.

## Real decisions from a small setup

The resource server has two resources, `report` and `handbook`, with the scopes `view`, `edit` and `delete`. **Priya** is an editor in the finance group, **Sam** is a viewer, and **Lee** is an editor in no group. The `editor` role includes `viewer`.

| Permission | Covers | Policies, unanimous |
| --- | --- | --- |
| `view-any` | `view` on any resource | is-viewer |
| `edit-handbook` | `edit` on the handbook | is-editor |
| `edit-report` | `edit` on the report | is-editor and in-finance |

The application sends the user's access token to Keycloak's token endpoint, names a permission such as `report#edit`, and asks for a plain decision.

| User | `report#view` | `report#edit` | `handbook#edit` | `report#delete` |
| --- | --- | --- | --- | --- |
| Priya | allow | allow | allow | deny |
| Sam | allow | deny | deny | deny |
| Lee | allow | deny | allow | deny |

Nobody can delete, because no permission covers it and the server is enforcing. Lee may edit the handbook but not the report, since `edit-report` wants both conditions. Recreate that one permission as affirmative and Lee gets in, although he has nothing to do with finance, while Sam is still refused.

Next, add a `delete-report` permission with a regex policy that matches the `department` claim against `^finance$`. Priya's claim says `finance`, so she may now delete. Sam's says `support` and Lee has no such claim, and both are refused. That claim only exists because it was declared and mapped, as [lesson 6](./keycloak-realms-clients-roles-groups-and-tokens.md) describes.

If you ask for a token instead of a yes or no, Keycloak returns a **requesting party token** (RPT) listing what was granted. Priya's request for `report#edit` came back with this, apart from the resource id, which I've replaced.

```json
"authorization": { "permissions": [
  { "scopes": ["edit"], "rsid": "<resource id>", "rsname": "report" }
] }
```

## Which facts does a policy read?

This surprises people. A policy doesn't necessarily look only at the token you send. The 26.8 upgrade notes say a group policy reads the `groups` claim first and, when the claim is missing or empty, falls back to the user's actual group memberships.

The test showed what that means. An agent's client, with no group mapper and full scope switched off, exchanged Priya's token for one with no roles and no groups. Role policies refused her, as you'd hope, yet the affirmative `edit-report` still allowed her because she really is in finance. So a trimmed token doesn't guarantee a trimmed decision. Test each policy type with the tokens your services will actually send.

## Enforcing the answer

Keycloak decides, and your service still has to ask and obey. It can call the token endpoint on each request, or read the permissions in an RPT that the client obtained, after validating that token like any other. Keycloak also provides **policy enforcers** for Java applications and for its JavaScript adapter.

## When I'd use it

This is my judgment and not a Keycloak recommendation. It fits when you already run Keycloak and your rules are about roles, groups, a few claims and the time, over a modest number of resources. I'd look elsewhere when users share individual documents with each other, or when a rule compares the object's attributes with the user's across many departments. [ReBAC and policy engines](./rebac-and-policy-engines.md) covers those cases.

The price of central rules is a new dependency on the path of every protected request. Rules edited in an admin console are also easy to change without review, so export them and treat them like code.

## Worked example: documents with owners

*This example is invented, to show the method.*

| Requirement | How you'd model it | Fit |
| --- | --- | --- |
| Anyone with the base role views the handbook | Permission on `handbook#view` with a role policy | Good |
| Editors edit the handbook | Permission on `handbook#edit` with `is-editor` | Good |
| Only finance editors edit the finance report | `is-editor` and `in-finance`, unanimous | Good |
| Editors edit reports of their own department, across 200 departments | A policy and permission for each department | Poor |

The last row would mean 200 policies to keep in step with the organization chart. One rule comparing two attributes, in code or in a [policy engine](./abac-deciding-with-attributes-and-context.md), says the same thing once.

## Where it goes wrong

- **The strategy is affirmative where it should be unanimous**, and people who meet one condition get in.
- **The enforcement mode is left permissive** or disabled after a debugging session.
- **A claim is missing from the token.** A regex rule then refuses everyone who should pass.
- **The service allows the request when Keycloak doesn't answer.**
- **Rules split between console and code**, and nobody can say which one decided.
- **A resource for every object** grows without limit, so measure it before you design around it.

## Run it yourself

This sketch asks for a decision and refuses on anything but a clear yes. `http` and `KEYCLOAK` are stand-ins, the call isn't production code, and you'd add logging and a sensible timeout.

```python
def keycloak_allows(user_access_token, resource, scope, audience="docs-api"):
    try:
        resp = http.post(f"{KEYCLOAK}/realms/demo/protocol/openid-connect/token",
                         headers={"Authorization": f"Bearer {user_access_token}"},
                         data={"grant_type": "urn:ietf:params:oauth:grant-type:uma-ticket",
                               "audience": audience,
                               "permission": f"{resource}#{scope}",    # e.g. "report#edit"
                               "response_mode": "decision"},
                         timeout=1.0)
        return resp.status_code == 200 and resp.json().get("result") is True
    except Exception:
        return False                                                   # fail closed
```

`access-control/code/keycloak_checks.py` creates this setup on a local 26.8.4 server and asserts the table, the affirmative and regex changes, the RPT contents and the group fallback. Point `KEYCLOAK_URL` and `KEYCLOAK_ADMIN_PASSWORD` at a test server on your machine and run it.

## What to do next

- [ ] Write down which rules live in Keycloak, which in code and which elsewhere.
- [ ] Confirm the enforcement mode and both decision strategies in production.
- [ ] Keep a table of who must be allowed and who refused, and run it on every change.
- [ ] Decide what a service does when Keycloak doesn't answer, and test it.
- [ ] Export the resource server settings into version control.

Then ask your engineering team: if Keycloak stops answering for five minutes, which features refuse, which ones carry on, and did we choose that?

## Related lessons

- [Keycloak: realms, clients, roles, groups and tokens](./keycloak-realms-clients-roles-groups-and-tokens.md): the identity side this builds on.
- [ABAC: deciding with attributes and context](./abac-deciding-with-attributes-and-context.md): rules over facts.
- [ReBAC and policy engines](./rebac-and-policy-engines.md): when to move the decision elsewhere.
- [Access control for AI agents](./access-control-for-ai-agents.md): asking these questions on behalf of an agent.

## Sources

Keycloak documentation is cited from its source at the `26.8.4` tag.

- [*Terminology*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/authorization_services/topics/auth-services-terminology.adoc): the four quoted definitions and the resource server (as of 2026-12-28).
- [*Policy decision strategies*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/authorization_services/topics/permission-decision-strategy.adoc) (as of 2026-12-28).
- [*Enabling authorization services*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/authorization_services/topics/resource-server-enable-authorization.adoc): the enforcement modes, the quoted sentence and the server's decision strategy (as of 2026-12-28).
- [*JavaScript-based policy*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/authorization_services/topics/policy-js-policy.adoc) and [*Policy enforcers*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/authorization_services/topics/enforcer-overview.adoc) (as of 2026-12-28).
- [*Changes in 26.8.0*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/upgrading/topics/changes/changes-26_8_0.adoc), "Group policy matching for bare group names": the claim first, then real memberships (as of 2026-12-28).
- The policy types, default settings, decisions and RPT contents are asserted by `access-control/code/keycloak_checks.py`, run against Keycloak 26.8.4 on 2026-12-28. The users, the document scenario and the code sketch are invented.
