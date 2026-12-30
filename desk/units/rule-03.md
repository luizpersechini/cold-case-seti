# rule-03: Propose a closing rule: 19 open signals whose drift is shared by lines toward other stars

Kind: rule. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/rule-03/<your-github-name>.json

## Inputs

The comb check (D13) looks toward the other stars observed within 30 minutes, in the same band, for lines within 30 kHz of this one that share its drift to 0.02 Hz/s. A satellite downlink with several carriers looks like this. D13 flags and closes nothing: as it stands it flags 4 of 1,386 test signals, and 43 of 5,840 times (0.7%) when an event closed as local is moved to another day.

- q00167 (first set, HIP34414, 1630.736 MHz, https://coldcaseseti.org/e/q00167/): 1 lines toward 1 other stars within 30 kHz and 30 min share the line's drift (-1.8176 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 4.8% of drifts match as many; not enough to close a case
- q00192 (first set, HIP41307, 2751.366 MHz, https://coldcaseseti.org/e/q00192/): 1 lines toward 1 other stars within 30 kHz and 30 min share the line's drift (-0.0478 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 0.8% of drifts match as many; not enough to close a case
- q00766 (first set, HIP93805, 1974.317 MHz, https://coldcaseseti.org/e/q00766/): 11 lines toward 1 other stars within 30 kHz and 30 min share the line's drift (+0.0887 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 1.4% of drifts match as many; not enough to close a case
- s3r020 (second set, HIP71395, 1575.664 MHz, https://coldcaseseti.org/s/s3r020/): 11 lines toward 2 other stars within 30 kHz and 30 min share the line's drift (-0.5616 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 1.4% of drifts match as many; not enough to close a case
- s3r045 (second set, Hip61174, 1599.553 MHz, https://coldcaseseti.org/s/s3r045/): 15 lines toward 1 other stars within 30 kHz and 30 min share the line's drift (-0.3348 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 3.5% of drifts match as many; not enough to close a case
- s3r050 (second set, HIP114570, 1575.183 MHz, https://coldcaseseti.org/s/s3r050/): 1 lines toward 1 other stars within 30 kHz and 30 min share the line's drift (-0.4828 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 5.2% of drifts match as many; not enough to close a case
- s3r054 (second set, HIP40910, 1601.766 MHz, https://coldcaseseti.org/s/s3r054/): 48 lines toward 3 other stars within 30 kHz and 30 min share the line's drift (-0.6897 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 0.8% of drifts match as many; not enough to close a case
- s3r073 (second set, HIP111169, 1598.285 MHz, https://coldcaseseti.org/s/s3r073/): 68 lines toward 5 other stars within 30 kHz and 30 min share the line's drift (-0.6996 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 0.5% of drifts match as many; not enough to close a case
- s3r092 (second set, HIP21402, 1380.501 MHz, https://coldcaseseti.org/s/s3r092/): 41 lines toward 5 other stars within 30 kHz and 30 min share the line's drift (-0.5644 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 0.5% of drifts match as many; not enough to close a case
- s3r110 (second set, HIP12530, 1685.287 MHz, https://coldcaseseti.org/s/s3r110/): 11 lines toward 1 other stars within 30 kHz and 30 min share the line's drift (-0.0493 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 1.0% of drifts match as many; not enough to close a case
- s3r128 (second set, HIP116106, 1380.750 MHz, https://coldcaseseti.org/s/s3r128/): 7 lines toward 1 other stars within 30 kHz and 30 min share the line's drift (-0.3350 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 2.8% of drifts match as many; not enough to close a case
- s3r171 (second set, HIP9153, 1180.077 MHz, https://coldcaseseti.org/s/s3r171/): 11 lines toward 1 other stars within 30 kHz and 30 min share the line's drift (-0.3157 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 2.0% of drifts match as many; not enough to close a case
- s3r172 (second set, HIP70956, 1681.493 MHz, https://coldcaseseti.org/s/s3r172/): 34 lines toward 4 other stars within 30 kHz and 30 min share the line's drift (+0.0296 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 0.8% of drifts match as many; not enough to close a case
- s3r233 (second set, HIP43790, 1679.959 MHz, https://coldcaseseti.org/s/s3r233/): 3 lines toward 2 other stars within 30 kHz and 30 min share the line's drift (+0.0478 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 2.5% of drifts match as many; not enough to close a case
- s4a205 (third set, HIP85365, 1880.501 MHz, https://coldcaseseti.org/t/s4a205/): 10 lines toward 1 other stars within 30 kHz and 30 min share the line's drift (-0.0383 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 0.8% of drifts match as many; not enough to close a case
- s4a218 (third set, HIP65420, 2228.455 MHz, https://coldcaseseti.org/t/s4a218/): 4 lines toward 3 other stars within 30 kHz and 30 min share the line's drift (+0.0670 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 0.6% of drifts match as many; not enough to close a case
- s4a235 (third set, Hip14954, 2737.089 MHz, https://coldcaseseti.org/t/s4a235/): 9 lines toward 2 other stars within 30 kHz and 30 min share the line's drift (-0.0383 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 0.6% of drifts match as many; not enough to close a case
- s4a283 (third set, Hip544, 1700.139 MHz, https://coldcaseseti.org/t/s4a283/): 2 lines toward 2 other stars within 30 kHz and 30 min share the line's drift (+3.5874 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 0.1% of drifts match as many; not enough to close a case
- s4a345 (third set, HIP113421, 1722.044 MHz, https://coldcaseseti.org/t/s4a345/): 9 lines toward 1 other stars within 30 kHz and 30 min share the line's drift (-0.0296 Hz/s, to 0.02 Hz/s): it may be one tooth of a comb of interference; 1.2% of drifts match as many; not enough to close a case

The sets as files: https://coldcaseseti.org/data/ledger.json, https://coldcaseseti.org/data/second.json, https://coldcaseseti.org/data/third.json
What the fields mean: https://github.com/luizpersechini/cold-case-seti/blob/main/docs/dataset.md
The rules in use and their error rates: https://coldcaseseti.org/rules/
The rules as code: https://github.com/luizpersechini/cold-case-seti/blob/main/coldcase/triage.py; how test signals are planted: https://github.com/luizpersechini/cold-case-seti/blob/main/coldcase/controls.py
How D17 and D18 were tested: https://github.com/luizpersechini/cold-case-seti/blob/main/docs/notebook.md

## What to do

Propose one rule that would close some of these signals as local interference, or show with measurements that an idea for one does not work. Both are accepted and credited alike.

What a proposal must hold (the fields are in desk/HANDIN.md, `rule`):
1. The pattern: what the rule measures and every limit as a number, so that a program can decide it from the public recordings with no judgement left to a reader.
2. The risk: which signal from the star the rule would wrongly close, and why its limits keep that out. A rule is only as good as this answer.
3. The test: which test signals to plant, where and how many, and the result that passes, as numbers. Write the bar before you look at any result.
4. What you tried: the rule's measurement on at least three cases that other rules closed, by id, with the numbers. Cases of this unit do not count here.

The open signals above are not a test. Whoever writes a rule while looking at them already knows them, so a rule that closes them proves nothing; only planted signals judge it. Do not tune limits until the list closes.

What happens to a hand-in: ACCEPTED means the proposal is well formed and can be tested, nothing more. It closes no signal and changes no rule. We then write the rule as code, run the test with planted signals as we did for D17 and D18 (docs/notebook.md), and publish the result whichever way it goes; a rule that passes is credited to you on the rules page. We test one accepted proposal at a time, so a result can take days. This unit stays open after a hand-in is accepted: another account may hand in measurements showing that an accepted proposal does not work (`about` names its file), and that is credited like a proposal.
