<!-- Copyright 2026 Timothy Place -->

# Working with agents

Every chapter so far has assumed an arrangement without describing it: agents write, other
agents review, and you decide. This chapter describes it, using what went wrong in this
repository as the evidence, because the arrangement is shaped by how agents fail. Look at
three things: the page of standing instructions, each question that is put to you, and the
brief a reviewer is given. Leave everything an agent writes between those to the checks.

## Three parties, and one channel for each

Look at section 2 of the plan, a table of three rows.

```text
| Party | Does | Does not |
| The maintainer | Decides: accepts requirements, chooses between options, merges | Read what a check can hold |
| The writing agent | Writes every work product, each on a branch, and proposes | Merge, or change an accepted requirement without a decision entry |
| Reviewing agents | Read with one question each; others try to refute them | Edit the repository |
```

The third column matters more than the second. An agent will do whatever is not ruled out,
quickly and plausibly, so each party is defined by what it may not do.

Each pair has one channel. The writer reaches you in two forms only. A *choice* comes as a
short question with options and a recommendation, and never as a document to read. A *work
product* comes as a pull request whose description says what to read and for how long. You
reach the writer by answering, and by merging. The reviewers reach nobody directly: their
reports go to verifiers, and what the verifiers reproduce goes on a page.

The plan's last sentence on this is the one to keep: what is not in the repository or a pull
request was not communicated. An agent's memory of a conversation is a summary, and it loses
things. The repository does not. So a decision spoken in a session is written into a file
before the session relies on it.

## The standing brief is a work product

Look at `CLAUDE.md`, the page the writing agent reads at the start of every session. It has a
budget of 600 words, like any other work product, and uses 441.

It is short because of who else must read it. A brief of ten pages is a brief nobody has
checked, and an agent follows a long brief unevenly. This one has six rules, and each is
there because of a particular way agents fail:

- *The maintainer decides; ask before any decision the plan does not make.* An agent that
  meets an open question answers it, and tells you afterwards if at all.
- *Short, by budget.* An agent's text grows. Catenae's design reached 41,000 words that way.
- *A measured number is quoted with the command that reproduces it.* An agent writes a
  number that sounds right as fluently as one it measured.
- *Claims about the standard are checked against its text.* The same, for quotations.
- *The book follows its own method.* Otherwise it describes checks nobody ran.
- *Everything reaches the main branch by a pull request the maintainer merges.*

A rule in a brief is a request. The next section is about which of these requests something
holds.

## How an agent fails, and what catches it

Look at this table as the chapter's argument. Every row but the fifth happened in this repository, and
the agent in each row is the one writing this book. The fifth was seeded, in chapter 7.

| The agent | Here | What caught it |
|---|---|---|
| Writes a figure that sounds right | The review page recommended "13 dB" for MON-012. A sweep of every place a pulse can land found 12.97 | The rule that the design's cell prints the number first; `check_design.py` |
| Writes a test that cannot fail | Every `reset()` emptied, and all seven tests passed (R3) | A reviewer told to seed defects |
| Draws what it meant, not what it built | The model showed the meter emitting the reading; the monitor builds it (R7) | A reviewer with one question |
| Writes a check that fails open | A step that piped to another program and reported its success (R11) | A reviewer asked only that |
| Changes what you accepted | A figure in an accepted requirement, edited in passing | `check_decisions.py`, by fingerprint |
| Writes more than you can read | The requirements went over their budget while two limits were restated | `check_budgets.py` |
| Reports more than it found | Of 20 major claims, 3 were right only in part | Verifiers told to refute |
| States what it did not check | The plan's draft said two pull requests "were open overnight". Nobody had looked | Rereading before the push. Nothing else |

Two things stand out. Only three of the eight are caught by a check on every change. Four
are caught by a review, which happens when the plan says, and the last by luck. And a reviewer
caught the writer every time the two were *different agents asked different questions*. The
writer reread its own tests many times and found them sound.

So the rule of thumb for a new failure is this order. Make it a check if two files can be
compared. If not, make it a question a reviewer is asked. If not even that, say so under
"What no check holds", and spend your own attention there.

## A reviewer's brief

Look at `tools/review_briefs.md`, cut from the briefs that produced chapter 7's review. Each
line of it answers a way that reviewing agents fail.

