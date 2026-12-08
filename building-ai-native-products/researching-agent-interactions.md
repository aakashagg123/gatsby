# Practice: researching agent interactions

*Part of [Building AI-native products](./README.md)*

*Last reviewed: 2026-12 · Volatility: medium*

<!-- voice: human -->

Picture this (an illustration, with made-up numbers). You run a survey before launch, and 80% of support agents say they would "always check the AI's draft before sending." Two months after launch, the logs show most drafts going out within seconds of appearing, which is too fast for anyone to have read them. The survey wasn't lying, exactly. People reported what they believed about themselves, and the logs recorded what they did on a busy afternoon. This practice lesson is about researching the second thing, because that's the one your product has to survive.

## Say, do and record

You can't learn how people supervise an agent by asking what they like. Stated opinions and real behaviour often differ. The gap matters more for a tool that acts on the user's behalf, since the cost of an unchecked action lands on someone. The research has to watch what people do: what they hand off, what they check, what they undo, and when they stop trusting the output. It also has to look at the agent's own record, because logs show behaviour at a scale no interview can.

Three sources of evidence answer different questions. What users **say** shows beliefs and wishes. What users **do**, watched live, shows habits and surprises. What the system **records** shows scale and rare events. Use all three, and give the most weight to findings where they agree.

```mermaid
flowchart LR
  A["What users say<br/>interviews, diaries"] --> D["Findings"]
  B["What users do<br/>shadowing, Wizard of Oz"] --> D
  C["What the system records<br/>logs, signals"] --> D
  D --> E["Design change or eval case"]
  E -. "next round" .-> A
```

## Five methods that suit agents

**Log analysis** shows what happens at scale. Sample real sessions and read them. Look for tasks users hand off and tasks they redo, edits after the agent's output, undo and override actions, abandoned runs and repeated attempts at the same goal. Pair numbers with reading: count the pattern, then read ten cases of it.

Logs of an agent's work are among the more sensitive data a product holds, because they contain what users typed and what the agent saw about customers. So treat consent as part of the method, not a legal footnote. Tell users plainly that sessions may be reviewed to improve the product, honour any opt-out, de-identify before analysis, limit who can read raw traces, and delete them on a schedule. If you can't explain the review to a user without discomfort, narrow it until you can.

**Shadowing and think-aloud sessions** show why. Watch users work with the agent on real tasks and ask them to say what they're thinking. Notice where they check, where they hesitate, what they ignore and what surprises them, and don't help. Note the moments when the agent was wrong and whether the user noticed.

**Wizard-of-Oz tests** let you try an agent before you build it. A person plays the agent behind the scenes while the user believes, or knows, that it's automatic. That lets you test the interaction design, the pacing and the trust questions before the model exists, or while it's still weak. The ethics need care: tell participants afterwards, and never test anything with real consequences.

**Diary studies** show trust over weeks. Ask a small group to record each use over a few weeks, which is a common length as a rule of thumb, noting the task, how they checked, what went wrong and how they felt. A diary shows how trust changes with time, which a single session can't.

**Structured interviews** probe mental models and past incidents. Ask about specific past episodes, not general opinions. "Tell me about the last time the agent got something wrong" teaches more than "Do you trust it?" Ask what they believed it could do, what they checked and why, and what would make them stop using it. Then probe the edges, such as money, customers and privacy.

## From finding to action

A finding is only useful if it leads somewhere. For each one, write the behaviour, the evidence, the cause and the response. The response might be a design change, an eval case, a risk-register entry or a change to the copy. Failure episodes also belong in the eval set from [Practice: hill climbing](./hill-climbing-in-practice.md), where they become test cases that stop the same failure coming back.

## The tradeoffs

Interviews give you why, and logs give you how much, so depth trades against scale. Live work is realistic and messy, while lab tasks are clean and artificial. Wizard-of-Oz tests are cheap and early, while logs need a live product. And the most useful data tends to be the most sensitive, so collect the least that answers the question and accept that you'll sometimes miss a pattern because of it.

## From the show: what people say versus what they do

Frederic de Todaro, in an episode on AI experimentation, put the core distinction in two sentences.

