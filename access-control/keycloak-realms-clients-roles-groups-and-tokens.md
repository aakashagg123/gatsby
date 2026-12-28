# Keycloak: realms, clients, roles, groups and tokens

*Part of [Access control for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Your team has decided not to build login again, and someone has proposed Keycloak. It will take passwords and second factors off your plate and hand your applications signed tokens. It will also ask you to choose how users are divided, which roles exist and what each token carries, and those choices are hard to reverse once customers depend on them.

**Keycloak** is an open-source identity and access management server, released under the Apache 2.0 licence. It speaks OpenID Connect, OAuth 2.0 and SAML. This lesson covers its parts and its defaults, and [the next one](./keycloak-authorization-services.md) covers its built-in permission rules.

## Everything lives in a realm

```mermaid
flowchart TB
  subgraph REALM["Realm: demo"]
    USERS["Users<br/>and credentials"]
    GROUPS["Groups"]
    RROLES["Realm roles"]
    subgraph CLIENT["Client: docs-app"]
      CROLES["Client roles"]
      MAPPERS["Protocol mappers<br/>(what goes in the token)"]
    end
  end
  USERS --> GROUPS
  USERS --> RROLES
  GROUPS --> RROLES
  USERS -->|"logs in via"| CLIENT
  CLIENT -->|"issues"| TOK["Tokens with claims"]
```

The documentation says a **realm** "manages a set of users, credentials, roles, and groups", that a user belongs to and logs into one, and that realms are isolated from one another. So the first product question is how many user populations you have.

| Part | What it is | What it means for your product |
| --- | --- | --- |
| **Client** | An application that asks Keycloak to log users in or to issue tokens | Your web app, your API, a partner's app |
| **Realm role** | A role for the whole realm | A job that spans applications |
| **Client role** | A role in one client's own namespace | A permission that means something in one app |
| **Composite role** | A role that includes other roles | A hierarchy, as in [lesson 3](./rbac-roles-groups-and-where-it-breaks.md) |
| **Group** | A set of users who inherit its attributes and role mappings | A team or department |
| **Protocol mapper** | A rule that puts a value into a token | How a fact about a user reaches your code |

It can also pass login to other identity providers, sync users from LDAP or Active Directory, and offer passkeys and one-time codes. What it doesn't do by itself is know your objects. A role in a token says Priya is an editor and says nothing about which report she may edit, so that needs [Keycloak's authorization services](./keycloak-authorization-services.md), your own code or a [policy engine](./rebac-and-policy-engines.md).

## What reaches the token

I built a small realm and wrote down, as assertions, what Keycloak 26.8.4 did with it. It has realm roles `viewer` and `editor`, where `editor` is a composite that includes `viewer`, plus a group `finance` and a client `docs-app`. Priya is given only `editor` and put in `finance`, while Sam is given `viewer`.

**Composite roles expand.** Priya's access token listed both `editor` and `viewer`, although only `editor` had been assigned to her. It also carried `offline_access`, `uma_authorization` and `default-roles-<realm>`, which arrive through the realm's default roles.

**Groups stayed out until they were asked for.** With no group mapper on the client, Priya's token had no `groups` claim. After one was added it showed `"groups": ["finance"]`.

**A custom attribute was silently dropped.** The script set `department` on a user through the admin API, the call succeeded, and nothing was stored. The documentation explains that by default the server "will only recognize the attributes defined in your user profile configuration". After `department` was declared in the user profile and a mapper was added, the claim appeared. The script lets users see the field and lets only administrators edit it, which matters as soon as a rule depends on it.

**Every role went into the token.** A new client had **Full Scope Allowed** switched on, so its tokens held all the roles the user had. The documentation warns that this "unnecessarily widens the blast radius if a token is compromised" and that the switch is deprecated and will be removed in a future release. Turn it off and map only the roles each client needs, or use the *Full Scope Disabled* client policy to enforce that across a realm.

None of this happens by accident in a well-run setup. Roles, groups and attributes live in Keycloak, and putting each one into a token is a separate decision that somebody should own.

## Worked example: laying out a realm for a B2B product

*This example is invented, to show the method.*

A company sells a document product to other businesses and has staff who support it.

| Decision | Choice | Why |
| --- | --- | --- |
| Realms | `staff` and `customers` | Different people, different administrators, different login rules |
| Customer companies | One realm, with each company as an organization | One realm per customer multiplies the settings somebody maintains |
| Realm roles | `viewer`, `editor`, `admin` | A short list named after jobs |
| Client roles | `export` on the document app | A permission that only one app understands |
| Groups | One for each customer team, holding role mappings | A new hire joins a group and gets the access |
| Tokens | Full scope off, short access token | A leaked token does less |
| Master realm | Server administration only | Operators stay apart from users |

The documentation describes **organizations** as the way to represent business customers and partners inside one realm, so check what your release supports before settling the second row. The `master` realm is special, because its users can be granted the right to manage other realms. That's why I'd keep applications out of it.

