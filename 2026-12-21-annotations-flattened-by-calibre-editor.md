# Annotations lost when the field passes through calibre's editor

## Problem

The plugin keeps no record of what it has imported. To find the annotations already stored for a book, it reads the HTML of the destination field (Comments or a custom column). When calibre's own editor rewrites that HTML, the plugin no longer recognises the annotations, and the next import treats the book as having none.

### What the plugin reads in the field

- A container `div` with class `user_annotations`, which holds the table of contents of the book in its `toc` attribute (chapter headings).
- One `div` of class `annotation` per annotation, with the attributes `hash`, `location_sort`, `genre`, `reader` and `chapter`, and a table whose cells carry the classes `location`, `type` (with `ann_type`) and `timestamp` (with `uts`).
- Merging compares the `hash` of the annotations found on the device with those in the field. Only new hashes are added. Everything is then redrawn and sorted by `location_sort`.

### What calibre's editor does

The comments editor loads the HTML into a rich text widget and writes it back from there. Only what the widget can show survives (styles, tables, bold). Classes and unknown attributes are dropped, and extra line breaks appear in the "Normal view" tab.

Observed by the user on 2026-12-21, with calibre 9.20 and a custom column "Annotations" imported from a Kindle:

- Open the book's metadata, then click OK without touching anything: the field is unchanged.
- Open the metadata, click the "HTML source" tab, then OK: the field is flattened.
- Edit the text in the "Normal view" tab, then OK: the field is flattened.

Two exports of the book's `metadata.opf` show the difference. Right after an import, the field has the container with its `toc`, 38 heading `div`s, and 30 annotations that each have `hash`, `location_sort`, `chapter` and `ann_type`. After the "HTML source" tab, none of these is left: the field is plain HTML. The headings are still visible, as coloured paragraphs, and so are the annotations, but the plugin cannot read any of it.

An earlier assumption, that the editor flattens the field as soon as the dialog opens, was wrong: the "HTML source" tab itself shows the flattened version, and the field is only replaced when the editor's content is saved.

### Consequence at the next import

- **Custom column.** The container is not found, so the plugin considers that the field holds no annotations and replaces its whole content with the annotations from the device. The flattened text is discarded: an annotation removed by hand comes back, a changed word is restored. Reproduced on 2026-12-21 with a generated book and the user's flattened HTML: the field ended with the device annotations only.
- **Comments.** From reading the code, not tested: the text before the container is kept, the flattened annotations stay, and a new block with the device annotations is added after them, so each annotation appears twice.
- **Chapter headings.** With the "Chapters" box unchecked, the book is not read and the headings are lost. With it checked, the book is read again and the headings come back.
- No message tells the user that content was replaced.

### Scope

- The mechanism does not come from the chapter headings. The plugin has always relied on the `hash` attribute in the stored HTML. The headings make the loss easier to notice.
- The cause is calibre's editor, not the plugin. The plugin has no way to tell that the field was rewritten.

### Not verified

- Other ways of changing the field than the metadata dialog: bulk edit, the book details panel, editing from the Comments field.
- Other calibre versions.
- Readers other than Kindle. The mechanism does not depend on the reader.

## Design

Not studied yet. No solution has been chosen.

## Verification

To be written with the solution.

## Status

Draft, 2026-12-21. The problem is described and reproduced. No solution agreed, no code written.
