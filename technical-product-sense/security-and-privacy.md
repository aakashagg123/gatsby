# Security & privacy sense

*Part of [Technical product sense for the AI PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: fast*

<!-- voice: human -->

Your team is about to launch an AI support agent (an invented feature we'll review later in the
lesson). It can look up a customer's account, read their incoming emails and reply on its own.
The demo went well, and the security review is booked for the week before launch. By then the
design is frozen, so every finding will be expensive. Security isn't a checklist at the end. It's
a property of decisions you've already made about what data you hold, who can see it and what an
attacker gets if one piece fails. This lesson gives you the PM's share of it, which is larger than
most PMs expect.

## Surfaces, boundaries and blast radius

```mermaid
flowchart LR
  U["Users (and attackers —<br/>same door)"] --> IN["Input surfaces<br/>forms · uploads · APIs · prompts"]
  IN --> AUTHN["Authentication<br/>who are you?"]
  AUTHN --> AUTHZ["Authorization<br/>what may YOU do?"]
  AUTHZ --> SYS["Services & data"]
  SYS --> OUT["Output surfaces<br/>pages · exports · logs ·<br/>model responses"]
  SEC["Secrets & keys"] -.->|"scoped, rotated,<br/>never in code"| SYS
  BR["Blast radius question:<br/>if THIS piece is compromised,<br/>what does the attacker get?"] -.-> IN & AUTHZ & SYS & OUT
```

Three habits cover a lot of a PM's security surface.

**Authentication is not authorization.** Logging in proves who you are, and it says nothing about
what you may see. A classic bug is an ID in a web address that anyone can change, so
`/invoices/1041` becomes `/invoices/1042`. Someone checked that the user was *logged in* but not
that they were *allowed*. Engineers call this an insecure direct object reference. Every
spec that shows data should say whose data it is and which roles may see it.
[Permissions are part of the data model](./data-and-the-data-model.md), not a filter added later.

**All input is hostile until checked.** Form fields, file names, imported spreadsheets, webhook
payloads and prompts are all text an attacker can write. Injection, which means sneaking
instructions or code into something the system treats as data, is a long-standing attack in the
form of SQL injection and newly relevant as prompt injection. The defence has the same shape each time. You
validate the input, constrain what it can do, and never let untrusted text carry authority.

**Think in blast radius.** Perfect prevention doesn't exist, so limit the damage. Give each part
the narrowest credentials that work, so the reporting service can *read* orders but not delete
them. Keep secrets in a vault rather than in code, and enforce tenant boundaries at the data layer.
Keep audit logs too, so you can answer "what happened?" A good review question for any component is "if this
were compromised tonight, what would the attacker hold tomorrow?"

## Privacy is a product surface

Security keeps attackers out, while privacy is the promise you make to the people you let in. In this
lesson's view, a PM owns a large share of it, because so much of it is decided in the spec.

- **Minimise at the spec**, because the cheapest data to protect is data you never collected. Every form
  field and analytics event is a liability that needs a purpose, so write the purpose down and cut
  the fields that don't have one.
- **Treat retention and deletion as features**, since "we delete your data" is an engineering project
  that has to reach backups, warehouses, training sets and logs. If a deletion request today would
  miss three copies, you have a roadmap item rather than a policy.
- **Consent follows use, not collection.** Data that was collected to process an order didn't come with
  permission to train a model or send a marketing email. When the use changes, the question opens
  again. This is the legal and trust side of the [data
  flywheel](../technical-product-management/tpm-for-ai-products.md).
- **Know the regulated categories**, because health data, card payments, children, biometrics and location
  each come with rules that bite. Examples include the US Health Insurance Portability and
  Accountability Act (HIPAA) for health data and the Payment Card Industry (PCI) Data Security
  Standard for card data. Personal data more broadly falls under privacy laws such as the EU's
  General Data Protection Regulation (GDPR). You don't
  need to be a lawyer, but you need the reflex that says "this kind of data means we call one".

AI now has rules of its own as well. Under the EU AI Act, the transparency duties, such as telling
people when they're dealing with an AI system, have applied since 2 August 2026. The duties for
high-risk systems were moved later by an amendment. The Commission's AI Act Service Desk now lists
2 December 2027 for the high-risk uses in Annex III, and 2 August 2028 for AI built into products
covered by Annex I. Article 2 says the Act covers providers that place AI systems on the EU market wherever
they're based, and providers and deployers outside the EU when the system's output is used in the
EU. Confirm with counsel whether and how it applies to you. It sits alongside privacy law rather
than replacing it, and the full breakdown is in [governance, audit and
compliance](../ai-security-and-guardrails/governance-audit-and-compliance.md).

## What changes with a model in the system

- **Prompt injection** arrives when retrieved documents, user messages or tool results carry
  instructions that the model may follow. Anything that enters the model's context is an input
  surface, so "the model read a malicious email and obeyed it" belongs in your threat model.
- **The lethal trifecta** is Simon Willison's name, from June 2025, for three things that together
  make an agent dangerous: access to private data, exposure to untrusted content, and the ability
  to communicate externally. With all three, an attacker can plant instructions in the content
  and get the agent to send the data out. In this lesson's view, removing one of the three is a
  sturdier fix than trying to detect every malicious instruction.
- **Output becomes a leak** when a model with over-broad retrieval is talked into showing a user
  what they shouldn't see. Retrieval has to enforce the same authorization as the rest of the product
  ([tenant isolation](../content/05-safety-multitenancy/multi-tenant-isolation.md) covers this).
- **Agents are identities** in all but name. An agent's tools are its permissions, and its credentials are often
  long-lived keys that nobody watches. Review an agent's toolbox the way you'd review an access
  grant for a new employee, and put a person in front of anything irreversible.

The Open Worldwide Application Security Project (OWASP) publishes a Top 10 for large language
model applications that works well as a review checklist. Its 2026 edition, released on 4 August
2026, puts prompt injection first and sensitive information disclosure second. Excessive agency,
meaning an AI given more power to act than its job needs, is third, and unbounded consumption,
a cost and abuse risk, is sixth.

## From the show: agents are identities

Jack Hirsch, Okta's vice president (VP) of product management and AI when the episode was
recorded, argues that companies are rolling out agents without treating them as accounts to manage.

> "And we're not thinking about them as identities that we need to manage that are being granted access to critical resources inside of the organization."
> — Jack Hirsch, [*The AI PM's Guide to Security - with Okta's VP of PM & AI, Jack Hirsch*](https://www.youtube.com/watch?v=4dWbwGCPjUY), The Growth Podcast, around 07:17

His example is a sales system's credentials handed to an automation tool, where they sit unrotated.

> "it's just sitting there as a static credential, that's a breach vector. That means that there's a static credential that probably no one is watching."
> — Jack Hirsch, [*The AI PM's Guide to Security - with Okta's VP of PM & AI, Jack Hirsch*](https://www.youtube.com/watch?v=4dWbwGCPjUY), The Growth Podcast, around 38:44

Teresa Torres raises a tension that pulls the other way. The traces that make an AI feature
debuggable, the record of every input and output, are also a store of user data.

> "Most AI products are logging your traces. [...] I actually think we need to be much more transparent about this."
> — Teresa Torres, [*Teresa Torres' Step-by-Step Guide to AI Product Discovery*](https://www.youtube.com/watch?v=wGuRuuPuYNQ), The Growth Podcast, around 46:01

Engineering will want more logging, and privacy will want less, and both have a point. Your job is
to decide what gets logged, how long it's kept, who can read it, and what users are told.

## Worked example: reviewing the support agent

This example is invented, so go back to the support agent from the opening and run three tests on it
before the formal review.

**The authorization test** comes first. The agent's lookup tool takes a customer ID as an argument. Where does
that ID come from? If the model reads it from the conversation, a user can type someone else's ID
and ask about their account. That's the invoice-number bug with a chat window in front of it.
The fix is to bind the tool to the logged-in customer's session, so the agent can only ever look up
the person it's talking to.

**The lethal trifecta** is next, and the agent has all three legs. It reads account details (private data), it
reads incoming emails (untrusted content), and it sends replies (external communication). An
email could tell it to forward the account details to an outside address. You remove a leg rather
than hoping a filter catches every attempt. Here, replies go only to the verified address on file, and
they can't contain links the agent wrote. Any reply that includes account details waits for a
person to approve it. The cost is slower replies on those tickets and some staff time, which is the
price of closing the gap.

**The blast radius** is the last test. The agent runs with one long-lived key that can read and write every
customer record. If that key leaked tonight, the attacker would hold every account tomorrow. The
fix is a read-only credential scoped to one customer per session, with refunds routed through a
separate tool that has its own limits and an audit log.

None of these needed a security engineer to spot, and all three are cheaper to fix in the spec than
in the week before launch.

## Where it goes wrong

- **Authorization by obscurity** assumes nobody will guess the web address or ID, until somebody
  writes a loop.
- **The checklist at the end** schedules security review after the design is frozen, when every
  finding is expensive.
- **Data hoarding** collects everything in case it's useful, until a breach or a deletion request
  shows how much you held.
- **One credential for everything** shares a powerful service account across features, so one leak
  exposes all of them.
- **Privacy policy fiction** promises deletion and purpose limits that the systems don't actually
  enforce, and a regulator or journalist finds the gap.
- **Traces kept forever** log every prompt and answer with no retention rule, which quietly builds
  the most sensitive dataset in the company.

## What to do next

- [ ] For every surface in your spec, write down who is authenticated, what they're authorised to
      see and which roles see what.
- [ ] List each personal-data field you collect with its purpose, and check that deletion reaches
      every copy.
- [ ] Run the lethal-trifecta test on every agent you own, and remove a leg where all three are
      present.
- [ ] Ask what each feature's credentials can do, how long they live and who rotates them.
- [ ] Decide with engineering what AI traces keep, for how long and who can read them.
- [ ] If your AI is used in the EU, ask counsel which AI Act duties apply and from when.

## Related lessons

- [Data & the data model](./data-and-the-data-model.md): permissions as part of the model.
- [Technical sense for AI systems](./technical-sense-for-ai.md): guardrails in the AI pipeline.
- [Authentication, authorization and the access control
  model](../access-control/authentication-authorization-and-the-access-control-model.md) (access
  control): the identity side in depth.
- [The threat model and guardrails](../ai-security-and-guardrails/the-threat-model-and-guardrails.md)
  (AI security and guardrails): prompt injection and defences in depth.
- [Governance, audit and compliance](../ai-security-and-guardrails/governance-audit-and-compliance.md):
  the full EU AI Act breakdown and a compliance checklist.
- [Agent safety, security & governance](../agentic-ai/safety-security-and-governance.md) and
  [safety engineering](../content/05-safety-multitenancy/safety-engineering.md).

## Sources

- Simon Willison, [*The lethal trifecta for AI agents: private data, untrusted content, and
  external communication*](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/), 16 June
  2025 (as of 2026-12-06).
- European Commission, AI Act Service Desk, [*Article 113: Entry into force and
  application*](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-113) (2 August 2026
  general application, and the amended high-risk dates of 2 December 2027 for Annex III and
  2 August 2028 for Annex I) (as of 2026-12-06).
- European Commission, [*AI Act: regulatory framework*](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai)
  (transparency rules from August 2026; high-risk timelines as extended) (as of 2026-12-06).
- OWASP GenAI Security Project, [*OWASP Top 10 for Large Language Model
  Applications*](https://raw.githubusercontent.com/GenAI-Security-Project/GenAI-LLM-Top10/main/README.md),
  2026 release, 4 August 2026 (LLM01 prompt injection, LLM02 sensitive information disclosure,
  LLM03 excessive agency, LLM06 unbounded consumption) (as of 2026-12-06).
- European Commission, AI Act Service Desk, [*Article 2: Scope*](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-2)
  (providers placing AI systems on the EU market wherever established; non-EU providers and
  deployers when the output is used in the EU) (as of 2026-12-06).
- US Congress, [*Health Insurance Portability and Accountability Act of 1996*](https://www.govinfo.gov/app/details/PLAW-104publ191),
  Public Law 104-191, on govinfo.gov (the name of the law) (as of 2026-12-06).
- PCI Security Standards Council, [*Glossary, Abbreviations and
  Acronyms*](https://www.pcisecuritystandards.org/glossary/) (the full name, "Payment Card Industry Data
  Security Standard") (as of 2026-12-06).
- European Union, [*Regulation (EU) 2016/679 (General Data Protection Regulation)*](https://eur-lex.europa.eu/eli/reg/2016/679/oj),
  Official Journal of the European Union (as of 2026-12-06).
- OWASP Cheat Sheet Series, [*Insecure Direct Object Reference
  Prevention*](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html)
  (the term "insecure direct object reference") (as of 2026-12-06).
- OWASP, [*About the OWASP Foundation*](https://owasp.org/about/) (the full name) (as of 2026-12-06).
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
