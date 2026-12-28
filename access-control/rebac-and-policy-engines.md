# ReBAC and policy engines

*Part of [Access control for the technical PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

A manager shares a folder with the finance team, and a month later one analyst moves to another part of the company. The documents in that folder never had her name on them, and yet until this morning she could open every one. Whether she still can at lunchtime depends on how your system stores sharing and how quickly it notices a change.

Some access rules are about **relationships** more than job titles or attributes. She's a member of Finance, Finance can view the folder, and the document sits in the folder. **Relationship-based access control** (ReBAC) stores those facts as small links, called **relationship tuples**, and answers a request by following them.

## Access as a path

```mermaid
flowchart LR
  P["user:priya"] -->|"member"| G["group:finance"]
  G -->|"viewer"| F["folder:q3"]
  F -->|"parent of"| D["doc:plan"]
  D -.->|"can priya view?<br/>yes: a path exists"| P
```

Each solid arrow is a stored fact. A check asks whether some path from this person to this document grants the permission, given rules such as "viewers of a folder can view the documents in it". Change one fact and every answer that ran through it changes too, which is what makes sharing and inheritance manageable.

A system like this has two parts. The **authorization model** says which kinds of objects exist and how relations combine, for instance that editors count as viewers. The **tuples** are the facts, each saying that some subject has some relation to some object. A subject can be a person or a whole set, such as "the members of the finance group".

Google's 2019 paper on **Zanzibar** describes this design running as one system for services including Calendar, Drive and YouTube. It says Zanzibar scales to trillions of access control lists and millions of authorization requests per second. OpenFGA, an open-source project, describes itself as "a high-performance, flexible authorization/permission engine inspired by Google Zanzibar."

## The stale answer

Speed comes from caches and copies, and a copy can be behind. The Zanzibar paper calls one consequence the **new enemy problem**. In its example, Alice removes Bob from a folder and then has new documents moved into it, and Bob must not see them even though a check running on old data would let him. Zanzibar's answer is a token that the application stores with each version of the content and sends with later checks, so that a check is never evaluated on permissions older than that version.

You don't need that machinery to ask the product question. After someone is removed, how long can a check still say yes, and does the answer differ for content added since? A few seconds may be fine for a lunch menu and unacceptable for a board paper.

The other question that catches teams out runs backwards. "May Priya view this document?" is one walk through the links, whereas "which documents can Priya view?" means searching from the other end. OpenFGA has a separate list-objects request for it. If your product has a "shared with me" page, raise this before the design is fixed.

## Where does the rule live?

A second decision sits next to the first. A **policy engine** evaluates rules that are kept outside your application code, so a service asks "may this subject do this to that?" and gets allow or deny back. You'd do it to review and test one set of rules instead of five copies, and to change a rule without rewriting each service. In exchange you take on a new dependency, a new language and the job of feeding the engine accurate facts.

**Open Policy Agent** (OPA) calls itself "an open source, general-purpose policy engine". Its policies are written in a language called Rego, and it became a graduated project of the Cloud Native Computing Foundation in January 2021. **Cedar** is "a language for writing and enforcing authorization policies in your applications", which AWS released as open source in May 2023. Its README says it's built for models such as RBAC and ABAC and designed to be analyzed by tools.

## Worked example: a rule that failed open

*This example is invented, to show the method. `access-control/code/test_examples.py` runs both drafts and both safe versions with `cedarpy` 4.12.3 and OPA 1.23.3, and checks every row of the table below.*

The rule is that an editor may edit a report from their own department, and a suspended user may do nothing. A natural first draft in Cedar writes the second half as `forbid (principal, action, resource) when { principal.suspended };`, and in Rego adds the line `not input.user.suspended`.

Now give both a finance editor whose record has no `suspended` field at all, asking to edit a finance report. Both drafts **allow** her. Cedar's documentation says that when a policy hits an error it is skipped, and reading a missing attribute is an error, so the `forbid` quietly drops out. In the Rego draft, `not` succeeds when the value is undefined.

The safe version demands proof that the person isn't suspended. In Cedar it reads:

```cedar
permit (principal, action == Action::"edit", resource is Report)
when { principal.roles.contains("editor") && principal.department == resource.department };

forbid (principal, action, resource)
unless { principal has suspended && principal.suspended == false };
```

And in Rego:

```rego
default allow := false

allow if {
	input.action == "edit"
	"editor" in input.user.roles
	input.user.department == input.resource.department
	input.user.suspended == false
}
```

| Request against a finance report | First draft | Safe version |
| --- | --- | --- |
| Priya, finance editor, not suspended, edit | Allow | Allow |
| Sam, support viewer, edit | Deny | Deny |
| Dana, finance editor, suspended, edit | Deny | Deny |
| Lee, support editor, edit | Deny | Deny |
| Priya, delete | Deny | Deny |
| Finance editor with no `suspended` field, edit | **Allow** | Deny |

Five of the six rows agree, so a test suite built from well-formed users would have passed the first draft. Cedar denies a request unless some `permit` matches and lets any satisfied `forbid` override it, and both help here, but neither rescues a `forbid` that errored. Cedar also offers validation of policies against a schema, which is worth asking your team about.

The `default` line in Rego matters for a related reason. Without it, a request that fails to match gets no answer at all instead of `false`. OPA's REST API documentation says an undefined document returns status 200 with no `result` property, so a caller that only looks for errors can misread it.

## The same team, as relationships

Four tuples are enough for the folder in the opening.

```text
group:finance  member  user:priya
folder:q3      viewer  group:finance#member      # members of finance can view folder q3
folder:q3      editor  user:lee
doc:plan       parent  folder:q3                 # the document lives in folder q3
```

With the two rules "editors can view" and "a document inherits its folder's viewers", Priya and Lee can view `doc:plan`, Sam can't, and Priya can't edit it. Delete the first tuple and she loses the folder and everything in it at once, provided nothing is still answering from an old copy.

## Choosing

Roles in your identity server are enough for a few stable jobs in one application. Rules about attributes that several services must share point toward a policy engine. Users who share folders and documents with each other point toward a relationship store. You may end up with both, using the store for who is connected to what and the engine for conditions such as time or device. This is my judgment rather than a standard, and each step adds a system somebody has to run at three in the morning.

## Where it goes wrong

- **The same rule, copied into several services**, each copy edited on its own schedule.
- **The engine is unreachable and nobody chose what happens.** Decide that it refuses, and make sure the refusal is logged.
- **Removed people still pass**, because a cached check is older than the removal.
- **A missing fact reads as permission**, as in the example above.
- **The listing page arrives late in the design**, and it runs one check per row.
- **A rule changes without review.** A policy edit deserves the same care as a code change.

## Run it yourself

`access-control/code/lesson5_relationships.py` walks the four tuples. It has no caching, consistency token, depth limit or storage, so it shows the idea and nothing you should ship.

```python
    if relation == "viewer":
        if has(tuples, obj, "editor", user, seen):           # editors can also view
            return True
        for o, r, parent in tuples:                          # inherit from the folder
            if (o, r) == (obj, "parent") and has(tuples, parent, "viewer", user, seen):
                return True
    return False
```

The last line is the default deny: if no path is found, the answer is no. The safe policies are saved in the same folder as `lesson5_report.cedar` and `lesson5_report.rego`. The first drafts sit beside them, in files with `UNSAFE_first_draft` in the name, so don't copy those.

To check the table yourself, install `cedarpy==4.12.3`, download the OPA 1.23.3 binary, and run `OPA_BIN=/path/to/opa python3 access-control/code/test_examples.py`. The script prints SKIP for an engine it can't find or whose version differs.

## What to do next

- [ ] Sort your access rules into roles, attributes and relationships.
- [ ] Ask how long a removed person can still pass a check.
- [ ] Add a test case where each fact a rule reads is missing.
- [ ] Decide what happens when the decision service is down.
- [ ] Price the "everything shared with me" page before promising it.

Then ask your engineering team: if we remove someone from a group now, what's the longest they can still open a file, and have we measured it?

## Related lessons

- [ABAC: deciding with attributes and context](./abac-deciding-with-attributes-and-context.md): the attribute rules these engines evaluate.
- [Keycloak Authorization Services](./keycloak-authorization-services.md): a built-in policy model on an identity server.
- [Authentication, authorization and the access-control model](./authentication-authorization-and-the-access-control-model.md): the enforcement and decision points.
- [Knowledge graphs: governance, quality and trust](../knowledge-graphs/governance-quality-and-trust.md): keeping a graph of facts trustworthy.

## Sources

- Pang et al., [*Zanzibar: Google's Consistent, Global Authorization System*](https://www.usenix.org/system/files/atc19-pang.pdf), USENIX ATC 2019, Abstract and sections 2.1 to 2.4: the services, the scale, relation tuples, the "new enemy" problem and the consistency token, which the paper calls a zookie (as of 2026-12-26).
- OpenFGA, [project README](https://github.com/openfga/openfga/blob/main/README.md): the quoted description (as of 2026-12-26). OpenFGA, [*Concepts*](https://openfga.dev/docs/concepts): authorization models, relationship tuples and list-objects requests (as of 2026-12-26).
- Open Policy Agent, [project README](https://github.com/open-policy-agent/opa/blob/main/README.md): the quoted description (as of 2026-12-26). [*Policy Language*](https://www.openpolicyagent.org/docs/policy-language): Rego and `default` (as of 2026-12-26). [*REST API*](https://www.openpolicyagent.org/docs/rest-api): the response for an undefined document (as of 2026-12-26).
- CNCF, [*Open Policy Agent* project page](https://www.cncf.io/projects/open-policy-agent-opa/): graduated on January 29, 2021 (as of 2026-12-26).
- Cedar, [project README](https://github.com/cedar-policy/cedar/blob/main/README.md): the quoted description, RBAC and ABAC, analysis and schema validation (as of 2026-12-26). [*Authorization*](https://docs.cedarpolicy.com/auth/authorization.html): default deny, forbid overrides permit, and skip on error (as of 2026-12-26). [*Operators and functions*](https://docs.cedarpolicy.com/policies/syntax-operators.html): reading a missing attribute is an evaluation error (as of 2026-12-28).
- AWS, [*Introducing Cedar, an open-source language for access control*](https://aws.amazon.com/about-aws/whats-new/2023/05/cedar-open-source-language-access-control/), May 10, 2023 (as of 2026-12-26).
- The folder story, people, tuples and policies are invented. The relationship answers are checked in `access-control/code/lesson5_relationships.py`. The policy table and the undefined result without `default` are asserted by `access-control/code/test_examples.py`, run with `cedarpy` 4.12.3 and OPA 1.23.3 on 2026-12-28.