> "So product discovery will tell you what users say they want. Experimentation tell you what they actually do."
> — Frederic de Todaro, [*Complete Course: AI Experimentation*](https://www.youtube.com/watch?v=MC1FfWdAyX4), The Growth Podcast, around 01:00:31

Matt Arbesfeld, whom the episode introduces as the founder and CEO of LogRocket, named session replays as a good way to see engagement with AI features, while ranking a harder signal above them.

> "Looking at session replays of people using the AI features, kind of seeing what engagement looks like with your AI is really good, but there's nothing better than people spending money and just telling you how much they love it."
> — Matt Arbesfeld, [*15 Steps to Build a $100M+ AI Company*](https://www.youtube.com/watch?v=LofdaeSJiLs), The Growth Podcast, around 44:18

His point is a useful check on research enthusiasm. Watching behaviour beats asking about it, and paying behaviour is a stronger signal still, though it arrives late and tells you little about why.

## Worked example: Mossdraft's three rounds

*Mossdraft is the invented support copilot used throughout this track. All findings and numbers are made up for teaching.*

The first round came before the build, as a Wizard-of-Oz test. Two team members drafted replies by hand and showed them in the reply box as "Mossdraft drafts", and five support agents worked normally for two days. The finding was that agents read the first line, then skimmed, and didn't check order numbers. The team responded with a risk entry for "wrong detail unnoticed" and a design change to underline facts. Participants were told afterwards who had written the drafts.

The second round came in early release, using logs and shadowing. Of 1,200 drafts, 61% were sent unedited. The team read 40 of them, and six held a wrong detail. In shadowing, agents said they "trust the order bit because it's from the system". The response was the source line and the weekly sampling rule from the earlier lessons. The support team was also told that sampled drafts would be read for quality, not for individual performance reviews.

The third round came in steady use, as a diary study. Eight agents kept a diary for three weeks, and two wrote that they had stopped reading drafts after the second week. One wrote, "It's been right so many times that I just hit send." The response was a design change that varies the check, so a random 1 in 20 drafts gets a "please confirm the order number" step. The interview guide also gained a question about complacency. That spot-check costs every agent a few seconds on one draft in twenty, which the team judged worth it.

> **Capstone step 5.** Fill in a research plan for your feature. Write your interview guide using the template and plan one of each: a before-build test, an early-release log review and a diary.

## The template

There are three sheets: the interview guide, the research plan and the finding card.

```text
INTERVIEW GUIDE (45 min)
1  Warm-up: your role, a typical day with tickets (5)
2  Last time the agent helped: walk me through it (10)
3  Last time it got something wrong: what happened, how did you find out? (10)
4  What do you think it can and cannot do? How do you know? (5)
5  What do you check before you send, and why? What do you skip? (10)
6  What would make you stop using it? What would you hand off if it were better? (5)
Probes: "show me", "what did you expect", "what happened next". Do not describe the agent as accurate.
```

```text
RESEARCH PLAN
Question to answer:             Decision it informs:
Method(s): logs / shadow / Wizard of Oz / diary / interviews
Who (n, roles, experience):     When (round: pre-build / sandbox / early release / steady state)
Consent and privacy: what users are told ___ opt-out ___ de-identified ___ who reads ___ deleted after ___
Owner:                          Date of readout:
```

```text
FINDING
Behaviour seen:            Evidence (n, where):       Cause (our guess):
Response: design change / eval case / risk entry / copy        Owner / due:
```

## Where it goes wrong

- **Asking opinions about behaviour.** "Would you trust it?" tells you little about what people will do on a busy day.
- **Leading questions.** The agent is described as clever, then rated.
- **Only happy users.** Early adopters aren't the market, and they forgive more than everyone else.
- **One-off research.** Trust changes, so a single study goes stale within weeks.
- **No follow-through.** Findings sit in a deck and nothing in the product changes.
- **Over-collecting.** Logs are kept without a purpose, a limit or the users' understanding, and the research becomes a liability.

## What to do next

- [ ] Write the research question and the decision it informs before choosing a method.
- [ ] Mix say, do and record in the plan.
- [ ] Ask about specific past episodes in interviews.
- [ ] Run a Wizard-of-Oz or sandbox test before launch.
- [ ] Sample and read logs, with consent, de-identification and a deletion date.
- [ ] Repeat a round or run a diary to see trust change.
- [ ] Give every finding a response and an owner, and put failure episodes into the eval set.

## Related lessons

- [How users behave with agents](./how-users-behave-with-agents.md) covers what to look for.
- [Practice: hill climbing](./hill-climbing-in-practice.md) turns findings into eval cases.
- [User research](../product-sense/user-research.md) is the general method.
- [Communication](../product-sense/communication.md) is about sharing findings.
- [Running an agent in production](../ai-agents/running-an-agent-in-production.md) covers logs and monitoring.

## Sources

- Saleema Amershi and others, [*Guidelines for Human-AI Interaction*](https://www.microsoft.com/en-us/research/publication/guidelines-for-human-ai-interaction/), Microsoft Research, 2019, and the [HAX Toolkit guidelines library](https://www.microsoft.com/en-us/haxtoolkit/library/), both as of 2026-12-08: the guidelines that user research should check against.
- Mossdraft, its studies, findings and numbers are invented for teaching. "Wizard of Oz" is used here as the common name of the method.
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