The one-realm choice has a cost. A setting you change for one customer may change it for all of them, and a mistake in the shared realm reaches everybody.

## What running it asks of you

Login is now your service. If it's down, people can't sign in, so the production guide describes two or more instances, a supported database and HTTPS. It also calls it best practice to put the admin console and admin API on a different hostname or path from the public login pages.

Upgrades need a plan and an owner. The upgrade guide warns that Keycloak does not support rolling back database changes, so going back means restoring the old installation and the database backup. Rolling updates are supported for patch releases from 26.6.0, while a minor or major upgrade means shutting the server down first. As of 28 December 2026 the downloads page offered 26.8.4, and you should expect that number to move.

There's no licence fee, though the people who run it are a real cost. Compare that total with a managed identity service.

## Where it goes wrong

- **Full scope stays on**, and every token carries every role.
- **An attribute never arrives**, because nobody declared it, and a rule that depends on it refuses everyone.
- **Users can edit a fact that grants access.** Check the profile permissions for every attribute a rule reads.
- **Applications land in the master realm.**
- **The admin console is open to the internet** or to too many people.
- **Role names are hard-coded in many services**, so renaming one needs all of them released together.
- **The first upgrade is rehearsed in production.**

## Run it yourself

`access-control/code/keycloak_checks.py` builds the realm above on a local 26.8.4 server, asserts each behaviour in this lesson and deletes the realm. These are some of the admin REST calls it makes. They're shortened, and they aren't a production configuration.

```text
POST /admin/realms                                  {"realm":"demo","enabled":true}
POST /admin/realms/demo/roles                       {"name":"editor"}
POST /admin/realms/demo/roles/editor/composites     [ <the viewer role> ]
POST /admin/realms/demo/groups                      {"name":"finance"}
POST /admin/realms/demo/clients                     {"clientId":"docs-app","publicClient":true, ...}
POST /admin/realms/demo/clients/{id}/protocol-mappers/models
     {"name":"groups","protocol":"openid-connect",
      "protocolMapper":"oidc-group-membership-mapper",
      "config":{"claim.name":"groups","access.token.claim":"true","full.path":"false"}}
PUT  /admin/realms/demo/users/profile               (the profile, with "department" added)
```

Set `KEYCLOAK_URL` and `KEYCLOAK_ADMIN_PASSWORD` for a test server on your own machine, then run the file. It refuses to use a remote host, and it prints SKIP if the version differs.

## What to do next

- [ ] Write down your user populations and give each a realm, with a reason.
- [ ] Turn off full scope and list the roles each client needs.
- [ ] For every claim your code reads, name who can change the value behind it.
- [ ] Decode a real token for each type of user, and keep that as a test.
- [ ] Keep realm configuration in version control.
- [ ] Name the owner of upgrades and backups, and book a rehearsal.

Then ask your engineering team: who upgrades this server, how would we get back if the upgrade failed, and have we tried it?

## Related lessons

- [OAuth 2.0, OpenID Connect and tokens](./oauth-openid-connect-and-tokens.md): the tokens Keycloak issues.
- [RBAC: roles, groups and where it breaks](./rbac-roles-groups-and-where-it-breaks.md): designing the role list.
- [Keycloak Authorization Services](./keycloak-authorization-services.md): resources, policies and permissions.
- [Identity management in Flowable](../flowable/phases/03-user-tasks-identity-and-forms/03-identity-management/docs/en.md): how a process engine connects to an identity source.

## Sources

Keycloak documentation is cited from its source at the `26.8.4` tag.

- [*Core concepts and terms*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/server_admin/topics/overview/concepts.adoc) and [*Features*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/server_admin/topics/overview/features.adoc): realms, clients, composite roles, groups and the feature list (as of 2026-12-28).
- [*Role scope mappings*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/server_admin/topics/roles-groups/con-role-scope-mappings.adoc): the full scope warning and the client policy (as of 2026-12-28).
- [*user-profile.adoc*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/server_admin/topics/users/user-profile.adoc), "Understanding Managed and Unmanaged Attributes": the quoted words (as of 2026-12-28).
- [*Organizations*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/server_admin/topics/organizations/intro.adoc) and [*Master realm access control*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/server_admin/topics/admin-console-permissions/master-realm.adoc) (as of 2026-12-28).
- [*Configuring Keycloak for production*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/guides/server/configuration-production.adoc) and [*Preparing for an upgrade*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/upgrading/topics/prep_migration.adoc) (as of 2026-12-28).
- [*LICENSE.txt*](https://github.com/keycloak/keycloak/blob/26.8.4/LICENSE.txt), Apache License 2.0, and the [downloads page](https://www.keycloak.org/downloads) (as of 2026-12-28).
- The token, claim and default behaviour is asserted by `access-control/code/keycloak_checks.py`, run against Keycloak 26.8.4 on 2026-12-28. The B2B layout and the people are invented.
