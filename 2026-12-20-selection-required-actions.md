# Actions that silently depend on a selected book

## Problem

Several plugin actions start by requiring exactly one selected book and return if there is none. It is believed that calibre always has a selection, but that is not guaranteed. To check in calibre:

- Ctrl-click on the selected row deselects it.
- A search or virtual library with no result leaves nothing selected; an empty library has no rows.
- Selecting several rows (Shift or Ctrl-click) makes `get_selected_book_mi` warn, since it wants exactly one.

The calls found so far: `get_selected_book_mi` in `action.py` (drop handler, fetch, `import_annotations` and one more), and `GoodReader.parse_exported_highlights`, which reads `library_view.currentIndex()` directly with no check at all.

The plugin shows a warning for the `get_selected_book_mi` cases, but the wording only fits the unmatched-annotations case, and the direct `currentIndex()` use has no handling.

## Design

To be designed in detail in a separate session. Points to settle:

- Inventory of every action that reads the selection, and which of them really need one book (destination of unmatched annotations) and which do not.
- Whether the requirement can be moved to the moment it is needed (only when an annotation cannot be matched) instead of before starting.
- Wording of the message for no selection, and for several selected books.
- `GoodReader`: use the same helper instead of `currentIndex()`.

## Verification

To define with the design. At least: deselect the book with Ctrl-click, filter the library to zero results, select several books, then run each import and fetch action.

## Status

Draft stub, 2026-12-20. Not designed, no code branch.
