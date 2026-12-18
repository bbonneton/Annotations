# Chapter headings in the annotations field

## Problem

The annotations field does not show which part, chapter or section of the book an annotation comes from. Only KoboTouch gets a chapter title from the device; other readers give a location number, a page or a percentage.

## Design

### Behaviour

On request, per book, the whole table of contents of the book is written in the annotations field and the annotations are placed under their entries, for all readers. Every entry appears, including those without annotations:

```
Part One
  Chapter 1
    annotation
    annotation
    Section 1.1
    Section 1.2
      annotation
  Chapter 2
Part Two
  Chapter 3
    annotation
```

Up to three levels have their own style; deeper levels use the level 3 style.

### Import Annotations dialog

- A "Chapters" column with one checkbox per book, unchecked every time the dialog opens. It is added after the existing columns, so that the saved sort column stays valid.
- A button between "Hide match status" and "Preview", labelled "All book chapters", then "No book chapters" once clicked. It checks or unchecks every "Chapters" box, as "Select all" / "Deselect all" does for the import boxes.
- The choice is passed on with each selected book (`BookStruct.chapters`). It has no effect on a book not selected for import.
- "Preview" shows the annotations without headings: it does not read the book.
- `help/import_annotations.html` describes the column and the button.
- The "Chapters" checkboxes are centered in their cells (added 2026-12-17). The column is the last one and is stretched, so a checkbox against the left edge is far from the middle. An item delegate in `annotated_books.py`, set on this column only, draws the checkbox in the middle, keeps the row background and toggles it on a left click on it or with the space bar. The model does not change. Set aside: `TextAlignmentRole`, which aligns the text and not the checkbox; a `QCheckBox` widget in each cell, lost when the table is sorted or reset; centering the import checkboxes too, not requested.

The book is read when its box is checked, **or when its field already has headings**. In the second case an unchecked box keeps the headings and still places the new annotations. An import never removes headings.

Re-rendering (appearance change, change of destination field) never reads the book.

### Settings, in "Modify appearance"

- Three rows, "Heading level 1", "2" and "3", in the elements table, after Timestamp, Text and Note. Their order is fixed: the move buttons do not apply to them, and other rows cannot move below them.
- Saved `appearance_css` settings that lack these rows get the defaults:
  - level 1: `font-size:large; font-weight:bold; margin:0.5em 0; background-color:#87CEFA; color:black;`
  - level 2: `font-weight:bold; margin:0.5em 0; background-color:#B7E2FC; color:black;`
  - level 3: `font-weight:bold; font-style:italic; margin:0.5em 0; background-color:#E1F2FE; color:black;`
- The default theme (agreed 2026-12-17) is blue, lighter at each level, with black text so that it stays readable in a dark theme. No percentage font sizes: the appearance preview seemed to ignore them. Settings already saved with heading rows keep their CSS; "Reset CSS to default" gives the theme.
- The preview samples get a small table of contents, with one empty chapter.

There is no option here to turn headings on or off.

### Storage and rendering

The field stays the only place where this is stored.

- `div.user_annotations` has a `toc` attribute: a JSON list of `[level, title]`, in book order.
- Each annotation `div` has a `chapter` attribute: its index in that list.
- Both are carried through merging, sorting, re-rendering and moving to another field: `Annotation`, `Annotations`, `AnnotationStruct`, `capture_content()`.
- Headings are `<div class="annotation_heading">` siblings of the annotation `div`s. They are never read back: they are removed and rebuilt from `toc`.
- One function builds the result, used by `Annotations.to_HTML()` and `sort_merged_annotations()`: headings in table-of-contents order, and under each one its annotations sorted by `location_sort`.
- An annotation without `chapter` follows the annotation before it in location order, or comes before the first heading if there is none.
- With the horizontal rule option on, no rule is added where a heading already separates two annotations.
- Chapters do not enter the annotation hash, so merging and duplicate detection are unchanged.
- Fields without `toc` are rendered as before.

### Looking up chapters

New module `chapters.py`, called from `action.py:add_annotations_to_calibre()` on the merged result.

