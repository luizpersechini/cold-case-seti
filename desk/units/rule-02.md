# rule-02: Propose a closing rule: 41 open signals with a line off the star that D1 does not count

Kind: rule. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/rule-02/<your-github-name>.json

## Inputs

Rule D1 closes a line that is there off the star too: at the place its drift predicts in an off-star scan, when an unrelated line that close is unlikely (a chance under 0.05). In each signal below a line is at the predicted place off the star, but the band is crowded there: control windows hold lines as strong, or several lines share the drift. The chance of an unrelated line is then too high, and D1 leaves them open.

- q00192 (first set, HIP41307, 2751.366 MHz, https://coldcaseseti.org/e/q00192/): a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 1: S/N 215.1 at +17.3 Hz, where 1 of 46 control windows hold one as strong); chance of an unrelated line that close 0.070
- q00575 (first set, HIP44984, 2244.147 MHz, https://coldcaseseti.org/e/q00575/): a line of S/N 8 or more at the predicted place in 2 of 3 OFF scans (scan 3: S/N 30.9 at -39.5 Hz, where 22 of 46 control windows hold one as strong); chance of an unrelated line that close 0.274
- q00634 (first set, Hip109388, 1530.513 MHz, https://coldcaseseti.org/e/q00634/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 55 more such lines in one of them put the chance of an unrelated line at 1.00
- q00749 (first set, HIP10644, 1929.075 MHz, https://coldcaseseti.org/e/q00749/): a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 1: S/N 9.0 at -15.7 Hz, where 9 of 46 control windows hold one as strong); chance of an unrelated line that close 0.320
- q00766 (first set, HIP93805, 1974.317 MHz, https://coldcaseseti.org/e/q00766/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 13 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r011 (second set, GJ166, 1600.427 MHz, https://coldcaseseti.org/s/s3r011/): a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 1: S/N 50.6 at +57.8 Hz, where 11 of 46 control windows hold one as strong); chance of an unrelated line that close 0.726
- s3r014 (second set, Hip114971, 1599.657 MHz, https://coldcaseseti.org/s/s3r014/): a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 1: S/N 50.3 at +63.6 Hz, where 12 of 46 control windows hold one as strong); chance of an unrelated line that close 0.839
- s3r017 (second set, Hip40875, 1597.910 MHz, https://coldcaseseti.org/s/s3r017/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 17 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r020 (second set, HIP71395, 1575.664 MHz, https://coldcaseseti.org/s/s3r020/): a line of S/N 8 or more at the predicted place in 3 of 3 OFF scans (scan 1: S/N 12.1 at -32.9 Hz, where 9 of 41 control windows hold one as strong); chance of an unrelated line that close 0.081
- s3r028 (second set, HIP33428, 1604.090 MHz, https://coldcaseseti.org/s/s3r028/): a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 1: S/N 45.8 at -33.3 Hz, where 9 of 46 control windows hold one as strong); chance of an unrelated line that close 0.463
- s3r029 (second set, HIP109388, 1381.051 MHz, https://coldcaseseti.org/s/s3r029/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 6 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r038 (second set, HIP75829, 1575.846 MHz, https://coldcaseseti.org/s/s3r038/): a line at the signal's drift within 300 Hz of the predicted place in 2 of 3 OFF scans, but up to 12 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r045 (second set, Hip61174, 1599.553 MHz, https://coldcaseseti.org/s/s3r045/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 15 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r050 (second set, HIP114570, 1575.183 MHz, https://coldcaseseti.org/s/s3r050/): a line at the signal's drift within 300 Hz of the predicted place in 2 of 3 OFF scans, but up to 9 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r054 (second set, HIP40910, 1601.766 MHz, https://coldcaseseti.org/s/s3r054/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 15 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r062 (second set, Hip114971, 1599.731 MHz, https://coldcaseseti.org/s/s3r062/): a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 1: S/N 57.1 at +66.7 Hz, where 10 of 46 control windows hold one as strong); chance of an unrelated line that close 0.714
- s3r066 (second set, HIP114886, 1599.535 MHz, https://coldcaseseti.org/s/s3r066/): a line of S/N 8 or more at the predicted place in 2 of 3 OFF scans (scan 5: S/N 14.5 at -272.8 Hz, where 10 of 12 control windows hold one as strong); chance of an unrelated line that close 1.000
- s3r073 (second set, HIP111169, 1598.285 MHz, https://coldcaseseti.org/s/s3r073/): a line at the signal's drift within 300 Hz of the predicted place in 3 of 3 OFF scans, but up to 13 more such lines in one of them put the chance of an unrelated line at 0.83
- s3r078 (second set, HIP43790, 1547.085 MHz, https://coldcaseseti.org/s/s3r078/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 54 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r080 (second set, HIP75718, 2181.173 MHz, https://coldcaseseti.org/s/s3r080/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 89 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r092 (second set, HIP21402, 1380.501 MHz, https://coldcaseseti.org/s/s3r092/): a line at the signal's drift within 300 Hz of the predicted place in 2 of 3 OFF scans, but up to 6 more such lines in one of them put the chance of an unrelated line at 0.77
- s3r109 (second set, HIP12530, 1181.179 MHz, https://coldcaseseti.org/s/s3r109/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 9 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r110 (second set, HIP12530, 1685.287 MHz, https://coldcaseseti.org/s/s3r110/): a line at the signal's drift within 300 Hz of the predicted place in 3 of 3 OFF scans, but up to 101 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r116 (second set, HIP26624, 2188.393 MHz, https://coldcaseseti.org/s/s3r116/): a line of S/N 8 or more at the predicted place in 3 of 3 OFF scans (scan 5: S/N 79.1 at -17.5 Hz, where 8 of 46 control windows hold one as strong); chance of an unrelated line that close 0.059
- s3r128 (second set, HIP116106, 1380.750 MHz, https://coldcaseseti.org/s/s3r128/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 8 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r133 (second set, HIP109388, 1380.759 MHz, https://coldcaseseti.org/s/s3r133/): a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 3: S/N 106.6 at -52.0 Hz, where 12 of 46 control windows hold one as strong); chance of an unrelated line that close 0.531
- s3r136 (second set, HIP60759, 1681.425 MHz, https://coldcaseseti.org/s/s3r136/): a line at the signal's drift within 300 Hz of the predicted place in 3 of 3 OFF scans, but up to 13 more such lines in one of them put the chance of an unrelated line at 0.83
- s3r166 (second set, HIP74981, 1381.069 MHz, https://coldcaseseti.org/s/s3r166/): a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 5: S/N 10.6 at +3.0 Hz, where 17 of 37 control windows hold one as strong); chance of an unrelated line that close 0.058
- s3r171 (second set, HIP9153, 1180.077 MHz, https://coldcaseseti.org/s/s3r171/): a line at the signal's drift within 300 Hz of the predicted place in 2 of 3 OFF scans, but up to 35 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r172 (second set, HIP70956, 1681.493 MHz, https://coldcaseseti.org/s/s3r172/): a line at the signal's drift within 300 Hz of the predicted place in 2 of 3 OFF scans, but up to 27 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r190 (second set, Gj866, 1182.557 MHz, https://coldcaseseti.org/s/s3r190/): a line at the signal's drift within 300 Hz of the predicted place in 2 of 3 OFF scans, but up to 16 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r218 (second set, HIP51007, 1691.039 MHz, https://coldcaseseti.org/s/s3r218/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 18 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r234 (second set, HIP15411, 1934.993 MHz, https://coldcaseseti.org/s/s3r234/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 6 more such lines in one of them put the chance of an unrelated line at 1.00
- s3r246 (second set, HIP171, 2226.412 MHz, https://coldcaseseti.org/s/s3r246/): a line of S/N 8 or more at the predicted place in 2 of 3 OFF scans (scan 1: S/N 8.1 at -48.4 Hz, where 7 of 46 control windows hold one as strong); chance of an unrelated line that close 0.302
- s4a205 (third set, HIP85365, 1880.501 MHz, https://coldcaseseti.org/t/s4a205/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 40 more such lines in one of them put the chance of an unrelated line at 1.00
- s4a340 (third set, HIP19255, 1926.896 MHz, https://coldcaseseti.org/t/s4a340/): a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 5: S/N 20.0 at +11.5 Hz, where 17 of 46 control windows hold one as strong); chance of an unrelated line that close 0.434
- s4a342 (third set, HIP101027, 1925.269 MHz, https://coldcaseseti.org/t/s4a342/): a line of S/N 8 or more at the predicted place in 3 of 3 OFF scans (scan 5: S/N 8.0 at -4.8 Hz, where 26 of 46 control windows hold one as strong); chance of an unrelated line that close 0.061
- s4a345 (third set, HIP113421, 1722.044 MHz, https://coldcaseseti.org/t/s4a345/): a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 1: S/N 90.1 at -13.1 Hz, where 2 of 46 control windows hold one as strong); chance of an unrelated line that close 0.087
- s4a359 (third set, HIP48477, 2609.526 MHz, https://coldcaseseti.org/t/s4a359/): a line of S/N 8 or more at the predicted place in 1 of 3 OFF scans (scan 1: S/N 43.1 at +329.0 Hz, where 2 of 21 control windows hold one as strong); chance of an unrelated line that close 0.391
- s4a392 (third set, HIP77655, 1927.323 MHz, https://coldcaseseti.org/t/s4a392/): a line at the signal's drift within 300 Hz of the predicted place in 1 of 3 OFF scans, but up to 18 more such lines in one of them put the chance of an unrelated line at 1.00
- s4a395 (third set, HIP25623, 1450.424 MHz, https://coldcaseseti.org/t/s4a395/): a line at the signal's drift within 300 Hz of the predicted place in 2 of 3 OFF scans, but up to 8 more such lines in one of them put the chance of an unrelated line at 1.00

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
