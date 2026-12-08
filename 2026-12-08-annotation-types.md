# Choosing which annotation types are imported

## Problem

Every highlight, note and bookmark found on a device is imported. The user cannot leave a type out.

## Design

### Behaviour

- Three types: Highlight, Note, Bookmark. Each can be imported or not. All are imported by default, so nothing changes until one is unticked.
- At least one type stays ticked.
- The choice applies to Kindle, Tolino and Kobo. Other readers are unchanged.
- An import never removes annotations already in the field, whatever the current choice.

### Type of an entry

| Reader | Highlight | Note | Bookmark |
|---|---|---|---|
| Kindle, Tolino | recognised by the parser from its wording | same | same |
| Kobo | highlighted text, no note | has a note | neither text nor note |

A Kobo or Tolino note keeps its highlighted text and follows the Note choice only. Removing just the note would change the annotation hash, and the next import would duplicate the highlight.

On Kindle, a highlight and the note attached to it are two entries, each following its own type.

### Settings

Three checkboxes, "Highlights", "Notes" and "Bookmarks", under an "Import" label in the "Annotation options" group of the plugin customization. When only one is ticked, it is disabled, so that it cannot be unticked.

They are saved in `annotations.json` as `annotation_types_import`, with all types ticked when the setting is absent. The generic `save_state()` / `restore_state()` handling is not used for them, as it does not give an absent checkbox the ticked state. The setting is read at each fetch, so no restart is needed.

### Filtering

- Done while fetching, before an entry is written to `annotations.db`. The preview and the counts therefore show only what will be imported, and a book with nothing left is not listed.
- Kindle and Tolino give entries with the same time a one-second offset. The offset is applied before filtering, so that it does not depend on the choice.
- Re-rendering and moving to another field do not filter.
- Merging is not changed: it already keeps the annotations stored in the field.
- The parsers are not changed.

### Limits

Unticking a type does not remove annotations of that type already imported. The field does not record the type.

### Alternatives set aside

- Additional wordings and languages for the Kindle and Tolino parsers: a separate feature, see `2026-12-08-additional-wordings.md`.
- User-defined types with their own checkbox: the need is to teach new wordings and languages.
- A separate "Annotation types" dialog: not needed for three checkboxes.
- Filtering when writing to the library: the preview and counts would not match what is imported.

### Scope

Code branch `feature/annotation-types`, from `upstream/v1.17.18`. New strings are wrapped in `_()`; translation files are not regenerated.

## Verification

In calibre, on the devices available among Kindle, Tolino and Kobo:

- with the default settings, an import gives the same result as before;
- untick each type in turn and check the preview and counts;
- import everything, untick Note, import again: the notes stay and nothing is duplicated;
- the last ticked box cannot be unticked, and the choice is still there after reopening the customization.

## Status

Agreed on 2026-12-08. Implemented on `feature/annotation-types`. Tested on a Kindle by the user, all good; not tried on a Tolino or Kobo device.