**Book.** Take one format from the library, in this order of preference:

1. EPUB, KEPUB or AZW3, read with calibre's `polish` container and table of contents.
2. MOBI, unpacked with calibre's MOBI reader, without conversion. If unpacking fails, or the file holds KF8 content, convert it as below. Checked on MOBI files made by calibre; still to be confirmed on others.
3. Any other format except PDF, converted to a temporary EPUB.

A table of contents made of a single "Start" entry, which calibre's conversion adds to a book without contents, counts as none.

PDF is never read or converted. If there is no usable format, the file is DRM-protected, reading or conversion fails or there is no table of contents, the reason is logged and the import continues: headings already stored are kept, and no new chapter is assigned. An error here must never stop the import.

When the book is read, `toc` is replaced and **all** annotations of the book are matched again, older ones included.

**Matching**, for the annotations sorted by `location_sort`:

1. Search the highlighted text, ignoring case and differences in spaces, apostrophes, quotes and soft hyphens. Texts found exactly once are anchors.
2. A text found several times takes the occurrence lying between the neighbouring anchors.
3. Not found, or no text: if `location` is exactly one table-of-contents title (Kobo), use that entry.
4. Otherwise estimate from the location: interpolate between the text positions of the matched neighbours, and take the chapter at that position. With a neighbour on one side only, take its chapter. If `location_sort` is not a number or the neighbours are not in the same order in the book, take the chapter of the previous matched annotation.
5. With no matched annotation in the book, it gets no chapter.

### Limits

- Estimated chapters can be wrong near a chapter boundary.
- Conversion makes imports noticeably slower.
- A book available only as PDF gets no headings.
- The plugin offers no way to remove the headings of a book once written.
- The whole table of contents can be long compared with a few annotations.

### Alternatives set aside

- Chapter names from the device: only Kobo provides them.
- A table mapping each reader's location to the book: the values depend on the file on the device and on the reader's layout.
- A global option in "Modify appearance": the choice is per book.
- Converting every non-EPUB format, MOBI included: slower.
- Converting PDF: not wanted.
- Headings only for chapters that have annotations.
- Removing headings, or placing new annotations by location only, when the box is unchecked.

### Scope

Code branch `feature/chapter-headings`, from `upstream/v1.17.18`. New strings are wrapped in `_()`; translation files are not regenerated.

## Verification

- Built-in tests in `chapters.py` for matching and heading construction, runnable without calibre.
- In calibre:
  - the "Chapters" column starts unchecked, and the new button checks and unchecks every box;
  - the "Chapters" checkboxes are centered, stay so when the column is resized, toggle by click and space bar, and survive sorting;
  - import with the box checked for a book with nested contents: every entry is there, with its style, and the annotations are in place;
  - import again with the box unchecked: headings are kept, nothing is duplicated, new annotations are placed;
  - check the box for a book that already had annotations without headings;
  - try an AZW3-only book, a MOBI-only book, a PDF-only book and a book with no table of contents;
  - change the heading CSS and update existing annotations;
  - move annotations to another field.
- For a book never imported with the box checked, the output is the same as before.

## Status

Agreed on 2026-12-08. Implemented on `feature/chapter-headings`, commit 390d744, not pushed.

Centering of the "Chapters" checkboxes: agreed on 2026-12-17, implemented on `feature/chapter-headings`, commit cd48b42, not pushed. Checked with calibre 9.20 by script, on the table alone: centered, click, double click, space bar, sorting. Not tried: the dialog in the calibre window.

Blue default theme for the headings: agreed on 2026-12-17, implemented on `feature/chapter-headings`, commit 32f6678, not pushed. Checked with calibre 9.20 by script, in the appearance preview, with default settings.

Checked with calibre 9.20 by script, on generated books: built-in tests; EPUB, KEPUB, AZW3, both MOBI kinds, FB2, PDF and no table of contents; import into Comments and a custom column; re-rendering; the new column, button and heading rows. Not tried: a real import from a device in the calibre window, books from other sources, DRM, moving to another field through the settings.
