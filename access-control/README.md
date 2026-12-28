# Access control for the technical PM

*Covers RBAC, ABAC, relationship-based access, and Keycloak.*

<!-- voice: human -->

Your product decides, over and over, whether this person may do that thing to that record right now. Get it wrong in one direction and people can't do their work. Get it wrong in the other and one customer reads another's data, sometimes through a login that was working perfectly.

The questions behind those failures are product questions. Somebody has to specify who may see a shared folder and what a suspended account can still do. The same goes for how fast a removal takes effect, and how much an AI agent may do for the person it serves. This module gives you the models for specifying them, then puts the models into Keycloak, an open-source identity server. It's written for technical product managers and the engineers who work with them, and several lessons include small pieces of code you can run.

Neighbouring modules cover parts of the subject for particular settings. [Tool permissions, blast radius & the trust boundary](../tool-calling/permissions-blast-radius-and-the-trust-boundary.md) covers what an AI tool may do. [Memory: session, user & organizational](../memory-and-context/session-user-and-organizational-memory.md) covers boundaries for memory, and [Multi-tenant isolation](../content/05-safety-multitenancy/multi-tenant-isolation.md) covers keeping customers apart.

Where a lesson says what Keycloak did, a script in `access-control/code` asserts it against Keycloak 26.8.4. Run it, or your own version of it, against the release you actually use.

## Where the depth lives

| If you want the full depth on | Read |
| --- | --- |
| What an AI tool may do, and tiers of risk | [Tool permissions, blast radius & the trust boundary](../tool-calling/permissions-blast-radius-and-the-trust-boundary.md) |
| Prompt injection and defences | [Safety, security & governance](../agentic-ai/safety-security-and-governance.md) |
| Keeping tenants apart | [Multi-tenant isolation](../content/05-safety-multitenancy/multi-tenant-isolation.md) |
| Run limits, approval gates and the kill switch | [Running an agent in production](../ai-agents/running-an-agent-in-production.md) |
| Memory boundaries and deletion | [Memory & context](../memory-and-context/README.md) |
| The wider security instincts | [Security & privacy sense](../technical-product-sense/security-and-privacy.md) |
| HTTP and API basics under tokens | [The request-response contract](../api-integrations/the-request-response-contract.md) |

## The knowledge graph

```mermaid
flowchart TB
  subgraph MODEL["THE QUESTION AND ITS MODELS"]
    L1["1. Authentication vs authorization<br/>and the decision model"]
    L3["3. RBAC<br/>roles and groups"]
    L4["4. ABAC<br/>attributes and context"]
    L5["5. ReBAC and policy engines<br/>relationships, policy as code"]
  end
  subgraph TOKENS["HOW IT TRAVELS"]
    L2["2. OAuth 2.0, OIDC and tokens"]
  end
  subgraph KC["A REAL SYSTEM"]
    L6["6. Keycloak<br/>realms, clients, roles, groups"]
    L7["7. Keycloak Authorization Services<br/>resources, policies, permissions"]
  end
  subgraph AI["THE NEW CALLER"]
    L8["8. Access control for AI agents"]
  end
  L1 --> L2
  L1 --> L3 --> L4 --> L5
  L2 --> L6
  L3 --> L6 --> L7
  L4 --> L7
  L5 --> L7
  L2 --> L8
  L7 --> L8
```

The lessons fall into four groups. Lessons 1, 3, 4 and 5 are about how to decide and which model fits. Lesson 2 is about how identity and permissions cross systems as tokens. Lessons 6 and 7 show one server doing both, and lesson 8 applies the same questions to an AI agent, which I'd trust with less than the person it acts for.

## The lessons

- [**Authentication, authorization and the access-control model**](./authentication-authorization-and-the-access-control-model.md): the question every check answers, and the four parts that answer it.
- [**OAuth 2.0, OpenID Connect and tokens**](./oauth-openid-connect-and-tokens.md): delegation, login, the three tokens, and what an API must check.
- [**RBAC: roles, groups and where it breaks**](./rbac-roles-groups-and-where-it-breaks.md): roles, and how their number multiplies.
- [**ABAC: deciding with attributes and context**](./abac-deciding-with-attributes-and-context.md): rules over facts, and the cost of trusting them.
- [**ReBAC and policy engines**](./rebac-and-policy-engines.md): sharing as a graph, and rules kept outside the code.
- [**Keycloak: realms, clients, roles, groups and tokens**](./keycloak-realms-clients-roles-groups-and-tokens.md): the parts, what a token carries, and what running it costs.
- [**Keycloak Authorization Services**](./keycloak-authorization-services.md): resources, scopes, policies and permissions, with decisions from a test server.
- [**Access control for AI agents**](./access-control-for-ai-agents.md): the agent should carry the user's authority and no more.

If you're short of time, read lesson 1, then the lesson for the model your product already uses. The [recap and real-world examples](./recap.md) close the module with a self-test.
