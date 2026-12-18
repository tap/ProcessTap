<!-- Copyright 2026 Timothy Place -->

# Appendix B: the tools, their versions and what to do without one

The method leans on three tools from outside and on nothing else that is unusual. Each is
pinned, because a check that changes its mind when a tool updates is not a check. This
appendix says what is pinned, where, and what you lose if you must do without it.

## What is pinned, and where

| Tool | Version | Pinned in | Used for |
|---|---|---|---|
| StrictDoc | 0.33.0, with every package it needs | `tools/strictdoc/requirements.txt` | Parsing the requirements against their grammar; the pages it renders |
| OpenSysML | 0.13.0, by the SHA-256 of its release archive | `tools/fetch_opensysml.sh` | Validating the model and exporting it for `tools/check_model.py` |
| MyST (`mystmd`) | 1.15.0, with every package it needs | `book/package.json`, `book/package-lock.json` | Building the book |
| The workflow's checkout action | By commit | `.github/workflows/gates.yml` | CI |

Read the versions back from the files, not from this page:

```sh
grep -i '^strictdoc==' tools/strictdoc/requirements.txt
grep '^url=' tools/fetch_opensysml.sh
grep mystmd book/package.json
```

The rest is ordinary and not pinned beyond CI's image, `ubuntu-24.04`: Python 3.11 or later,
since the tools read TOML with the standard library; CMake 3.20 or later; a C++17 compiler
with the thread sanitizer; `nm`; and git.

The checks themselves are Python's standard library, one file each, and have no version but
the commit you copied them at. A baseline records that commit's hash of `tools/`.

## Without StrictDoc

You lose the least. Only one step of CI runs it: the export that proves the requirements
parse. The trace, the model check and the decisions check read the `.sdoc` files themselves,
as text. So if StrictDoc is unavailable, or changes its format, delete that step. What goes
with it is the grammar's enforcement, so a misspelt field name is no longer refused, and the
rendered pages.

The reverse matters more. If you already keep requirements in another tool, the checks need
three things of each requirement: an identifier, a status, and the text of its kind, WHEN and
THEN. `check_trace.py`, `check_model.py` and `check_decisions.py` each read them in a short
function near the top, and that function is what you replace.

## Without OpenSysML

You lose the model check, whole. `tools/check_model.py` reads the validator's export and not
the model's text, so without the validator it stops and says so:

```text
check_model: no validator; give --opensysml or set PROCESSTAP_OPENSYSML
```

That was chosen deliberately: the check holds what a conforming tool understands the model to
say, and not what a regular expression guesses. The price is a dependency on a young tool.
Three things are worth knowing about it.

- The script fetches a binary for Linux on x86-64 only. On another platform you build it or
  run the check in CI alone.
- Catenae's pilot measured a second tool as a fallback, the pilot implementation published alongside
  the standard. It worked, at 43 seconds a run. This repository has not run it.
- Catenae's reviewers pointed out that the two checks which find the most, ownership of every
  file and includes against dependencies, need no modelling language at all. A table of parts,
  paths and dependencies would hold them. Nobody has built that here either. It is the
  fallback to build if the validator goes away, and you would lose the diagrams, the ports
  and messages, and a format an assessor recognises.

## Without MyST

You lose the built book and nothing of the method. The chapters are Markdown that reads as
it stands. The check has a mode for this:

```sh
python3 tools/check_book.py --no-build     # the table of contents and the links only
```

The designs do not need MyST at all. `tools/check_design.py` runs their cells itself.

## When a pin moves

Move one pin in a pull request of its own, and let the checks say what changed. Two cases
deserve care. A new validator may read the model differently, and then a failure of
`check_model.py` is about the tool and not about your architecture. And a new StrictDoc may
change the file format, which the three checks above read as text.

Tool qualification, in the sense a functional safety standard means it, is outside this book.
