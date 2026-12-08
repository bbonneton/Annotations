# Chapter headings in the annotations field

## Problem

The annotations field does not show which part, chapter or section of the book an annotation comes from. Only KoboTouch gets a chapter title from the device; other readers give a location number, a page or a percentage.

## Design

### Behaviour

An option, off by default, adds table-of-contents headings between the annotations, for all readers. Up to three levels have their own style; deeper levels use the level 3 style. A heading appears once, where its level changes:

```
Part One
  Chapter 1
    annotation
    annotation
    Section 1.2
      annotation
  Chapter 2
    annotation
```

Chapters are looked up when annotations are imported for a book, for the new annotations and for those already stored for that book that have none. Re-rendering (appearance change, change of destination field) never reads the book.

### Settings, in "Modify appearance"

- A checkbox "Add chapter headings" (`appearance_chapters_checkbox`) in Options.
- Three rows, "Heading level 1", "2" and "3", in the elements table, after Timestamp, Text and Note. Their order is fixed: the move buttons do not apply to them, and other rows cannot move below them.
- Saved `appearance_css` settings that lack these rows get the defaults:
  - level 1: `font-size:120%; font-weight:bold; margin:0.5em 0;`
  - level 2: `font-size:110%; font-weight:bold; margin:0.5em 0;`
  - level 3: `font-weight:bold; font-style:italic; margin:0.5em 0;`
- The preview samples get chapters, so headings show when the checkbox is on.
- The checkbox is added to `appearance_settings` in `config.py`, so that Cancel restores it and a change offers to update existing annotations.

### Storage and rendering

- Each annotation `div` keeps its chapter path in a `chapters` attribute: a JSON list of titles, outermost first. The field stays the only place where it is stored.
- `chapters` is added to `Annotation.all_fields` and `AnnotationStruct`, and read back by `capture_content()`.
- Headings are `<div class="annotation_heading">` siblings of the annotation `div`s. They are never read back: they are removed and rebuilt from the attributes.
- One function builds them, used by `Annotations.to_HTML()` and `sort_merged_annotations()`.
- An annotation without `chapters` neither opens nor closes a heading.
- With the horizontal rule option on, no rule is added where a heading already separates two annotations.
- Chapters do not enter the annotation hash, so merging and duplicate detection are unchanged.
- With the checkbox off, no heading is written but the attributes are kept.

### Looking up chapters

New module `chapters.py`, called from `action.py:add_annotations_to_calibre()` on the merged result, only when the checkbox is on. The review dialog's preview does not look up chapters.

**Book.** Take one format from the library: EPUB, KEPUB or AZW3, read with calibre's `polish` container and table of contents. Otherwise convert another format (MOBI first, PDF last) to a temporary EPUB. If there is no usable format, the file is DRM-protected, conversion fails or there is no table of contents, the annotations are written without chapters and the reason is logged. An error here must never stop the import.

**Matching**, for the annotations of the book sorted by `location_sort`:

1. Search the highlighted text, ignoring case and differences in spaces, apostrophes, quotes and soft hyphens. Texts found exactly once are anchors.
2. A text found several times takes the occurrence lying between the neighbouring anchors.
3. Not found, or no text: if `location` is exactly one table-of-contents title (Kobo), use that entry.
4. Otherwise estimate from the location: interpolate between the text positions of the matched neighbours, and take the chapter at that position. With a neighbour on one side only, take its chapter. If `location_sort` is not a number or the neighbours are not in the same order in the book, take the chapter of the previous matched annotation.
5. With no matched annotation in the book, it gets no chapter.

### Limits

- Estimated chapters can be wrong near a chapter boundary.
- Conversion makes imports noticeably slower. PDF conversions will often have no table of contents.
- Turning the option on does not add headings to a book until annotations are imported for it again.
- A chapter once stored is not searched again, even if the library book changes.

### Alternatives set aside

- Chapter names from the device: only Kobo provides them.
- A table mapping each reader's location to the book: the values depend on the file on the device and on the reader's layout.
- Looking up all stored annotations when the option is turned on: not wanted, only books being imported are read.
- A single heading line with the full path, or the closest chapter only.

### Scope

Code branch `feature/chapter-headings`, from `upstream/v1.17.18`. New strings are wrapped in `_()`; translation files are not regenerated.

## Verification

- Built-in tests in `chapters.py` for matching and heading construction, runnable without calibre.
- In calibre, with the option on:
  - import for a book with nested contents, and check the headings and their styles;
  - import again, and check that nothing is duplicated;
  - import for a book that already had annotations without chapters;
  - try an AZW3-only book, a MOBI-only book and a book with no table of contents;
  - change the heading CSS and update existing annotations;
  - turn the option off and update, then on and update again.
- With the option off, the output is the same as before.

## Status

Draft, not yet agreed. No code written.
