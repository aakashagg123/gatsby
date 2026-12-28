# RBAC: roles, groups and where it breaks

*Part of [Access control for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

An enterprise prospect asks whether your product can let a regional finance lead approve invoices for her region and nobody else's. Sales says yes, we have roles. A year of promises like that one can leave you with a permission screen that no customer admin understands, so it's worth knowing what a role can say and what it can't.

**Role-based access control** (RBAC) gives permissions to roles instead of to people, and then gives people roles. A "billing admin" role holds the right to see and change invoices, and whoever holds the role can do both. It's easy to explain to a buyer and fairly easy to review, because "who can change invoices?" becomes "who holds these roles?". I'd start a new product here unless a requirement already rules it out.

## Three links

```mermaid
flowchart LR
  U1["Priya"] --> R1["Role: editor"]
  U2["Sam"] --> R2["Role: viewer"]
  R1 --> P1["edit report"]
  R1 --> P2["view report"]
  R2 --> P2
  R1 -.->|"inherits"| R2
```

One link says which people hold which role, and another says what each role may do. An optional third lets one role inherit from another, so that an editor can do everything a viewer can. Notice what's missing from "edit report". It doesn't say which report, so the honest reading is any report.

The idea has a formal standard behind it. NIST proposed a unified RBAC model in 2000, and it was adopted as INCITS 359-2004 and revised as INCITS 359-2012. NIST's FAQ describes the standard's reference model as four components: core RBAC, hierarchical RBAC, static separation of duty and dynamic separation of duty. **Separation of duty** means keeping two powers apart, such as requesting a payment and approving it. The static kind restricts which roles a person can be assigned together. The dynamic kind restricts the roles a person has active in a session.

## Roles and groups do different jobs

A group is a set of people, and a role is a set of things that may be done. Keycloak, the identity server we'll meet in [lesson 6](./keycloak-realms-clients-roles-groups-and-tokens.md), puts it this way in its documentation: groups are "a collection of users to which you apply roles and attributes", while roles "define types of users, and applications assign permissions and access control to roles." My suggestion is to give roles to groups and put people in groups, so that a new hire joins "Finance" once and gets what Finance gets.

## Where a role runs out

The NIST guide to attribute-based access control says RBAC "does not easily support multi-factor decisions", such as ones that depend on where someone is. It adds that forcing such decisions into roles means creating numerous ad hoc roles with few members, which leads to what is often called **role explosion**. The finance lead in the opening is that case. "Her region" is a fact about her and about the invoice, and a role can only hold it by putting it in the role's name.

Real organizations can end up with a lot of roles. A case study that NIST's RBAC pages describe, of a large European bank with over 50,000 employees and 1,400 branches, found approximately 1,300 roles.

## Worked example: how the count multiplies

*This example is invented, to show the method. The counts are assumed.*

A document product launches with four roles: `viewer`, `editor`, `admin` and `billing`. Then customers ask that viewers and editors be limited to their own department and region. The team puts both into the role names, giving `editor-finance-eu` and its siblings.

| State | Count | Roles |
| --- | --- | --- |
| Launch | 4 | The four job roles |
| 5 departments, 3 regions | 2 × 5 × 3 + 2 = **32** | Viewer and editor split every way, plus `admin` and `billing` |
| One more department | 2 × 6 × 3 + 2 = **38** | Six new roles |
| One more region instead | 2 × 5 × 4 + 2 = **42** | Ten new roles |

By this point the question "what can a `viewer-legal-apac` see?" needs somebody to go and look, and every reorganization means editing people's role assignments by hand.

The roles multiplied because department and region aren't jobs. They're **attributes** of the person and of the document. Keep the four job roles, store department and region as data, and add one rule that an editor may edit documents from their own department and region. A new department then means a new value and no new roles. That rule belongs to the next model, in [ABAC: deciding with attributes and context](./abac-deciding-with-attributes-and-context.md).

## Designing the list

Start from jobs ("what does a support agent do all day?") rather than from a catalogue of permissions. Keep the names plain enough that a customer's admin can guess what they grant. My own rule of thumb, which is no standard, is that built-in roles should fit on one screen. If they don't, something that should be an attribute or a relationship has probably become a role. Each role also needs an owner who is allowed to delete it.

The tradeoff you can't avoid is between a few coarse roles, which people understand and which grant more than some holders need, and many narrow ones, which are precise and hard to review. Letting customers define their own roles is a selling point with a support bill attached, and it can restart the explosion inside each account.

## Where it goes wrong

- **The explosion itself.** Each exception becomes a new role until nobody can say what any of them does.
- **One `admin` that can do everything**, handed to too many people because nothing narrower exists.
- **Privilege creep**, where people change jobs and keep the old roles.
- **Names that mislead.** A `viewer` who can export the whole database isn't viewing in any sense a customer would accept.
- **A role standing in for an object check.** The app confirms you're an editor and never asks whose document you're editing.

## Run it yourself

`access-control/code/lesson3_roles.py` implements inheritance and one static separation-of-duty rule. It's a sketch, without storage or audit.

```python
def assign(held, new_role):
    """Block a conflicting pair, including one that arrives through inheritance."""
    result = set(held) | {new_role}
    if any(pair <= expand(result) for pair in CONFLICTS):
        raise ValueError("separation of duty violated")
    return result
```

The word `expand` matters there. In the file, `finance-lead` inherits `payment-approver`, so giving it to someone who can request payments must fail too. A check that looked only at directly assigned roles would let it through.

Keycloak has inheritance built in, under the name **composite role**. Its 26.8.4 documentation says that "when a composite role is mapped to a user, the user gains the roles associated with the composite role". So an `editor` role that includes `viewer` gives an editor both. The same page warns against overusing composite roles.

## What to do next

- [ ] List your roles on one page, each with an owner and a sentence in plain words.
- [ ] Circle any role name that contains a department, a region or a customer.
- [ ] Decide which pairs of powers one person must never hold.
- [ ] Schedule an access review, with a way to remove what isn't used.

Then ask your engineering team: how many roles exist today, how many have a single holder, and where do we check which record the holder is touching?

## Related lessons

- [ABAC: deciding with attributes and context](./abac-deciding-with-attributes-and-context.md): rules about objects and conditions.
- [Keycloak: realms, clients, roles, groups and tokens](./keycloak-realms-clients-roles-groups-and-tokens.md): realm roles, client roles, composites and groups.
- [Authentication, authorization and the access-control model](./authentication-authorization-and-the-access-control-model.md): the decision these roles feed.
- [Tool permissions, blast radius & the trust boundary](../tool-calling/permissions-blast-radius-and-the-trust-boundary.md): least privilege for AI tools.

## Sources

- NIST, [*Role Based Access Control* project page](https://csrc.nist.gov/projects/role-based-access-control) (marked archived): adoption as ANSI INCITS 359-2004 and revision as INCITS 359-2012 (as of 2026-12-26).
- NIST, [RBAC FAQ](https://csrc.nist.gov/projects/role-based-access-control/faqs), "What Is The RBAC Standard?": the 2000 proposal and the four model components. Static separation of duty concerns user assignments, and dynamic separation concerns roles activated in a session (as of 2026-12-26).
- NIST, [*Role Engineering and RBAC Standards*](https://csrc.nist.gov/projects/role-based-access-control/role-engineering-and-rbac-standards) (marked archived): the European bank case study and its figures (as of 2026-12-26).
- NIST, Special Publication 800-162, [*Guide to Attribute Based Access Control*](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-162.pdf), section 2.1: the limits of RBAC and "role explosion" (as of 2026-12-26).
- Keycloak 26.8.4 documentation source, [*Groups compared to roles*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/server_admin/topics/roles-groups/con-comparing-groups-roles.adoc): the two quoted definitions (as of 2026-12-26).
- Keycloak 26.8.4 documentation source, [*Converting a role to a composite role*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/server_admin/topics/roles-groups/proc-converting-composite-roles.adoc): the quoted sentence, inheritance through composites, and the advice not to overuse them (as of 2026-12-28).
- The sales story, the role counts and the code are invented, and the counts are checked in `access-control/code/lesson3_roles.py`.
