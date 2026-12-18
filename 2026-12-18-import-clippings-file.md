# Import annotations from a local clippings file

## Problem

- Kindle's `My Clippings.txt` and Tolino's `notes.txt` can only be read while the device is connected: `Kindle.py` and `Tolino.py` parse them during a fetch and keep only the entries whose title matches a book installed on the device.
- A user who has the file but not the device (copied earlier, shared by someone, device lost or not recognised by calibre) cannot import it.
- The existing import path (`import_annotations`, drop handler) requires exactly one book selected in the library and expects one book per import. A clippings file holds many books.
- `SUPPORTS_FILE_CHOOSER` exists in `ReaderApp` and `action.py` but no reader uses it.

## Design

### Readers

- New reader class `KindleClippings` (file `readers/KindleClippings.py`), subclass of `ExportingReader`, `SUPPORTS_EXPORTING = True`, `SUPPORTS_FILE_CHOOSER = True`. It reuses `ParseKindleMyClippingsTxt` unchanged.
- New reader class `TolinoNotes` (file `readers/TolinoNotes.py`), same shape, reusing `ParseTolinoNotesTxt`.
- Both subclass a small shared base (in the same or a common module) holding the grouping and database code, so a further text format needs only its own parser call. Other formats (KOReader, Apple Books) are out of scope; Kobo and Boox are SQLite, not text.
- `parse_exported_highlights(path)` receives the file path chosen in the file dialog (not pasted text), as `ImportAnnotationsFileDialog` returns.

### Importing

- The clippings importers do not need a selected book. `import_annotations` skips `get_selected_book_mi` for classes with a class flag (`IMPORTS_MANY_BOOKS = True`) and launches the library scanner instead.
- Entries are grouped by (title, author). Each group becomes one `BookStruct` in an `<app>_imported_books` table, with its annotations in `<app>_imported_annotations`, then `present_annotated_books(rac, source="imported")` shows the usual `AnnotatedBooksDialog`.
- Matching against the library uses the existing `library_scanner.title_map` lookup (title, then author, as `action.py` does for uuid-less books). Matched books are pre-selected; unmatched ones appear in the dialog flagged, and the existing confirmation dialog handles incomplete matches.
- Per entry: type from `anno.kind`, location from `anno.begin` (page when there is no location), timestamp from `anno.time` (file modification time if the date could not be parsed), colour `UNSPECIFIED_COLOR`. Entries of types the user excluded in the annotation-types setting are left out. Highlight and note of the same passage stay two entries, as when fetching from a device.
- Bookmarks are listed only if the user kept that type.

### Entry points

- Import submenu: items "Kindle My Clippings.txt…" and "Tolino notes.txt…" (generated from the exporting classes as today), each opening the file chooser, with a help text.
- Drag and drop of a `.txt` onto the plugin icon: the drop handler is changed to read only the accepted extensions, to try the file-based readers by content (separator line and first-record shape), and to show "unable to import" once, after all classes failed, not per class. This part is the least tied to the rest and can be a separate commit.

### Open points (to settle before coding)

- Unmatched books: default is to show them flagged and let the existing confirmation dialog decide. Skipping them silently is the alternative.
- Re-imports: the file grows over time, so the same entries come again. To check in the merge code that timestamp and location identify an entry, so nothing is duplicated; if not, the design needs a rule.
- Several files in one go: not planned.

### Alternatives set aside

- Extending `Kindle.py` to read a file when no device is connected: it depends on `installed_books_by_title`, so every title would be unmatched.
- Pasting the file's text into `ImportAnnotationsTextDialog`: the files can be megabytes.

## Verification

Headless script with a temporary calibre config (see the headless-testing note): parse sample files in several languages through both new classes and check the books and annotations tables. Then in calibre, without a device:

- import a `My Clippings.txt` covering books both in and out of the library: matched ones are pre-selected, others flagged;
- import the same file twice: no duplicates in the field;
- type exclusions are honoured; the type cell and default colour show as with a fetch;
- a `notes.txt` from Tolino, and a file that is neither: clear message, once;
- drop a `.txt` on the icon.

## Status

Agreed on 2026-12-18. The two open points (unmatched books, re-imports) are settled during implementation. Not implemented; no code branch yet.
