# Tech debt & estimation

*Part of [Technical product sense for the AI PM](./README.md)*

*Last reviewed: 2026-12 · Volatility: stable*

<!-- voice: human -->

You ask for two extra fields on the sign-up form, and engineering says three weeks (an invented
case we'll take apart below). Your first instinct is to say "it's a form", and you can feel how
badly that would land. This lesson is about the two things hiding behind numbers like that one.
The first is technical debt, the cost of past shortcuts that every new change has to pay. The
second is the estimate itself, which is a range with reasons inside it, and the reasons are where
the useful conversation lives.

## Debt charges interest

**Technical debt** is the accumulated cost of shortcuts: code and design choices that made sense
at the time, or didn't, and now slow down every future change. It isn't the same as bad
engineering. Some debt is a deliberate trade to ship sooner, and that's legitimate as long as the
"later" in "we'll fix it later" is real and scheduled. Other debt builds up by accident, as
requirements shift and rushed decisions pile on each other.

Either way, debt charges interest. Every feature built on a shaky base takes longer and breaks more
often, and left unpaid, it can reach the point where simple changes take weeks. Your role is to
keep the debt visible and prioritised. That usually means translating "the code is a mess" into
something like "this is why the last three features slipped, and here's what paying it down buys
us".

AI features pick up a debt of their own. Prompts nobody can safely edit, no evals, model versions
nobody tracks and a data pipeline held together by hand all stay invisible until quality slips and
nobody can say why. Funding evals and observability early is how you avoid that kind of debt.

## Put debt on the same map as features

Technical work, features and debt paydown alike, can sit on one effort-and-impact map. Putting
them side by side is what stops debt from losing to the next new idea every single quarter.

```mermaid
quadrantChart
  title Effort vs. impact
  x-axis Low effort --> High effort
  y-axis Low impact --> High impact
  quadrant-1 Big bets
  quadrant-2 Quick wins
  quadrant-3 Minor / fill-ins
  quadrant-4 Time sinks
  "Fix flaky checkout": [0.25, 0.9]
  "Re-platform billing": [0.9, 0.85]
  "Add evals to AI feature": [0.35, 0.8]
  "Rename a label": [0.15, 0.2]
  "Custom reporting engine": [0.85, 0.35]
```

Quick wins (low effort, high impact) usually go first. Big bets (high effort, high impact) get
planned deliberately, and time sinks (high effort, low impact) deserve hard questions. The items
on this map are illustrations, and where any real item lands is a judgment you make with your
engineering lead, not something the chart decides.

## Reading an estimate

An estimate is a range of likely outcomes, not a date. When an engineer says "about two weeks",
it's fair to hear "probably two, could be one, could be four". A few habits help.

- **Ask what makes it big or small.** "We've done this before" and "we've never touched that
  system" tell you more than the number does.
- **Treat a wide range as information.** "Two to six weeks" says there's unknown risk. The usual
  fix is a **spike**, a short, time-boxed investigation that narrows the range, rather than a
  demand for a tighter guess.
- **Watch the last stretch.** In this lesson's view, the last stretch of a project often takes longer than
  the plan says, because edge cases, error handling and polish tend to arrive late. So treat
  "almost done" as a status to probe, and ask what is still unknown.
- **Ask whether AI coding tools are in the number.** The evidence on how much they speed teams up
  is mixed. A 2025 trial by Model Evaluation and Threat Research (METR) found experienced
  open-source developers took 19% longer with AI tools, and METR describes its later follow-up
  data as an unreliable signal. Don't shave an estimate on the promise of AI help, and ask what
  the team has measured on its own codebase. The detail is in [measuring and
  governing](../ai-assisted-development/measuring-and-governing.md).
- **Expect integration to cost more than the parts.** Two features that touch the same system
  don't add up neatly, and the overlap is where estimates tend to blow up.

You're not there to squeeze the number down. You're there to understand it, so you can sequence
the work, cut scope with your eyes open and set expectations you can keep.

## From the show: how much time for debt?

Jayesh Govindarajan, describing what he tells PMs at Salesforce, puts the ownership plainly.

> "if you have tech debt on your teams, that's still your problem because you're going to eventually slow down and you won't know why because your engineers are fixing problems."
> — Jayesh Govindarajan, [*What an AI-Native Product Team Actually Looks Like at Salesforce*](https://www.youtube.com/watch?v=_jBa_YEobGI), The Growth Podcast, around 45:23

Practitioners budget for it in different ways. At a couple of previous companies, Stephanie Leue
says, tech debt and platform work was a strategic pillar with a share of the whole organisation's
time.

> "we want to invest at least 20% of our time as an organization into tech debt or into evolving the platform."
> — Stephanie Leue, [*How to Build High Performing Product Teams | Lessons from 15+ Years in Product with Stephanie Leue*](https://www.youtube.com/watch?v=erql22ZbLWI), The Growth Podcast, around 38:12

Hila Qu, a former vice president (VP) of growth at GitLab and Acorns, speaking about growth teams,
sizes it as a dedicated lane of work instead.

> "My rule of thumb is at least there should be one swim lane dedicated to either tech debt, as you mentioned, infrastructure work."
> — Hila Qu, [*How to Crush Your Growth Role, with Former Gitlab and Acorns VP of Growth Hila Qu*](https://www.youtube.com/watch?v=AdSoYYPPfNc), The Growth Podcast, around 03:30

A little later in the same episode she puts that lane at about one third of the team's effort. So
the two differ in size, a fifth against a third, and in shape, an organisation-wide share against
a lane inside each team. Both are practitioners' rules of thumb, and neither guest gives data
behind the number. An organisation-wide share is easy to defend in planning but can turn into a
tax nobody steers. A dedicated lane keeps the work visible, but it can starve when that lane's
people get pulled onto a launch. Pick one with your
engineering lead, and revisit it when the debt map changes.

On AI speed-ups, Charles Zedlewski of Together AI is openly sceptical of the large claims.

> "I find claims of 3x to be very suspicious."
> — Charles Zedlewski, [*Inside the AI Stack of an $8.3B AI Company's Product Team | Together AI*](https://www.youtube.com/watch?v=8TgxUPSuvNQ), The Growth Podcast, around 55:51

His reason is that much of building software is discovery, debate and coordination, which don't
get much faster with AI.

## Worked example: "three weeks for a form"

This example is invented, and so are its numbers. Instead of "it's a form", you ask the engineer to
walk you through the three weeks. The walk turns up five pieces of work.

1. The new fields need a schema change on a 40-million-row table. On this database, assume, that
   change locks the table unless it's done in stages.
2. Existing users need a backfill, so their records have values for the new fields.
3. Three services validate sign-up data, and all three need changing.
4. Old versions of the mobile app will keep sending the old shape for months, so the server has to
   accept both.
5. A partner depends on a data export that has to carry the new fields.

The form itself is about two days. The system the form touches is the three weeks.

Now the negotiation becomes specific instead of adversarial. Do old app versions really need
support, or can the fields stay optional until the next forced upgrade? Does the partner export
need the fields at launch, or can it wait for a later quarter? Could the backfill run lazily, the
next time each user logs in, instead of all at once? Each question trades scope against time on
purpose, and each one only exists because you asked what the three weeks were made of. Reading an
estimate means taking it apart rather than challenging the total.

## Where it goes wrong

- **Invisible debt** never reaches the roadmap, so it compounds until the team grinds to a halt.
- **Estimates treated as promises** get committed to customers at the optimistic end of the range.
- **Debt always losing** happens when features beat paydown every time, because the cost of the
  debt was never made concrete.
- **AI features with no foundations** ship without evals or observability, and nobody can
  diagnose the first quality drop.
- **Squeezing instead of decomposing** talks the number down without changing the scope, which
  tends to produce the original date anyway, minus the tests.

## What to do next

- [ ] Put this quarter's debt items on the same effort-and-impact map as your features.
- [ ] For the next large estimate, ask what makes it large and write down the pieces.
- [ ] When a range is wide, ask for a spike before you commit to a date.
- [ ] Agree with your engineering lead how debt gets time, as a share or as a lane, and check it
      each quarter.
- [ ] For each AI feature, confirm that evals and observability are funded, not deferred.

## Related lessons

- [How systems are built](./how-systems-are-built.md): why a change in one box spreads to others.
- [Reliability & failure](./reliability-and-failure.md): what unpaid debt looks like in production.
- [Technical sense for AI systems](./technical-sense-for-ai.md): the debt specific to AI features.
- [Prioritization & roadmaps](../technical-product-management/prioritization-and-roadmaps.md)
  (technical product management): putting debt into the order of work.
- [Measuring and governing](../ai-assisted-development/measuring-and-governing.md) (AI-assisted
  development): what to measure when agents write some of the code.

## Sources

- METR, [*We are Changing our Developer Productivity Experiment
  Design*](https://metr.org/blog/2026-02-24-uplift-update/), 24 February 2026 (the 2025 result of
  19% longer, and the follow-up described as an unreliable signal) (as of 2026-12-06).
- METR, [*About*](https://metr.org/about) (the full name, Model Evaluation and Threat Research) (as
  of 2026-12-06).
- Quotes from The Growth Podcast with Aakash Gupta ([news.aakashg.com](https://www.news.aakashg.com)), used under its licence. The transcript text is machine-made and the quotes have not been checked against the audio.
