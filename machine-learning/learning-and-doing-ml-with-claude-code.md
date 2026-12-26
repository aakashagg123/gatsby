# Learning and doing ML with Claude Code

*Part of [Machine learning for the product and technology leader](./README.md)*

*Last reviewed: 2026-10 · Volatility: fast*

<!-- voice: human -->

An engineer messages you on Tuesday: the coding agent tried dozens of model settings overnight and the best one beats last week's score. Do you move the launch date up? Before you do, you'd want to know which rows that "best" score was measured on. An agent that picked its winner on the test rows has given you a number that's partly luck.

Claude Code is an agentic assistant that runs in your terminal, where it can read files, edit code, run commands and read the results. Much of machine learning (ML) work has that shape, since an experiment is a script that prints a score. So an agent can write the script, run it, read the score and try again while you're doing something else. It speeds up the loop from [lesson 3](./training-loss-and-gradient-descent.md), and it leaves the job of deciding what counts as an honest score with you. This lesson covers that job, and then turns the same tool into a tutor for this module.

These details change between versions. Every statement about it here comes from its documentation as of 26 December 2026, so check the page for your own version.

## You hold the contract

```mermaid
flowchart LR
  Y["YOU<br/>frame the question<br/>set the split, baseline and metric<br/>review the evidence"] --> A["AGENT LOOP<br/>read the data<br/>write the code<br/>run it<br/>read the output"]
  A --> C["CHECKS<br/>asserts and tests<br/>a test-set ledger<br/>a leak audit"]
  C -->|"a check fails"| A
  C -->|"the checks pass"| Y
```

The agent can't know from your files alone everything your business means by a fair test, so you have to write it down. Claude Code reads a file called `CLAUDE.md` at the start of every session, which makes it the natural home for the rules from lessons 2 to 5. A short one for a churn project might look like this.

```text
# ML rules for this repo
- Data: data/train.csv and data/valid.csv. Never open anything under data/test/.
- Split by customer_id, never by row.
- Report a baseline first: do nothing, and the best single rule.
- Choose settings on the validation rows.
- I score the test rows once, at the end, with score_test.py. Do not run it.
- Set seeds. Log every run to runs.log: settings, split, score.
- Show the command you ran and its output. Do not report a number you did not run.
```

These lines are guidance. The documentation says Claude treats `CLAUDE.md` as context and not as enforced configuration. For a rule with no exceptions it points to a deny rule or a **hook**. A hook is a command of yours that Claude Code runs at a fixed point, such as just before a tool call. So sort your rules into the ones the agent should know and the ones it must not be able to break, and pay the upkeep only on the second group.

## Keep the test labels out of reach

A deny rule in `.claude/settings.json` blocks Claude's built-in file tools from reading a path.

```json
{
  "permissions": {
    "deny": ["Read(./data/test/**)"]
  }
}
```

That's worth having, and it's weaker than it looks. The permissions page calls it a best-effort attempt, which also covers some shell commands Claude Code recognizes, such as `cat`. It doesn't cover a Python script that opens the file itself, and writing and running such scripts is normal work for an ML agent. The **sandbox** adds a limit enforced by your operating system on the agent's shell commands and the programs they start. It's off until you turn it on. A blocked command may be retried outside it unless you switch the retry off, and the documentation says it isn't a security boundary.

This lesson's judgment is that the dependable control is a simple one. Keep the final labels somewhere the agent's machine can't reach, and run the last score yourself or in your release pipeline. It costs you a manual step and a slower final answer, which is a small price for a number you can defend.

## Plan, check, then get a second pair of eyes

For an open question, ask for the experiment design before any code: which split, which baseline, which metric, which settings and what result would change your mind. Claude Code has a **plan mode** for this, which you can start with `claude --permission-mode plan`. It reads, explores and writes a plan, and edits through its file tools are usually held until you approve. It isn't read-only, though, because a shell command run during planning can change files. Also, from version 2.1.346, `/plan` in some wide fullscreen terminals opens a sidebar and keeps your current permission mode, so Claude can edit while it plans.

Then give it something that comes back pass or fail. The documentation says Claude "stops when the work looks done", and that without a check to run you become the check. In ML the checks are ones you've met. The loss should fall, and no customer should sit on both sides of the split. No single column should predict the label suspiciously well, and the test rows should be scored once. You can ask for them in the prompt, or wire one into a `Stop` hook that sends Claude back to work when a script fails (Claude Code caps how many times in a row). Either way, ask for evidence, meaning the command, its output and the log line.

