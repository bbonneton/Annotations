#!/usr/bin/env python
# coding: utf-8

from __future__ import (unicode_literals, division, absolute_import,
                        print_function)

__license__ = 'GPL v3'
__docformat__ = 'restructuredtext en'

from time import mktime

from calibre_plugins.annotations.clippings_import import ClippingsFileReader


class KindleClippingsReaderApp(ClippingsFileReader):
    """
    Import the 'My Clippings.txt' file of a Kindle, without the device
    """
    app_name = 'Kindle My Clippings'

    import_dialog_title = "Import Kindle My Clippings"
    import_file_name_filter = "My Clippings (*.txt);;All files (*)"
    import_help_text = ('''
        <!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.1//EN" "http://www.w3.org/TR/xhtml11/DTD/xhtml11.dtd">
        <html xmlns="http://www.w3.org/1999/xhtml">
        <head>
        <meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
        <title>Importing Kindle My Clippings</title>
        <style type="text/css">
            body { font-family:Tahoma, Geneva, sans-serif; font-size:medium; }
            h3 { font-family:Tahoma, Geneva, sans-serif; font-weight:normal; margin:0; }
        </style>
        </head>
        <body>
            <h3>Importing Kindle annotations from a file</h3>
            <ol>
              <li>Copy <b>My Clippings.txt</b> from the <b>documents</b> folder of the Kindle to your computer</li>
              <li>Select a book in calibre: it receives the annotations of books that cannot be matched with the library</li>
              <li>Choose <b>Kindle My Clippings</b> in the plugin menu, and select the file</li>
              <li>Choose the books to import. Books are matched with the library by title and author</li>
            </ol>
        </body>
        </html>''')

    def _read_entries(self, path):
        import ParseKindleMyClippingsTxt

        def log(level, msg, self=self):
            self._log('ParseKindleMyClippingsTxt ' + level + ': ' + msg)
        ParseKindleMyClippingsTxt.log = log

        annos = ParseKindleMyClippingsTxt.FromFileName(path) or []
        self._log(" Number of entries retrieved from '%s'=%d" % (path, len(annos)))

        entries = []
        for anno in annos:
            if anno.begin is not None:
                location = anno.begin
                location_sort = "%06d" % anno.begin
            elif anno.page is not None:
                location = _("Page: {0}").format(anno.page)
                location_sort = "%06d" % anno.page
            else:
                location = 'Unknown'
                location_sort = "000000"
            entry = {
                'title': anno.title.strip(),
                'author': anno.author,
                'kind': anno.kind,
                'time': mktime(anno.time.timetuple()) if anno.time else None,
                'location': location,
                'location_sort': location_sort,
                'highlight_text': None,
                'note_text': None,
                }
            if anno.kind == 'highlight':
                entry['highlight_text'] = anno.text
            elif anno.kind == 'note':
                entry['note_text'] = anno.text
            entries.append(entry)
        return entries
