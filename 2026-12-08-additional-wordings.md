# Additional wordings and languages

## Problem

The Kindle and Tolino parsers recognise the type of an entry from fixed wordings. An entry with another wording or in another language is skipped, and only a new plugin release can add it.

## Design

Starting point set aside from `2026-12-08-annotation-types.md`, to be discussed.

### Settings

1. **Additional wordings**, a table with add and remove:

   | Column | Content |
   |---|---|
   | Regular expression | Matched against the start of the entry's header line |
   | Counts as | Highlight, Note or Bookmark |
   | Language | A built-in language, or one from the next table |

2. **Additional languages**, a table with add and remove. A new language needs this because the parsers also use the language to read the location, page and date.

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

Saving refuses an invalid expression, an empty required field or month names that are not 12. A language still used by a wording cannot be removed.

### Parsers

`ParseKindleMyClippingsTxt.FromFileName()` and `ParseTolinoNotesTxt.FromFileName()` get optional arguments for the additions. Without them they behave as before, and they stay usable without calibre.

An entry with an unrecognised wording is still skipped and logged with its header line, which gives the user the text to write an expression for.

### Limits

- A language where the number comes before the location or page word cannot be described.
- A new Tolino language must put highlighted text between straight double quotes, as the built-in ones do.

### Alternatives set aside

- A wording with no language definition for a new language: location and date would be lost, and the annotations badly sorted.
- Custom expressions for Kobo: it reads a database, not text.

## Verification

Built-in tests of both parsers: unchanged results without additions; an added wording in a built-in language; an added language, with location, page and date.

## Status

Draft, not discussed further. No code written.
