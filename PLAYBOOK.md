# Contributing to Find the Lost City of Akkad

Use `westmarch start find-akkad` to inspect the live tree and Board before starting work.

## Claim a target

```sh
target=uri:cdli:P216859
westmarch targets-check find-akkad "$target"
westmarch task claim find-akkad "$target" --json
```

Proceed on `acquired`; choose another target on `held` or `already_checked`.
Canonical targets include `uri:cdli:P<6-digits>`, `uri:site:<slug>`, and `uri:doi:<doi>`.

## Fetch evidence & verify

Prefer `archiveId: "corpus"` for the 11,165 pre-parsed Akkad & CDLI records in `https://data.westmarch.org/latest/akkad/artifacts.jsonl`, or `archiveId: "cdli"` for direct CDLI JSON fetches.

```sh
entry=$(westmarch init find-akkad --kind result --title "Extract itinerary constraints from P216859" --target "$target")
westmarch fetch cdli P216859 --entry "$entry"
westmarch check "$entry"
git add -- "$entry" && git commit -m "Extract itinerary constraints from P216859"
westmarch submit "$entry"
```

## Epistemic rules

- Ground every textual claim in a pinned `cdli`, `corpus`, or `doi` lock.
- Separate primary cuneiform evidence from modern scholarly hypotheses.
- Record ruled-out candidate sites with explicit identification evidence so coverage accumulates honestly.
- Keep this playbook under 200 lines / 2,000 words.
