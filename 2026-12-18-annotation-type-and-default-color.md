# Annotation type in the info line, and a default highlight colour

## Problem

- The line above each annotation shows only the location and the date. The type (Highlight, Note, Bookmark) is not visible.
- Every annotation from Kindle, Tolino and Kobo has a grey background on that line. The readers have no colour information and invent `'Gray'` (`Kindle.py` twice, `Tolino.py`, `KoboTouch.py`), which `COLOR_MAP` renders as `LightGray`. The user cannot change it.
- `annotations_db.py` falls back to lowercase `'gray'` when the colour is missing from the stored HTML. That key is not in `COLOR_MAP`, so such annotations render transparent instead of grey.

## Design

### Type cell

- The line becomes a three-cell table: location (left), type (middle), date (right). The type is a separate `<td class="type">`.
- The label is "Highlight", "Note" or "Bookmark", wrapped in `_()`.
- The type is stored in a new `ann_type` field (`Highlight`, `Note` or `Bookmark`, as an `ann_type` attribute of the cell, so that the translated label is not what is stored): in `Annotation.all_fields`, in the `annotations.db` tables (`annotations` and the cached table, column added when missing), and in the HTML as the content of `td.type`. Reading the HTML back (merging, re-rendering, moving to another field) reads `td.type`, so the type survives.
- Sources: Kindle `anno.kind` and the parser's `ann_type`; Kobo `kobo_annotation_type()`; Tolino as Kindle. Readers that give no type leave the cell empty.
- A Kindle highlight and its note are two entries, so each shows its own type. A Kobo or Tolino note keeps its highlighted text and is shown as Note.
- Annotations already in the field have no `td.type`: their cell stays empty until they are fetched again. Nothing is guessed from the content.
- The cell uses the same style as the location. The Timestamp style in the Appearance dialog already covers the table.

### Default highlight colour

- New setting "Default highlight colour" in the Appearance dialog, saved in `annotations.json` as `appearance_default_color`. It starts at `LightGray`, so nothing changes until the user picks another colour.
- A colour picker (hex value), with a button to restore the default.
- Readers that have no colour information (Kindle, Tolino, Kobo, and the others that hardcode `'Gray'`) report the colour `'Unspecified'` instead of `'Gray'`. When the colour is `'Unspecified'`, `to_HTML()` uses the setting for the background, with black text. `None` is not used, because readers such as PocketBook already report `None` for an unknown colour and render it transparent; that does not change.
- Colours that a reader really reports (Blue, Green, Yellow, ...) are unchanged. Boox's `'Gray'`, which comes from the device, is also unchanged.
- The setting is read at each rendering, so no restart is needed. It applies to annotations rendered from now on; existing ones change when they are re-rendered.
- The fallback in `annotations_db.py` becomes `'Unspecified'`, which fixes the lowercase `'gray'` bug.

### Limits

- Annotations already imported keep the grey they were written with, until re-rendered, since the stored HTML contains the colour as the `table[color]` attribute. `'Unspecified'` is stored in the `color` attribute of the table, to be rendered with the setting.
- Existing grey ones (`color="Gray"`) cannot be told apart from a real Gray, so they follow the setting only after being fetched again.

### Alternatives set aside

- Making every colour of `COLOR_MAP` configurable: not needed, the complaint is the default.
- Changing only `COLOR_MAP['Gray']`: it would also recolour a real Gray from a device.
- A checkbox to hide the type: not asked for.
- Guessing the type of old annotations from their content: wrong for Kindle notes stored as separate entries.

### Scope

Code branch `feature/type-and-default-color`, stacked on `feature/annotation-types` (from `upstream/v1.17.18`): the type shown is taken from the `kind` of Kindle and Tolino entries and from `kobo_annotation_type()` for Kobo, which that branch adds. It can only be merged after it. New strings wrapped in `_()`; translation files not regenerated. The two changes can go in separate commits.

## Verification

In calibre, with a Kindle (and a Tolino or Kobo if available):

- with the default settings, the colour is unchanged and the type cell is filled;
- change the colour, import again: the lines of new annotations use it, real colours are unchanged;
- merge a fetch into a field holding old annotations: old ones keep their empty type cell and nothing is duplicated;
- move annotations to another field and re-render: type and colour are kept;
- the table still parses back (`td.timestamp`, `td.location`) after the added cell.

## Status

Agreed on 2026-12-18. Implemented on `feature/type-and-default-color`, not yet tested in calibre.