The agent that wrote an experiment shouldn't be its only reviewer. A **subagent** is a helper with its own context, and a fresh one doesn't see your conversation. Point it at one job, such as finding leakage and any use of the test rows, and let it read files without editing them. The best-practices page warns that "a reviewer that's asked to find problems will always find *something*", so tell it to report only what would change the result.

## Letting it run overnight

How much the agent does without asking depends on its **permission mode**. In Manual mode it stops before most edits and commands. In auto mode a second model, a classifier, reviews actions instead of you, and it can be wrong. With version 2.1.283 or later, auto mode is the built-in starting mode for interactive terminal and VS Code sessions. A flag or your settings can change that, so look at what your team runs.

For scripts, `claude -p "prompt"` runs once and exits. With version 2.1.302 or later, such a run starts in Manual mode when nothing sets a mode, and calls that need approval are denied unless something approves them. You can list the approved tools with `--allowedTools`, use the `dontAsk` mode to deny whatever would have prompted, and cap the run with `--max-turns` or `--max-budget-usd`. Start narrow. More freedom saves you interruptions and raises the cost of a mistake, so match it to how easily the work can be undone.

## Worked example: what the shortcut costs

*This example is invented. The churn data is generated by code with a fixed seed, and every number can be reproduced with `python3 machine-learning/code/lesson8_agent_guardrails.py`. It needs only the standard library and the other files in that folder.*

An agent can try 36 settings of a decision tree: 12 depths and 3 minimum leaf sizes. We train on 800 customers, choose on 1,200 validation customers, keep 400 as the test set and hold another 3,600 back that are never used to choose anything. The scores are balanced accuracy from [lesson 1](./what-machine-learning-is.md).

**The ledger.** A small object in the code does the scoring, writes every evaluation to a log and refuses to score the test rows twice. The disciplined run leaves 36 validation entries and 1 test entry. It chooses depth 4 with at least 20 rows in each leaf, which scores 61.1% on test. A second run tries to choose by test score, and the ledger stops it at setting 2 of 36. It only guards scoring that goes through it, which is why the labels still need to be out of reach.

**The overstatement.** What if there had been no ledger? We repeat the whole experiment 30 times on new customers, pick a winner by test score and compare that score with the same model's score on the 3,600 fresh rows.

| How the winner was chosen | Reported minus fresh, average of 30 repeats |
| --- | --- |
| By test score, 1 setting tried | −0.4 points |
| By test score, 6 settings tried | +1.4 points |
| By test score, 36 settings tried | +2.5 points |
| By validation score, 36 tried, then scored on test | +0.4 points |

With 36 tries the test score came out above the fresh score in 23 of 30 repeats. Choosing on validation leaves a gap of 0.4 points with a standard error of 0.6, so it can't be told apart from zero. Would 2.5 points change your launch decision? If the model has to beat last week's by one point, it certainly should. We didn't measure searches larger than 36 settings.

**The leak audit.** The third check finds the best single cut on each column and flags any column that scores above 90%, a limit we picked for this example. On 3,000 clean customers nothing is flagged, and the strongest column is support tickets at 62.8%. Add the `retention_offer_sent` column from [lesson 2](./data-features-labels-and-leakage.md) and it scores 96.6% on its own, so the audit flags it. A column that strong deserves an investigation before anyone celebrates, and a weaker leak could still slip under the limit.

## Using it as a tutor

Here the risk runs the other way. If the agent does the exercise, you finish the module and can't repeat any of it. Run `/output-style learning`, or pick the Learning style in `/config`. Claude then explains its choices in short `Insight` blocks and, at points with a real design decision, leaves a few lines for you marked `TODO(human)` and waits. The style is an instruction to the model, so nothing forces it.

Then make yourself predict. Before you run `python3 machine-learning/code/lesson4_overfitting.py`, write down which tree depth you expect to win. Ask Claude to change one thing, such as the learning rate in lesson 3, and say what will happen before it does. Ask it to add a leaky column and watch which check catches it. You can point it at a file with `@`, for instance `@machine-learning/code/mlp.py`, and have it walk you through the backward pass. It can be confidently wrong, so check anything that matters against the lesson and its sources.

## Where it goes wrong

- **Tuning on the test rows:** the agent keeps the setting with the best test score, and the report overstates the model.
- **A leak by convenience:** it adds a helpful-looking column that only exists after the outcome.
- **A number with no run behind it:** the summary states a score and no command or output backs it.
- **A quiet change:** the split or the seed moved, so the score moved, and nobody can say why.
- **A guard rail mistaken for a wall:** the deny rule is in place and a script reads the file anyway.
- **The author as reviewer:** the context that made the mistake is asked to find it.
- **Skipped learning:** the exercise passes and you couldn't write the key lines yourself.

## Run it yourself

