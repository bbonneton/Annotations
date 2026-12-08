# Choosing which annotation types are imported

## Problem

Every highlight, note and bookmark found on a device is imported. The user cannot leave a type out.

The Kindle and Tolino parsers recognise the type of an entry from fixed wordings. An entry with another wording or in another language is skipped, and only a new plugin release can add it.

## Design

### Behaviour

- Three types: Highlight, Note, Bookmark. Each can be imported or not. All are imported by default, so nothing changes until one is unticked.
- The choice applies to Kindle, Tolino and Kobo. Other readers are unchanged.
- An import never removes annotations already in the field, whatever the current choice.

### Type of an entry

| Reader | Highlight | Note | Bookmark |
|---|---|---|---|
| Kindle, Tolino | recognised by its wording | recognised by its wording | recognised by its wording |
| Kobo | highlighted text, no note | has a note | neither text nor note |

A Kobo or Tolino note keeps its highlighted text and follows the Note choice only. Removing just the note would change the annotation hash, and the next import would duplicate the highlight.

On Kindle, a highlight and the note attached to it are two entries, each following its own type.

### Settings

An "Annotation types…" button in the "Annotation options" group of the plugin customization opens a dialog with:

1. **Import**: one checkbox per type. At least one must stay ticked.
2. **Additional wordings** (Kindle and Tolino), a table with add and remove:

   | Column | Content |
   |---|---|
   | Regular expression | Matched against the start of the entry's header line |
   | Counts as | Highlight, Note or Bookmark |
   | Language | A built-in language, or one from the next table |

3. **Additional languages**, a table with add and remove:

   | Column | Content | Used by |
   |---|---|---|
   | Name | Label | both |
   | Location word | Text before the location number, regular expression | Kindle |
   | Page word | Text before the page number, regular expression | Kindle |
   | Month names | The 12 names, in order, separated by commas | Kindle |
   | Date order | Day first or month first | Tolino |

What the expression is matched against:

- Kindle: the header line without its leading `- `, such as `Your Highlight on page 5 | location 12-14 | Added on …`
- Tolino: the words before the page number, such as `Highlight on page`

Built-in wordings are tried first, then the additional ones in table order. Matching is case-sensitive, as for the built-in wordings.

OK refuses an invalid expression, an empty required field or month names that are not 12, and names the row. A language still used by a wording cannot be removed.

### Storage

In `annotations.json`: `annotation_types_import`, `annotation_types_wordings`, `annotation_types_languages`. They are read at each fetch, so no restart is needed.

### Filtering

- Done while fetching, before an entry is written to `annotations.db`. The preview and the counts therefore show only what will be imported, and a book with nothing left is not listed.
- Kindle and Tolino give entries with the same time a one-second offset. The offset is applied before filtering, so that it does not depend on the choice.
- Re-rendering and moving to another field do not filter.
- Merging is not changed: it already keeps the annotations stored in the field.

### Parsers

`ParseKindleMyClippingsTxt.FromFileName()` and `ParseTolinoNotesTxt.FromFileName()` get optional arguments for the additional wordings and languages. Without them they behave as before, and they stay usable without calibre.

An entry with an unrecognised wording is still skipped and logged with its header line, which gives the user the text to write an expression for.

### Limits

- A language where the number comes before the location or page word cannot be described.
- A new Tolino language must put highlighted text between straight double quotes, as the built-in ones do.
- Unticking a type does not remove annotations of that type already imported. The field does not record the type.

### Alternatives set aside

- User-defined types with their own checkbox: the need is to teach new wordings and languages.
- A wording with no language definition for a new language: location and date would be lost, and the annotations badly sorted.
- Filtering when writing to the library: the preview and counts would not match what is imported.
- Custom expressions for Kobo: it reads a database, not text.

### Scope

Code branch `feature/annotation-types`, from `upstream/v1.17.18`. New strings are wrapped in `_()`; translation files are not regenerated. The branch `fix/kindle-french-location` also changes the Kindle parser.

## Verification

- Built-in tests of both parsers: unchanged results without additions; an added wording in a built-in language; an added language, with location, page and date.
- In calibre:
  - with the default settings, an import gives the same result as before;
  - untick each type in turn and check the preview and counts on Kindle, Tolino and Kobo;
  - import everything, untick Note, import again: the notes stay and nothing is duplicated;
  - enter an invalid expression: OK refuses it.

## Status

Draft, not yet agreed. No code written.
