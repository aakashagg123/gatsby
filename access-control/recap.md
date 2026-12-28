# Access control — recap & real-world examples

*Part of [Access control for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Before the self-test, look at how these questions turn up outside a lesson. Some of what follows is on the public record and some is invented to make one point, and each story says which. As you read, try to name the check or the control you would have asked about, and who on your team would answer.

## Real-world examples and war stories

**A missing object check heads an API risk list.** The OWASP API Security Top 10, in its 2023 edition, puts Broken Object Level Authorization first. An API accepts an id, such as an invoice number, and never checks that this caller may touch that object, so an attacker only has to change the id. It's a ranking of risks and doesn't count incidents. Your takeaway is that a verified login is not a permitted request, which [lesson 1](./authentication-authorization-and-the-access-control-model.md) walks through.

**A cloud breach and a regulator's findings.** A US Department of Justice case page, last updated in January 2022, says an intrusion into Capital One's stored data occurred through a misconfigured web application firewall. It says Capital One determined on July 19, 2019 that there had been an intrusion. In August 2020 the US Office of the Comptroller of the Currency (OCC) issued an $80 million civil money penalty by consent order. It found weak risk assessment before the move to the cloud, shortfalls in network security controls, data loss prevention and alert handling, and failings in internal audit and board oversight. The bank neither admitted nor denied the findings, and the order does not describe the intrusion. The product lesson is that someone has to watch and respond to what happens to data, as well as decide who may reach it.

**A bug that showed one user another user's data.** In March 2023 OpenAI reported that a bug in the open-source Redis client library had let some ChatGPT users see titles from another user's chat history. The company also said payment-related details of 1.2% of ChatGPT Plus subscribers who were active during a nine-hour window may have been visible to others. OpenAI described a shared connection returning data meant for someone else. A shared cache can cross a boundary with no attacker involved, so ask how yours is checked.

**Sharing at Google's scale.** Google's 2019 Zanzibar paper describes one authorization system serving products such as Calendar, Drive and YouTube, built on stored relationships between users and objects. Once sharing and nesting matter, access becomes a graph, and you have to plan for caching and for the question of which objects a person can see. [ReBAC and policy engines](./rebac-and-policy-engines.md) takes this up.

**The assistant that knew too much (an illustration).** An internal assistant holds a key that reads the whole wiki. A junior employee asks about pay bands and gets an answer from a restricted page. The agent had more access than the person asking, which is what [lesson 8](./access-control-for-ai-agents.md) is about. This story is invented.

**The role list that grew (an illustration).** A product launches with `viewer`, `editor`, `admin` and `billing`, then splits the first two by 5 departments and 3 regions. That makes 2 × 5 × 3 + 2 = 32 roles, and soon nobody can say what `viewer-legal-apac` allows. Department and region are facts about people and documents, so they belong in rules, as [lesson 3](./rbac-roles-groups-and-where-it-breaks.md) shows. This story is invented.

## Module recap

| Lesson | The one idea | The question it makes you ask |
| --- | --- | --- |
| [Authentication, authorization and the access-control model](./authentication-authorization-and-the-access-control-model.md) | Login says who someone is, and a separate check says what they may do | Where is this rule enforced, and what is the default? |
| [OAuth 2.0, OpenID Connect and tokens](./oauth-openid-connect-and-tokens.md) | Every token has a reader, an audience and a lifetime | If we remove access now, how long can an old token still work? |
| [RBAC](./rbac-roles-groups-and-where-it-breaks.md) | Roles describe jobs and can't name objects | Can a new admin say what each role allows? |
| [ABAC](./abac-deciding-with-attributes-and-context.md) | Rules read facts, so somebody must own the facts | Who sets each attribute, and can the user change it? |
| [ReBAC and policy engines](./rebac-and-policy-engines.md) | Sharing is a graph, and policy can live in one reviewed place | How fast does a removed person lose what was shared? |
| [Keycloak: realms, clients, roles, groups and tokens](./keycloak-realms-clients-roles-groups-and-tokens.md) | What reaches a token is a choice you make | What does our token carry, and who runs the server? |
| [Keycloak Authorization Services](./keycloak-authorization-services.md) | Strategy and enforcement mode change who gets in | What happens when Keycloak doesn't answer? |
| [Access control for AI agents](./access-control-for-ai-agents.md) | An agent should carry no more than its user's authority | What is the most a tricked agent could read or change? |

Each decision in this module turns on who is asking, what they want to do, to which object and under what conditions. The models differ in which of those they use and where the rule is kept. My view is that many failures are ordinary ones, such as a check nobody wrote, a default that allows, or a token that outlives the access behind it.

> **Walk-away question:** *"For our most sensitive object: who may read and change it, where is that decided, what happens when no rule matches, how fast does a removal take effect, and could an AI agent working for a low-privilege user reach it?"*

If your team can answer all five, you have something you can put in front of a customer's security review. If it can't, you know which lesson to reread.

## Test yourself

1. **A customer says a signed-in user saw another company's invoice. Which check do you ask about first?**
   <details><summary>Answer</summary>The authorization check on the object. Login proves who the user is, and the server must also confirm that this user may read this invoice. (<a href="./authentication-authorization-and-the-access-control-model.md">Lesson 1</a>)</details>
2. **Name the four parts of an authorization system and what each does.**
   <details><summary>Answer</summary>The enforcement point stops or allows the request. The decision point evaluates the policy. The information point supplies attributes and relationships. The administration point is where policy is written and changed. (<a href="./authentication-authorization-and-the-access-control-model.md">Lesson 1</a>)</details>
3. **Your API checks a token's signature and expiry. What else is missing?**
   <details><summary>Answer</summary>At least the issuer and the audience, and then your own decision about the scope and the user's permission. Without the audience check, a token meant for another service can pass. (<a href="./oauth-openid-connect-and-tokens.md">Lesson 2</a>)</details>
4. **A contract promises that removed users lose access at once. Access tokens last five minutes. What do you do?**
   <details><summary>Answer</summary>Change the promise or add a live check for the actions that need it. A service that only checks signature and expiry can accept the token until it expires. (<a href="./oauth-openid-connect-and-tokens.md">Lesson 2</a>)</details>
5. **What is role explosion, and how do you avoid it?**
   <details><summary>Answer</summary>Roles multiply as each exception becomes a new role. Keep a short list of job roles and move object and context limits into attribute or relationship rules. (<a href="./rbac-roles-groups-and-where-it-breaks.md">Lesson 3</a>)</details>
6. **A rule says editors may edit reports in their own department. A new hire has no department yet. What should happen?**
   <details><summary>Answer</summary>The request is refused. A missing fact must never read as permission. (<a href="./abac-deciding-with-attributes-and-context.md">Lesson 4</a>)</details>
7. **When does ReBAC fit better than roles or attributes?**
   <details><summary>Answer</summary>When access follows sharing, nesting and inheritance, such as folders and groups. A path of stored relationships grants access, so removing a link can remove what depended on it. (<a href="./rebac-and-policy-engines.md">Lesson 5</a>)</details>
8. **In Keycloak, you set a custom attribute on a user and it never appears in the token. Why might that be?**
   <details><summary>Answer</summary>By default the server only recognizes attributes declared in the user profile, and a mapper must also put the value in the token. (<a href="./keycloak-realms-clients-roles-groups-and-tokens.md">Lesson 6</a>)</details>
9. **A permission has two policies, "is editor" and "in finance". Who gets in if the strategy is changed from unanimous to affirmative?**
   <details><summary>Answer</summary>Anyone who passes either one, including an editor outside finance. Under unanimous, the default, both must pass. (<a href="./keycloak-authorization-services.md">Lesson 7</a>)</details>
10. **Your agent exchanges the user's token before calling a tool. Why can't you assume the new token can do less?**
    <details><summary>Answer</summary>In Keycloak's standard exchange the roles can carry over, and by default the request can ask for scopes the original token lacked. Configure narrowing and decode the result to check it. (<a href="./access-control-for-ai-agents.md">Lesson 8</a>)</details>

## Related lessons

- [Multi-tenant isolation](../content/05-safety-multitenancy/multi-tenant-isolation.md): keeping customers' data apart.
- [Safety, security & governance](../agentic-ai/safety-security-and-governance.md): prompt injection and defences.
- [Security & privacy sense](../technical-product-sense/security-and-privacy.md): the wider security instincts.

## Sources

- OWASP, [*API1:2023 Broken Object Level Authorization*](https://github.com/OWASP/API-Security/blob/master/editions/2023/en/0xa1-broken-object-level-authorization.md) and the [2023 list](https://owasp.org/API-Security/editions/2023/en/0x11-t10/) (as of 2026-12-28).
- US Department of Justice, [*United States v. Paige Thompson*](https://www.justice.gov/usao-wdwa/united-states-v-paige-thompson), case summary, updated January 13, 2022: the firewall statement and the July 19, 2019 determination (as of 2026-12-28).
- Office of the Comptroller of the Currency, [Consent Order #2020-036, Capital One](https://www.occ.gov/static/enforcement-actions/ea2020-036.pdf), signed August 2020, Articles II and III: the findings and the penalty (as of 2026-12-28).
- OpenAI, [*March 20 ChatGPT outage: Here's what happened*](https://openai.com/index/march-20-chatgpt-outage/), March 24, 2023 (as of 2026-12-28).
- Pang et al., [*Zanzibar: Google's Consistent, Global Authorization System*](https://www.usenix.org/system/files/atc19-pang.pdf), USENIX ATC 2019, Abstract (as of 2026-12-26).
- The pay-band assistant and the role list stories are invented.

---

← Back to [module overview](./README.md)
