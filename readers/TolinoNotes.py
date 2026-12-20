#!/usr/bin/env python
# coding: utf-8

from __future__ import (unicode_literals, division, absolute_import,
                        print_function)

__license__ = 'GPL v3'
__docformat__ = 'restructuredtext en'

from time import mktime

from calibre_plugins.annotations.clippings_import import ClippingsFileReader


class TolinoNotesReaderApp(ClippingsFileReader):
    """
    Import the 'notes.txt' file of a Tolino, without the device
    """
    app_name = 'Tolino notes'

    import_dialog_title = "Import Tolino notes"
    import_file_name_filter = "Tolino notes (*.txt);;All files (*)"
    import_help_text = ('''
        <!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
        <html xmlns="http://www.w3.org/1999/xhtml">
        <head>
        <meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
        <title>Importing Tolino notes</title>
        <style type="text/css">
            body { font-family:Tahoma, Geneva, sans-serif; font-size:medium; }
            h3 { font-family:Tahoma, Geneva, sans-serif; font-weight:normal; margin:0; }
        </style>
        </head>
        <body>
            <h3>Importing Tolino annotations from a file</h3>
            <ol>
              <li>Copy the notes file (<b>notes.txt</b>) of the Tolino to your computer</li>
              <li>Select a book in calibre: it receives the annotations of books that cannot be matched with the library</li>
              <li>Choose <b>Tolino notes</b> in the plugin menu, and select the file</li>
              <li>Choose the books to import. Books are matched with the library by title and author</li>
            </ol>
        </body>
        </html>''')

    def _read_entries(self, path):
        import ParseTolinoNotesTxt

        def log(level, msg, self=self):
            if level.upper() != 'DEBUG':
                self._log('ParseTolinoNotesTxt ' + level + ': ' + msg)
        ParseTolinoNotesTxt.log = log

        annos = ParseTolinoNotesTxt.FromFileName(path) or []
        self._log(" Number of entries retrieved from '%s'=%d" % (path, len(annos)))

        entries = []
        for anno in annos:
            page_str = getattr(anno, 'page_str', None)
            if page_str is not None:
                location = _("Page: {0}").format(page_str)
            else:
                location = 'Unknown'
            entries.append({
                'title': anno.title.strip(),
                'author': anno.author,
                'kind': anno.kind,
                'time': mktime(anno.time) if anno.time else None,
                'location': location,
                'location_sort': "%06d" % anno.page if anno.page is not None else "000000",
                'highlight_text': anno.highlight_text or None,
                'note_text': anno.note_text.strip() if anno.note_text else None,
                })
        return entries
