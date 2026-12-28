# Authentication, authorization and the access-control model

*Part of [Access control for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

A customer writes to support and says she can see another company's invoice. Your logs show that she signed in properly, with her own password and her own second factor, so the security review that praised your login wasn't wrong. She changed one number in the address bar, and the server handed over whatever that number pointed to.

Two different questions were in play, and only one got asked. **Authentication** asks who you are. **Authorization** asks what you may do here. You can get the first one right and still leak data through the second. The product owner is the person who has to say what that second answer should be.

## One question, asked all day

Authorization comes down to one decision. May this **subject** perform this **action** on this **resource**, in this **context**? The subject is whoever is asking, the resource is the thing they're asking for, and the context covers facts such as the time or the device.

```mermaid
flowchart LR
  S["Subject<br/>who is asking"] --> D{"Decision:<br/>allow or deny?"}
  A["Action<br/>read, edit, delete"] --> D
  R["Resource<br/>which object"] --> D
  C["Context<br/>time, device,<br/>risk, relationship"] --> D
  D -->|"allow"| OK["Do it, and log it"]
  D -->|"deny"| NO["Refuse, and log it"]
```

A spec that answers this for every sensitive object is worth more than a page about "role support". Try writing one sentence for your most sensitive record: who may read it, who may change it, and under which conditions. If your team can't agree on the sentence, the code can't be enforcing it consistently.

This module covers three families of answers, and they differ mainly in what they feed into the decision.

| Model | The decision uses | Covered in |
| --- | --- | --- |
| Role-based (RBAC) | The subject's roles | [Lesson 3](./rbac-roles-groups-and-where-it-breaks.md) |
| Attribute-based (ABAC) | Attributes of the subject and the resource, the action, and conditions | [Lesson 4](./abac-deciding-with-attributes-and-context.md) |
| Relationship-based (ReBAC) | The chain of relationships between subject and resource | [Lesson 5](./rebac-and-policy-engines.md) |

## The login is the easy half to see

A password, a passkey or a company sign-on all end in the same place, which is a verified identity such as a user id. That happens at sign-in, and a session or a token carries the result forward. The authorization question has to be asked again on each request, because the answer depends on which object the request names. A valid session settles only the first question.

The two also fail differently. A weak login lets a stranger in as somebody else. A missing authorization check lets a perfectly genuine user reach things that were never hers, and nothing about her session looks odd. The OWASP Top 10, a list of web application security risks, ranks Broken Access Control first in both its 2021 and 2025 editions. Among the weaknesses the 2025 entry describes is viewing or editing someone else's account by supplying its identifier.

## Four parts you can point to

The US National Institute of Standards and Technology (NIST) describes four working parts in its guide to attribute-based access control (SP 800-162). The names are handy even when your system isn't attribute-based.

```mermaid
flowchart LR
  PEP["Enforcement point (PEP)<br/>sits in the app or gateway,<br/>asks, then enforces"] -->|"may Priya edit report 7?"| PDP["Decision point (PDP)<br/>evaluates the policy"]
  PDP -->|"allow / deny"| PEP
  PIP["Information point (PIP)<br/>supplies attributes<br/>and relationships"] --> PDP
  PAP["Administration point (PAP)<br/>where policy is written<br/>and changed"] --> PDP
```

The **enforcement point** (PEP) is the code that stops or allows the request. The **decision point** (PDP) works out whether the answer is allow or deny, and it might be a function in your app or a separate service. The **information point** (PIP) is where the decision gets its facts, such as a user's department. The **administration point** (PAP) is where people create, test and manage the rules.

Each one can go wrong on its own, which is why it helps to have a name next to each. An enforcement point can be missing from one endpoint out of forty. A decision service can be unreachable. The facts can be a week old, and somebody can edit a rule without anyone reviewing it.

## Four habits for any model

OWASP's advice for the 2025 entry starts from the point that access control only works when it sits in trusted server-side code, where an attacker can't change the check. Hiding a button in the interface is a courtesy to the user and protects nothing. The same advice says to **deny by default** (except for public resources), so that a new endpoint stays locked until a rule opens it.

The third habit is **least privilege**, which means each person or program gets only the access its job needs. Jobs change, so somebody has to take access away as well as hand it out. The fourth is logging. OWASP asks you to log access control failures and to alert when it's appropriate. I'd record the allows on sensitive objects too, because after an incident you'll want to know what did get through.

## Worked example: the missing check

*This example is invented, to show the method.*

A team builds a billing portal. Sign-in works, and each invoice has an address like `/invoices/4821`.

| Step | What happens | What got checked |
| --- | --- | --- |
| 1 | Maya signs in | Her identity |
| 2 | Maya opens `/invoices/4821`, which is hers | Her identity, and that the invoice belongs to her account |
| 3 | Maya edits the address to `/invoices/4822` | Her identity only, so the server returns another customer's invoice |

The team had written the ownership check on the list page, which only ever showed Maya her own invoices, and had assumed the detail page was covered. The fix is one rule at the enforcement point: a user may read an invoice only if the invoice belongs to the user's account. They also add a test that performs step 3 and expects a refusal. OWASP asks developers and QA staff to include access control in unit and integration tests. A test like this one helps stop the gap from coming back.

## Choices that cost something

A single decision service gives you one place to change and audit rules, and in exchange every protected request now depends on a network call to it. Checks written inside each application are quick and independent, though they tend to drift apart. Fine-grained rules match what customers ask for and take longer to explain, test and support. Tight access protects data and also generates tickets from people who can't do their jobs. There's no setting that wins on all of these, so decide which pain you'd rather have for your most sensitive objects and which for everything else.

## Where it goes wrong

- **"They're signed in" is treated as "they may".** The portal above is this mistake.
- **The check lives in the browser.** The button is hidden while the API behind it answers anyone who calls it.
- **Nine endpoints have the rule and the tenth doesn't.** Exports, bulk actions and older API versions deserve a second look.
- **A new feature ships open.** Nobody wrote a rule, and the framework's default was to allow.
- **Old access piles up.** People change teams and keep what they had.
- **Nobody can reconstruct what happened.** Without a record, you can't tell the customer what was seen.

## Run it yourself

`access-control/code/lesson1_check.py` is the portal in miniature. It leaves out real login, a database and a durable log, so treat it as a picture of the shape and not as something to deploy.

```python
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
```

The file's assertions try the wrong owner, an invoice that doesn't exist and a request with nobody signed in. All three are refused and logged.

## What to do next

- [ ] Write one sentence per sensitive object: who may read, change and delete it.
- [ ] Ask where each of those rules is enforced, and on which endpoints.
- [ ] Confirm that a new endpoint starts locked.
- [ ] Add a wrong-user test for each sensitive endpoint.
- [ ] Put a date on the next review of who holds what.

Then ask your engineering team: for our most sensitive object, can you show me the line that refuses the wrong user, and the test that proves it does?

## Related lessons

- [OAuth 2.0, OpenID Connect and tokens](./oauth-openid-connect-and-tokens.md): how identity and permissions travel between systems.
- [RBAC: roles, groups and where it breaks](./rbac-roles-groups-and-where-it-breaks.md): the model to try first.
- [Tool permissions, blast radius & the trust boundary](../tool-calling/permissions-blast-radius-and-the-trust-boundary.md): the same questions for what an AI tool may do.
- [Multi-tenant isolation](../content/05-safety-multitenancy/multi-tenant-isolation.md): keeping customers' data apart.
- [Security & privacy sense](../technical-product-sense/security-and-privacy.md): the wider security instincts.

## Sources

- NIST, Special Publication 800-162, [*Guide to Attribute Based Access Control (ABAC) Definition and Considerations*](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-162.pdf) (January 2014, with later updates), section 2.4.3: the policy enforcement, decision, information and administration points (as of 2026-12-26).
- OWASP, [*A01:2025 Broken Access Control*](https://owasp.org/Top10/2025/A01_2025-Broken_Access_Control/): ranked first, the account-identifier weakness, server-side enforcement, deny by default except for public resources, logging failures, and tests (as of 2026-12-26).
- OWASP, [*A01 Broken Access Control*, Top 10:2021](https://owasp.org/Top10/2021/A01_2021-Broken_Access_Control/): first in the 2021 edition (as of 2026-12-26).
- The support ticket, the billing portal and the code are invented. The code's assertions are in `access-control/code/lesson1_check.py`.
