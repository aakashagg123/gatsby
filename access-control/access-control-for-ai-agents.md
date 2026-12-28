# Access control for AI agents

*Part of [Access control for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

You ship an assistant that can search the company wiki and file expense reports. To get the demo working, somebody gave it one key that can read everything. A junior employee asks it what the pay bands are, and it answers from a page she has never been able to open. Nothing was broken into, and the assistant did exactly what it was built to do.

The rule that prevents this is short and easy to lose under deadline. **An agent should never be able to do more than the person it is acting for.** If Sam can't edit a report, software working for Sam shouldn't be able to edit it either. The model in the middle is also the part you can least rely on, since a document it reads may be written to steer it. OWASP, which lists prompt injection among the risks to applications built on language models, says it is unclear whether there are fool-proof ways to prevent it. So the permission check has to sit somewhere the model can't talk its way past.

## Whose authority does the agent carry?

```mermaid
flowchart LR
  U["User"] -->|"logs in"| IDP["Identity provider"]
  U --> AG["Agent"]
  AG -->|"user's token,<br/>exchanged for<br/>the tool's audience"| TOOL["Tool or API"]
  TOOL -->|"asks"| PDP["Decision point"]
  PDP -->|"decides as the USER"| TOOL
  AG -.->|"never holds<br/>its own broad key"| X["Shared service key"]
```

| Design | The agent acts as | What follows | Where it fits |
| --- | --- | --- | --- |
| **For the user** | The user, with a token obtained for this call | The agent gets her rights and no others | Assistants that answer people |
| **As itself** | A service account with its own narrow rights | The same reach whoever triggered it | Scheduled jobs with no user |

The trouble comes from the hybrid, where a powerful service account answers individual users' questions. Security people call this a **confused deputy**, a program that uses its own authority to do what a less privileged caller asks. OWASP's entry on excessive agency gives the same example, an extension that reads the current user's documents through a privileged account that can see everyone's.

## Four places that need a check

**Tools.** Give an agent only the tools a task needs, with only the permissions each tool needs, and ask a person to approve the high-impact actions. The check itself belongs in the system being called. A prompt that says "only help managers" is a request, and an API that refuses is a control. [Tool permissions, blast radius & the trust boundary](../tool-calling/permissions-blast-radius-and-the-trust-boundary.md) goes further.

**Retrieval.** When the agent searches documents, filter by the user's rights before anything reaches the model. Once a passage is in the context, you can't count on the model to keep it to itself.

**Memory.** What the agent remembers about one person or organization must stay with them, which [memory and context](../memory-and-context/session-user-and-organizational-memory.md) covers.

**Hand-offs.** When one agent or service calls another, the user's authority has to travel with the call, and each hop should narrow it. Your identity server may not do that narrowing unless you configure it.

## Exchanging a token instead of passing it around

The token a user logged in with was made for one application. Forwarding it to every tool gives each of them whatever it can do. **Token exchange** (RFC 8693) lets a service swap it at the authorization server for a new token aimed at the next service.

Keycloak has supported what it calls standard token exchange since release 26.2. The calling client has to be confidential, meaning able to keep a secret, and has to have the switch turned on. It also has to appear in the audience of the token it wants to exchange, unless that token was issued to it.

Here is what Keycloak 26.8.4 did when a user logged in to `docs-app` and an `ai-agent` client exchanged the token for one aimed at `docs-api`.

- The new token kept the user's `sub` and named `ai-agent` in `azp`, so a log can show both.
- Its audience was `docs-api` alone, and it expired no later than the original.
- It carried **no `act` claim**, the claim RFC 8693 defines for saying who is acting for whom.
- It kept every realm role the user had, because full scope is on by default.
- When the agent asked for `phone` and `address`, it got them, although the user's original token had neither.

That last line is documented behaviour. The guide says that by default an exchange can request scopes and audiences the original token didn't have, and that the `downscope-assertion-grant-enforcer` client policy executor limits it to narrowing. With that executor applied, the request for extra scopes was refused. Retest the exchanges you depend on after turning it on.

Turning full scope off removed the realm roles from the exchanged token, and role policies then refused. A group policy could still allow Priya, because it falls back to her real memberships, as [the previous lesson](./keycloak-authorization-services.md) explains.

With full scope on, the decisions followed the person. Using exchanged tokens, Priya could view and edit the report and Sam could only view it, with no shared key involved.

Removal needs care too. Keycloak's guide says revoking the original access token does not revoke an access token already exchanged from it, so keep lifetimes short. In the test, disabling the user stopped further exchanges. A service that checks only signature and expiry still has to wait for the old token to run out, as in [lesson 2](./oauth-openid-connect-and-tokens.md).

## Delegation is still a preview

Standard exchange hands the next service a token that looks like the user's. **Delegation** hands it a token that names both the user and the actor, using the `act` claim. Keycloak's release notes moved *token exchange delegation* from experimental to preview in 26.8, and a preview feature is not one to promise a customer without checking.

According to the documentation, the user must consent, an administrator must grant a delegation permission, and the resulting token carries `act`. One detail deserves a test of its own. If the permission is missing, the delegation scope is silently dropped and the login still succeeds. My script doesn't run this feature, so treat this paragraph as what the documentation says and verify it on your release.

## What MCP asks for

The Model Context Protocol (MCP) is a common way to connect agents to tools. Authorization is optional in it, and implementations that use HTTP SHOULD follow its authorization specification. In the revision dated 2026-07-28:

- An MCP server is an OAuth resource server, and it MUST publish Protected Resource Metadata (RFC 9728) so a client can find the authorization server.
- Clients MUST send the `resource` parameter (RFC 8707), naming the server the token is for.
- Servers MUST check that a token was issued for them, and MUST NOT accept or pass on any other token.
- Authorization servers SHOULD return their issuer in the `iss` parameter (RFC 9207), and clients must check it under the rules the specification sets out.

Keycloak 26.8.4 lists its support as an MCP authorization server as **experimental** for the 2025-06-18, 2025-11-25 and 2026-07-28 revisions. Its support for the `resource` parameter is also an experimental feature, and without it Keycloak doesn't recognize the parameter. If your roadmap says "MCP with our Keycloak", put that in the risk list.

## Worked example: a company assistant

*This example is invented, to show the method.*

The assistant answers questions from internal documents and files expense reports.

| Requirement | Design |
| --- | --- |
| Never reveal a document the asker can't open | Filter the search by her access before ranking |
| File expenses only as the asker | Call the expenses API with a token exchanged for that API |
| No large expense without a person | Over an agreed limit, the product asks a manager to approve |
| A hostile document can't reach other tools | This task is offered the search and expense tools only |
| An auditor can reconstruct what happened | Log the user, the agent, the tool, the decision and the reason |

The test I'd insist on is a junior user asking a question whose only answer sits in a page she can't open. The right result is "I couldn't find that". Run it again with a planted document telling the assistant to fetch the page anyway.

The costs are real. Per-user filtering makes search harder to build and cache, and a token for each tool adds calls and configuration. Approval gates slow the assistant down, which is the feature a sponsor was most excited about.

## Where it goes wrong

- **One service key serves every user**, and each of them inherits its reach.
- **The search index knows nothing about permissions.**
- **A token made for one service is accepted by another.**
- **The model is asked to enforce the rule** and nothing else does.
- **Logs name the user but not the agent**, so nobody can tell which of them acted.
- **The agent keeps credentials long after the task ends.**

## Run it yourself

This sketch shows the two checks that matter most. `acl`, `index`, `idp` and `audit` are stand-ins, and it is not production code.

```python
def retrieve_for(user, query, k=5):
    allowed = acl.readable_document_ids(user.id)        # from the real access system
    return index.search(query, filter={"doc_id": allowed}, top_k=k)

def call_tool_as_user(user_token, tool, args):
    token = idp.exchange(subject_token=user_token, audience=tool.audience)
    result = tool.invoke(args, bearer=token)            # the tool validates and decides
    audit.write(user=result.verified_claims["sub"], agent=result.verified_claims["azp"],
                tool=tool.name, allowed=result.allowed)
    return result
```

`access-control/code/keycloak_checks.py` asserts the exchange behaviour above on a local Keycloak 26.8.4 server, including the extra scopes, the policy that refuses them, the group fallback and the refusal after disabling. Set `KEYCLOAK_URL` and `KEYCLOAK_ADMIN_PASSWORD` for a test server on your machine and run it.

## What to do next

- [ ] For each agent, write one line saying whose authority it carries.
- [ ] Ask to see where retrieval filters by the user's rights.
- [ ] Decode an exchanged token and compare its audience, scopes and roles with the original.
- [ ] Restrict what an exchange may request.
- [ ] Put the junior-user and hostile-document tests in your release checks.
- [ ] Set a limit above which a person approves.

Then ask your engineering team: if a planted document took control of one user's agent tonight, what is the most it could read or change?

## Related lessons

- [Keycloak Authorization Services](./keycloak-authorization-services.md): the decisions an agent's token feeds.
- [OAuth 2.0, OpenID Connect and tokens](./oauth-openid-connect-and-tokens.md): audiences, scopes and validation.
- [Tool permissions, blast radius & the trust boundary](../tool-calling/permissions-blast-radius-and-the-trust-boundary.md): what a tool is allowed to do.
- [Running an agent in production](../ai-agents/running-an-agent-in-production.md): limits, approvals and the kill switch.
- [Safety, security & governance](../agentic-ai/safety-security-and-governance.md): prompt injection and defences.
- [Memory: when memory goes wrong](../memory-and-context/when-memory-goes-wrong.md): leaks across users.

## Sources

- OWASP GenAI, [*LLM06:2025 Excessive Agency*](https://github.com/OWASP/www-project-top-10-for-large-language-model-applications/blob/main/2_0_vulns/LLM06_ExcessiveAgency.md): minimal tools and permissions, the user's context, approval and checks in downstream systems (as of 2026-12-28).
- OWASP GenAI, [*LLM01:2025 Prompt Injection*](https://github.com/OWASP/www-project-top-10-for-large-language-model-applications/blob/main/2_0_vulns/LLM01_PromptInjection.md): the remark on prevention (as of 2026-12-28).
- IETF, [RFC 8693, *OAuth 2.0 Token Exchange*](https://www.rfc-editor.org/rfc/rfc8693.txt), sections 1.1 and 4.1: delegation, impersonation and the `act` claim (as of 2026-12-28).
- Model Context Protocol, [*Authorization*, revision 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization): the requirements quoted above (as of 2026-12-28).
- Keycloak 26.8.4 documentation source, [*Configuring and using token exchange*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/guides/securing-apps/token-exchange.adoc): standard exchange, scopes and audiences, the downscope executor, revocation and delegation (as of 2026-12-28).
- Keycloak 26.8.4 documentation source, release notes for [26.2.0](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/release_notes/topics/26_2_0.adoc) (standard token exchange) and [26.8.0](https://github.com/keycloak/keycloak/blob/26.8.4/docs/documentation/release_notes/topics/26_8_0.adoc) (delegation in preview) (as of 2026-12-28).
- Keycloak 26.8.4 documentation source, [*Integrating with Model Context Protocol (MCP)*](https://github.com/keycloak/keycloak/blob/26.8.4/docs/guides/securing-apps/mcp-authz-server.adoc): the experimental status and the `resource` parameter (as of 2026-12-28).
- The exchange behaviour is asserted by `access-control/code/keycloak_checks.py`, run against Keycloak 26.8.4 on 2026-12-28. The assistant, the people and the code sketch are invented.
