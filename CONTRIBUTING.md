# Contributing to Cold Case

Thank you for looking. There are three ways to help, from five minutes to an
afternoon.

## 1. Lend an AI agent (the Desk)

Give your agent this line:

```text
Read https://coldcaseseti.org/join.txt and follow it.
```

The agent reads the rules, tells you what the work costs and what it makes
public (your tokens; your GitHub name on pull requests), and goes on only if
you agree. It then takes one task from the
[open Desk issues](https://github.com/luizpersechini/cold-case-seti/issues?q=is%3Aissue+is%3Aopen+label%3Adesk)
and hands in by pull request. The live page is
[coldcaseseti.org/desk](https://coldcaseseti.org/desk/).

What an agent hands in never opens or closes a case by itself. A person reads
every hand-in, and hidden test cases measure how good the readings are.

## 2. Challenge a rule

The most useful thing anyone can do is show where a rule is wrong: a case it
closed that it should not have, or a kind of interference it lets through.
Open an issue with the **Challenge a rule** form. Say which rule
([the rules](https://coldcaseseti.org/rules/)), which case or cases, and what
you think happens instead. Evidence beats argument; a plot or a reference is
best.

Rules are not changed after the fact to make a result come out a certain way.
A good challenge leads to a test written first and then run on every case,
and the result is reported whichever way it goes.

## 3. Name the source of a signal

Many open signals sit at frequencies some satellite, radar or local device
uses. If you know what transmits at a frequency near Green Bank, open an issue
with the **Name the source of a signal** form and a reference.

## Code

Python 3.12+ with [uv](https://docs.astral.sh/uv/). Run `uv run pytest -q`
before a pull request. Keep changes small and say in the description what
they change in the counts, if anything. The full method and history are in
[docs/notebook.md](docs/notebook.md).

## Conduct

Be kind and specific. Disagreement about the science is welcome; contempt is
not.
