# Do Agade and the Tigris share a numbered transliteration line in the pinned excerpt?

We tested a strict claim about *The Curse of Agade*: does any single line in the first 99 lines directly name both the city of Agade and the Tigris River together? Zero of the 99 lines contain both names (9 name Agade, 1 names the Tigris, and they never overlap). The verification script cleanly confirms this negative result, writes `diagnostic.json` and `cooccurrence-check.svg`, exits `0`, and records `claimedState: "ruled_out"`, ruling out a naive same-line link in this excerpt and keeping the search grounded in what the ancient text actually says.

## Technical test and diagnostic

The hypothesis requires at least one numbered Sumerian line containing both `a-ga-de3{ki}` and `{i7}idigna`, with hyphenated suffixes allowed. This child independently tokenizes the same pinned CDLI record as its parent, so the test also covers lines the parent omitted from its output.

Zero of 99 numbered lines meet the criterion. The replay cleanly confirms the negative result (`"criterion_met": false`, `"outcome": "ruled_out"`), writes the observed count, denominator, threshold and matching line labels to `diagnostic.json` alongside a summary graphic in `cooccurrence-check.svg`, exits `0`, and records `claimedState: "ruled_out"` in `entry.yaml` (reserving non-zero exit codes strictly for invalid inputs or replay errors).

This tests explicit co-occurrence within one editorial line. The poem can connect places across adjacent lines or through pronouns and comparisons. No candidate site is ruled out. To check independently, collate the parent's line labels for the two spellings and take their intersection. The result applies to the pinned excerpt ending at line 96. [CDLI P469679](https://cdli.earth/artifacts/469679)
