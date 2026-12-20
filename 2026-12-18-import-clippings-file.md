# Import annotations from a local clippings file

## Problem

- Kindle's `My Clippings.txt` and Tolino's `notes.txt` can only be read while the device is connected: `Kindle.py` and `Tolino.py` parse them during a fetch and keep only the entries whose title matches a book installed on the device.
- A user who has the file but not the device (copied earlier, shared by someone, device lost or not recognised by calibre) cannot import it.
- The existing import path (`import_annotations`) is built for one book per import (GoodReader). A clippings file holds many books, which must be matched to the library one by one.
- `SUPPORTS_FILE_CHOOSER` exists in `ReaderApp` and `action.py` but no reader uses it.

## Design

### Readers

- New reader class `KindleClippings` (file `readers/KindleClippings.py`), subclass of `ExportingReader`, `SUPPORTS_EXPORTING = True`, `SUPPORTS_FILE_CHOOSER = True`. It reuses `ParseKindleMyClippingsTxt` unchanged.
- New reader class `TolinoNotes` (file `readers/TolinoNotes.py`), same shape, reusing `ParseTolinoNotesTxt`.
- Both subclass a small shared base (in the same or a common module) holding the grouping and database code, so a further text format needs only its own parser call. Other formats (KOReader, Apple Books) are out of scope; Kobo and Boox are SQLite, not text.
- `parse_exported_highlights(path)` receives the file path chosen in the file dialog (not pasted text), as `ImportAnnotationsFileDialog` returns.

### Importing

- `import_annotations` is unchanged: it still asks for a selected book first (`get_selected_book_mi`). For a clippings file that book is only the fallback destination for entries that cannot be matched, as `SELECT_DESTINATION_MSG` already says; matched books go to their own library book. No new class flag is needed.
- What happens when no single book is selected is a separate problem, see `2026-12-20-selection-required-actions.md`.
- Entries are grouped by (title, author). Each group becomes one `BookStruct` in an `<app>_imported_books` table, with its annotations in `<app>_imported_annotations`, then `present_annotated_books(rac, source="imported")` shows the usual `AnnotatedBooksDialog`.
- Matching against the library uses the existing `library_scanner.title_map` lookup (title, then author, as `action.py` does for uuid-less books). Matched books are pre-selected; unmatched ones appear in the dialog flagged, and the existing confirmation dialog handles incomplete matches.
- Per entry: type from `anno.kind`, location from `anno.begin` (page when there is no location), timestamp from `anno.time` (file modification time if the date could not be parsed), colour `UNSPECIFIED_COLOR`. Entries of types the user excluded in the annotation-types setting are left out. Highlight and note of the same passage stay two entries, as when fetching from a device.
- Bookmarks are listed only if the user kept that type.

### Entry points

- Import submenu: items "Kindle My Clippings.txt…" and "Tolino notes.txt…" (generated from the exporting classes as today), each opening the file chooser, with a help text.
- Drag and drop is not changed: the drop handler stays as it is (it still needs a selected book and is not used for these files).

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
- a `notes.txt` from Tolino, and a file that is neither: clear message, once.

## Status

Agreed on 2026-12-18. Implemented on `feature/import-clippings-file`, stacked on `feature/type-and-default-color` (it uses `UNSPECIFIED_COLOR` and the annotation-types exclusion), so it merges after it. Checked headless with generated files; not yet tried in calibre (menu, file dialog, import dialog).

Differences from the design:

- No change to `action.py` and no class flag: the existing import menu lists the new classes, and `import_annotations` still asks for a selected book, the fallback destination.
- The shared code is `clippings_import.py` (plugin root); readers are `readers/KindleClippings.py` ("Kindle My Clippings") and `readers/TolinoNotes.py` ("Tolino notes").
- Matching is done by the reader: a library book is matched, and imported without a prompt, when its title (ignoring case, spaces and punctuation) and its authors (as a set of words) both match. A title alone, or an unknown book, goes through the usual confirmation.
- Re-imports: entries get the timestamp of their date, as with a device fetch, and the merge into the field is by timestamp. To confirm in calibre.