```text
Your single question: {one question}.
Do not edit, commit or push anything in the repository.
Report at most six findings, the most serious first, and nothing else.
... with what you saw when you ran it, and say plainly if you did not run it
Do not propose fixes. Do not report style.
If there are fewer than six real ones, report fewer.
```

*One question*, because an agent asked to review a repository writes an essay about it. Four
agents with a question each read the monitor four ways.

*Do not edit*, because a reviewer that can repair what it finds will, and then there is
nothing to verify and a change nobody asked for.

*At most six, and fewer if fewer*, because an agent asked for findings supplies them. A cap
makes it rank, and permission to stop keeps the sixth from being invented.

*Say plainly if you did not run it*, because a claim that was reasoned and a claim that was
reproduced read alike.

*No fixes*, because a fix argues for its finding, and because choosing a fix is often a
decision, which is yours.

The verifier's brief turns the incentive round: refute each claim, and confirm one only by
reproducing it with programs of your own. It is also where the writer adds the strongest
objection it can think of to each claim. A verifier handed a claim and nothing else tends to
return it confirmed.

:::{figure} figures/review.svg
:alt: The work goes to four reviewers with one question each, their claims to verifiers, what survives to one page, and the page to the maintainer.

The example's first review, drawn from the briefs in `tools/review_briefs.md` and the page in
`example/reviews/`. Between the reviewers and you stand the verifiers and a budget of words.
:::

## What you do

Look at your own part last, because it is small on purpose.

You read the brief once, and again when it changes. You answer questions, each with a
recommendation in front of you. You read the page each pull request names, inside its budget.
You read one page per review. You merge. When the plan was written 28 pull requests had
merged, and by the command in the plan the first 27 were open 940 minutes in all.

Nine of those 28 descriptions have a section headed "What to read":

```sh
gh api 'repos/tap/processtap/pulls?state=closed&per_page=100' \
  --jq '[.[] | select(.merged_at and .number <= 28) | select(.body | test("What to read"))] | length'
```

The other nineteen made you find out for yourself. That heading costs the writer a minute.
The brief demands it now, and every description since has had it. It should have from the
first pull request.

## What no check holds

- **That only you can merge.** The main branch of this repository is not protected. The
  hosting service says so: `gh api repos/tap/processtap/branches/main --jq .protected` prints
  `false`. Every claim in this book that a merge records your decision rests on a setting
  that is off. Turn it on before the first agent has a token.
- **That the agent asked.** A decision made in passing looks like any other line of a diff.
  The fingerprint guards accepted requirements and nothing else.
- **That the brief was followed.** Nothing compares a session with `CLAUDE.md`.
- **That reviewers and writer fail differently.** Here they are the same model given
  different questions. What all of them miss, none of them reports.
- **Next year's agent.** A brief tuned to one model's habits may not fit the next. The checks
  do not care who wrote the text, which is the reason to put a rule in a check when you can.

## What an assessor looks for

Automotive SPICE 4.0 does not mention agents. An assessor will map them onto what it does
mention, and three practices carry the weight.

| Practice | What it asks | What you show |
|---|---|---|
| GP 2.1.6 | The involved parties, their responsibilities, and how they communicate | Section 2 of the plan; pull requests and decision entries as the evidence of communication |
| GP 2.1.3, 2.1.4 | Responsibilities and authorities; that those performing the process are qualified | The "does not" column; for the maintainer, section 4 of the plan |
| SUP.1.BP1 | Quality assurance "performed independently and objectively without conflicts of interest" | You, reading a page that agents made possible |

Three remarks keep this honest.

On qualification, the standard speaks of individuals, and its note offers training, mentoring
and coaching. None of that describes an agent. What this book offers in its place is that the
writer's output is held by checks, the reviewers' by verifiers, and all of it by you. That is
an argument about the work and not about the worker, and an assessor may not accept the
substitution. Ask yours before the assessment and not during it.

On independence, do not present agents reviewing agents as quality assurance. Chapter 7 said
it and the table above shows why: the reviewer and the writer are one model. They are how the
independent party gets through the work.

On authority, the evidence that an agent cannot merge is the branch's protection and the
service's log of who merged. Until the first is on, the second proves less than it seems.

The next chapter is the catenae case: what it cost to bring this method to code that already
existed.
