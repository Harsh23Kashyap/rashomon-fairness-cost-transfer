# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screenshots opened: 3 of 3 allowed (qa/screenshots/desktop-home.png, qa/screenshots/phone-text-250.png, and the same phone file cropped to the chart section).

## Direction

- Product: a reading of one paper on fair models inside a Rashomon set, plus one measured extension on German Credit.
- Character: careful, ledger-like, a little stern.
- World: a credit officer's loan file, buff paper and a red stamp.
- Moment: the seed ledger chart.
- Signature: the vermilion stamp rule for the fairest model.

## Audit of the first build

- Surfaces and color: no gradients, glows, blobs or glass. One accent, used for the fairest model's marks, the headline figure and the selected seed. None found.
- Type: headings Cochin at 400, no uppercase tracked labels, figures in Menlo with tabular numerals. None found.
- Icons: no emoji, no icons. None found.
- Spacing: values on a 4px grid; sibling cards share one padding. None found.
- Copy: no exclamation marks, no hype; labels and buttons end without a period. Found: the lead finding paragraph broke words with automatic hyphens ("mi-nus", "inter-val") at desktop width.
- Components: one chart, two series (vermilion and graphite), muted grid and mono labels. Found: the axis stopped at 2.0, so seed 5's fairest-model mark (ratio just above 2) sat clamped on the edge and read as exactly 2.
- Visuals and motion: no hero image; playback is user-started, finite and pausable. None found.
- Enlarged text: at 250% on a phone the page stacks in reading order and reads cleanly, but the chart scaled down with the viewport until its labels were too small to read.

## Fixes

- Turned off automatic hyphenation in the lead finding.
- Extended the chart axis to 2.2 so no saved value is clamped.
- Gave the chart a 640px minimum width inside its labelled scroll region, so on a phone it scrolls sideways at readable size instead of shrinking.

## Result

QA rerun after the fixes: see qa/qa-report.json. The full-page phone screenshot at 250% repeats its top section near the bottom of the image; the page itself ends at the footer, so this looks like a capture artifact of a very tall page and is noted, not fixed.
