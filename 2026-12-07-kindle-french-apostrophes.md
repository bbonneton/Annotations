# Kindle: accept all apostrophes before the French location

## Problem

French clippings can write the location as "à l'emplacement 12-12". Commit `5ff5351` (branch `fix/kindle-french-location`) reads it only when the apostrophe is U+02BC (`ʼ`). With U+2019 (`’`) or the ASCII `'`, no location is found.

We have not seen a Kindle file using U+2019 or ASCII `'`: handling them is a precaution.

## Design

In `readers/ParseKindleMyClippingsTxt.py`, replace the two `'fr'` entries of `_LOCATION_REGEX` with one:

```python
'fr': (r"[\s'’ʼ]Emplacement\s*%s",),
```

Matching is already case-insensitive, so `emplacement` is covered. This also removes the unneeded backslash before `ʼ`.

In the built-in tests, restore the original `Emplacement 12-12` record that `5ff5351` rewrote, and add one record for each of the three apostrophes.

Set aside: one regex entry per apostrophe, which repeats the same pattern.

## Verification

Run `python -B readers/ParseKindleMyClippingsTxt.py` and expect `OK`. The tests only run to the end with the changes from branch `fix/kindle-parser-tests`, so that branch has to be merged first, or applied temporarily.

## Status

Draft, not yet agreed. No code written.

Target branch: add to `fix/kindle-french-location` while its pull request is not merged, otherwise a new branch from the pull request target (`v1.17.18` as of 2026-12-07).