This is the heart of the ledger. `TestSetReused` is the error it raises, `balanced_accuracy` comes from lesson 1's code and `self.protected` is the split named `test`.

```python
def score(self, split, predict, note=""):
    if split == self.protected and self.count(split) >= 1:
        raise TestSetReused(f"the {split} rows were already scored once: {self.log[-1]}")
    rows, labels = self.splits[split]
    value = balanced_accuracy(predict(rows), labels)
    self.log.append((split, round(value, 4), note))
    return value
```

The leak audit is shorter still, built on a function that tries cut points in both directions on each column. In a column with fewer than 80 distinct values it tries every one. Otherwise it steps through the sorted values, which still leaves at least 40 cut points.

```python
def leak_audit(rows, labels, names, limit=0.90):
    """Names of columns that predict the label better than `limit` on their own."""
    return [n for n, s in zip(names, column_strength(rows, labels)) if s > limit]
```

## What to do next

- [ ] Ask, "How many times did the agent score the test rows, and where is the log that shows it?"
- [ ] Put the split, baseline, metric and test-set rules in a short `CLAUDE.md`.
- [ ] Turn each rule that can't bend into a hook or a deny rule, and check where it stops working.
- [ ] Keep the final test labels off the agent's machine.
- [ ] Have a fresh reviewer look for leakage, and ask for the command behind every reported number.
- [ ] Limit unattended runs to the tools they need, with a cap on turns or spend.
- [ ] When you're learning, predict before you run and write the marked lines yourself.

## Related lessons

- [Data: features, labels, splits and leakage](./data-features-labels-and-leakage.md): the leaks the audit looks for.
- [Generalization: overfitting and the bias–variance tradeoff](./generalization-overfitting-and-bias-variance.md): why the test rows are kept for the end.
- [Prompting inside coding agents](../prompt-engineering/prompting-inside-coding-agents.md): prompt patterns for coding agents.
- [Plan mode](../harness-engineering/phases/07-planning-and-subagents/02-plan-mode/docs/en.md) and [Supervisor and workers](../harness-engineering/phases/07-planning-and-subagents/04-supervisor-and-workers/docs/en.md): build these features yourself to see how they work.
- [Evaluation and observability](../evaluation-and-observability/README.md): the same discipline for features built on a large language model.
- [Running an agent in production](../ai-agents/running-an-agent-in-production.md): limits and a kill switch for agents that act on their own.

## Sources

- Claude Code documentation, [How Claude Code works](https://code.claude.com/docs/en/how-claude-code-works): the agentic assistant in the terminal and its tools for reading, editing and running commands (as of 2026-12-26).
- Claude Code documentation, [How Claude remembers your project](https://code.claude.com/docs/en/memory): `CLAUDE.md` read at the start of every session, treated as context and not enforced configuration, and the `PreToolUse` hook for blocking (as of 2026-12-26).
- Claude Code documentation, [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices): hooks and deny rules as deterministic controls; "Claude stops when the work looks done"; `Stop` hooks and their block limit; asking for evidence; the reviewer warning; `--max-turns` and `--max-budget-usd`; typing `@` to include a file (as of 2026-12-26).
- Claude Code documentation, [Configure permissions](https://code.claude.com/docs/en/permissions), section "Read and Edit": best-effort `Read` deny rules, recognized commands such as `cat`, and scripts that open files themselves (as of 2026-12-26).
- Claude Code documentation, [Bash sandboxing overview](https://code.claude.com/docs/en/sandboxing): off until turned on, the operating-system limit on shell commands and the programs they start, and the warning that it isn't a security boundary (as of 2026-12-26). The unsandboxed retry is described on the permissions and best-practices pages above.
- Claude Code documentation, [Choose a permission mode](https://code.claude.com/docs/en/permission-modes): Manual and auto modes, the starting mode by version, plan mode, its shell commands and the `/plan` sidebar, and `dontAsk` (as of 2026-12-26).
- Claude Code documentation, [Create custom subagents](https://code.claude.com/docs/en/sub-agents): a fresh context without your conversation history, and restricted tools (as of 2026-12-26).
- Claude Code documentation, [Run Claude Code programmatically](https://code.claude.com/docs/en/headless): `claude -p`, `--allowedTools`, `dontAsk` and the Manual start from version 2.1.302 (as of 2026-12-26).
- Claude Code documentation, [Output styles](https://code.claude.com/docs/en/output-styles): the Learning style, `Insight` blocks, `TODO(human)`, `/output-style` and `/config` (as of 2026-12-26).
- The churn data, the settings and every score are invented and come from `machine-learning/code/lesson8_agent_guardrails.py`, which reproduces them and asserts each quoted value.
