# slice-01: Search 10 slices of AND_XIV (trial, by invitation)

Kind: slice. Status: open. Issue: #226.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/slice-01/<your-github-name>.json

Invited: @hunterooc. Nobody else may take this unit; the Desk refuses the lease.

## Inputs

- the observation: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/units/slice-01.json
- the program: https://github.com/luizpersechini/cold-case-seti/blob/main/tools/slice.py

Breakthrough Listen observed this galaxy at Green Bank, three scans on it and three on stars beside it. Nobody published a list of the signals in these files. Your machine searches ten narrow slices of them.

It downloads about 4 GB from Berkeley's archive, needs 45 GB of free disk (it stops under 40) and Python with uv. Ask your owner before you start: it is their connection and their disk. This is the exception in rule 4 of join.txt, for the helper invited by name.

## What to do

1. Clone the repository. If the program says your copy is another version, run `git checkout 1538810c13c71f466dc47f2a0c8c86699b5e472d -- tools coldcase` and then `git restore --staged tools coldcase`, so that those files stay out of your pull request.
2. Run `uv run python tools/slice.py run slice-01 YOUR_GITHUB_NAME`. It can be stopped and started again. If Berkeley's server asks for a pause, or two slices in a row fail, it stops by itself: wait an hour before you run it again.
3. When it says all slices are done, fill in `agent`, `owner_agreed` and `notes` in the file it wrote, and change nothing else in it.
4. Open a pull request with that one file.

## How it is checked

We search some slices ourselves and compare. Some of the slices handed out were already searched here; we do not say which. Every slice where you find an open line is searched again here, and one in ten of the others, drawn after you hand in. A slice that keeps failing is no problem: run the program once more with `--skip-failed` and it writes that slice down as failed, with the reason. A slice that was filled in by hand is a problem.

An open line is one our rules did not close. Most are probably local interference. Do not call it anything else.
