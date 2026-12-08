# UI spec: fairest Rashomon model, cost under re-estimation

## Audience and job

A fairness researcher who knows model multiplicity reads the first screen and learns the question, what the paper showed on German Credit and our measured result with its denominator. Below that they open one re-estimate seed, read its evidence, compare it with another seed and export a record that the bundled checker accepts.

## Direction

- Product: a reading of one paper on fair models inside a Rashomon set, plus one measured extension on German Credit.
- Character: careful, ledger-like, a little stern.
- World: a credit officer's loan file. Buff paper, ruled lines, a red approval stamp, typed figures.
- Moment: the seed ledger chart, where each of 17 re-estimates is a ruled row with two marks on a cost-ratio rule.
- Signature: the stamp rule. A short vermilion bar marks the fairest model wherever it appears (chart mark, selected row, legend). Uniform samples are always graphite.

## Type pairing

Cochin for headings (a book face that fits a typed loan file), Avenir Next for text and labels, Menlo for figures with tabular numerals. Weights 400 and 500 only. Sentence case everywhere.

## Palette and contrast

Neutrals are a warm paper ramp; the accent is vermilion #e5481c, used for the fairest model's marks and the selected seed only. Text in the accent uses a darker ink #a8330f so it passes 4.5 to 1 on paper. Full pairs with roles are in palette.json and pass `prt contrast`. Dark scheme: ink ramp #1b1915 surface, paper text, accent lightened to #f07a52.

## Spacing

4px grid. Page edge 24 (mobile) to 32. Sections 48 apart, items inside a section 12 to 16. Chart rows share one height (28) and one gap.

## Layout archetype

Loan-file split: the first screen holds the question and the paper's result on the left, our measured result and the control on the right, with one saved example seed and one action (open the seed ledger). Below sit the measured chart, the application, then disclosures for the paper's method, reproduction, extension, methods and limits, evidence, and sources and licences. At 200% and 250% text everything stacks in reading order.

## Signature visualisation

Seed ledger: 17 rows (seed 1 to 17). Each row is a rule from cost ratio 0.8 to 2.2 (the largest saved ratio is just above 2); a graphite ring marks the uniform samples' ratio and a vermilion bar marks the fairest model's ratio, joined by a hairline. A dashed vertical line marks ratio 1 (cost equals budget). Values come from data.json, projected from the validated summary rows.

## Control states

Buttons: rest (paper surface, hairline), hover (one surface step darker), focus (3px outline in text colour), pressed (surface two steps darker), disabled (muted text). The chart is a static image; two native selects (44px) choose the inspected and compared seeds, and the chart highlights both.

## Motion

One user-started playback walks the ledger seed by seed (17 steps, 600 ms each), pausable, stops on hidden tabs, skipped under reduced motion (the play and pause buttons are hidden and the chosen seed stays shown). No load animation.

## Copy tone

Plain sentences with denominators, no exclamation marks, no hype. Labels end without a period. Every claim sits under a heading that names its own setting (German Credit, epsilon 0.004, 17 re-estimates).

## Numbers

Static page text uses only claims.json display_values. Per-seed values in the application are read from data.json, which build/project_data.py writes from the validated results/extension-1/summary.json rows, and build/check_projection.py compares back.

## References used

1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): removed gradients, glows, uppercase tracked labels; one accent, three text roles.
2. The paper's Figure 1 (disparity against epsilon, optimal against uniform): informed the two-series convention, fairest model against uniform samples.
3. Printed loan ledgers and credit file stamps: informed the buff paper ramp, ruled rows and the vermilion stamp rule.
4. Tufte's dot-dash paired charts: informed the paired marks on a shared rule with a reference line at 1.
