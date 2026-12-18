<!-- Copyright 2026 Timothy Place -->

# The briefs of a review

What a reviewing agent and a verifying agent are told, cut from the briefs that produced
`example/reviews/2026-12-17.md`. Fill the braces. Chapter 9 of the book says why each line is
there.

## A reviewer

> You are one reviewer in an adversarial review of {the work, its repository and commit}. Read
> `CLAUDE.md` first. Do not edit, commit or push anything in the repository. To experiment, copy
> files into {a directory of your own} and work there.
>
> Your single question: **{one question}**. {Where to read: the two work products the question
> compares, and the command that lists what claims what.} {What to look for: four or five kinds
> of defect, each concrete.} You may prove a finding by seeding a defect in your copy and
> showing that every check still passes.
>
> Report at most six findings, the most serious first, and nothing else. For each: the claim in
> one sentence; the identifier and the file and line; the evidence, quoted; the command or the
> seeded change that reproduces it, with what you saw when you ran it, and say plainly if you
> did not run it; and its severity, major ({what major means here}) or minor. Do not propose
> fixes. Do not report style. If there are fewer than six real ones, report fewer. Say in one
> line what you judged sound.

The four questions asked of the monitor, one agent each:

1. Does each test really hold what its requirement says?
2. Does the code do what each design says, and print its numbers for the design's reasons?
3. Is the model the code: its parts, ports, connections, messages and satisfy lines?
4. Can each check pass when it should fail?

## A verifier

> Reviewers made the claims below about {the work}. Try to refute each, and confirm one only if
> you reproduce it yourself. Do not edit, commit or push anything in the repository. Work only
> in {a clone of your own}. Write your own programs and seeds; do not use the reviewers' files.
>
> {The major claims, numbered, each with its figures and with the strongest objection to it
> that you can think of.}
>
> For each claim reply with exactly: its number; a verdict, CONFIRMED, PARTLY (say which part)
> or REFUTED; what you ran or read, with the numbers you got yourself; and one sentence on
> anything the reviewer overstated. Do not propose fixes.

## The page

The page the maintainer reads is written from the verifiers' replies, not the reviewers'
reports: what was reproduced, the choices with options and a recommendation, and at its end
what closed each finding. Its budget is in `budgets.toml`.
