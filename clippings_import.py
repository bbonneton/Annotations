#!/usr/bin/env python
# coding: utf-8

from __future__ import (unicode_literals, division, absolute_import,
                        print_function)

__license__ = 'GPL v3'
__docformat__ = 'restructuredtext en'

import os, re
from time import localtime, mktime

from calibre.gui2.dialogs.message_box import MessageBox

from calibre_plugins.annotations.common_utils import (AnnotationStruct, BookStruct,
    UNSPECIFIED_COLOR, get_annotation_types_to_exclude)
from calibre_plugins.annotations.reader_app_support import ExportingReader


def _title_key(title):
    '''
    Compare titles ignoring case, spaces, punctuation and apostrophes
    '''
    return re.sub(r'\W+', '', (title or '').lower(), flags=re.UNICODE)


def _author_key(author):
    '''
    Compare authors as a set of words, so that 'Last, First' equals 'First Last'
    and the order of several authors does not matter
    '''
    return frozenset(re.findall(r'\w+', (author or '').lower(), flags=re.UNICODE))


class ClippingsFileReader(ExportingReader):
    '''
    Base class for readers importing a text file of clippings which holds the
    annotations of many books, e.g. Kindle's 'My Clippings.txt'.

    A subclass declares app_name, the import_* attributes of an exporting reader,
    and implements _read_entries(path).
    '''
    # app_name is left as '<placeholder>': this class is not listed as a reader

    SUPPORTS_EXPORTING = True
    SUPPORTS_FILE_CHOOSER = True
    import_fingerprint = False
    initial_dialog_text = ''
    import_file_name_filter = "Text files (*.txt);;All files (*)"

    def _read_entries(self, path):
        '''
        Parse the file at path. Return a list of dicts, in the order of the file:
            title: str
            author: str or None
            kind: 'highlight', 'note' or 'bookmark'
            time: seconds since the epoch, or None when the date could not be parsed
            location: what is shown as the location of the annotation
            location_sort: str, sorts the annotations of a book
            highlight_text, note_text: str or None
        '''
        raise NotImplementedError

    def parse_exported_highlights(self, path, log_failure=True):
        '''
        Parse the clippings file at path. Group its entries by book, match each
        book with the library, and fill the books and annotations tables.
        Return True if there is something to import.
        '''
        self._log("%s:parse_exported_highlights('%s')" % (self.app_name, path))

        name = re.sub(r'\W', '_', self.app_name)
        self.annotations_db = "%s_imported_annotations" % name
        self.create_annotations_table(self.annotations_db)
        self.books_db = "%s_imported_books" % name
        self.create_books_table(self.books_db)
        self.annotated_book_list = []
        self.selected_books = None

        try:
            entries = self._read_entries(path)
        except Exception as e:
            import traceback
            self._log(traceback.format_exc())
            if log_failure:
                self._warn(_("Unable to read {0}: {1}").format(os.path.basename(path), e))
            return False
        if not entries:
            if log_failure:
                self._warn(_("No annotations found in {0}.").format(os.path.basename(path)))
            return False

        # Give each entry its own timestamp. Done before leaving out the types the
        # user does not want, so that the offsets do not depend on that setting
        try:
            file_time = os.path.getmtime(path)
        except OSError:
            file_time = mktime(localtime())
        used = set()
        for entry in entries:
            timestamp = entry['time'] if entry['time'] is not None else file_time
            while timestamp in used:
                timestamp += 1
            used.add(timestamp)
            entry['timestamp'] = timestamp

        excluded = get_annotation_types_to_exclude()
        entries = [entry for entry in entries if entry['kind'] not in excluded]
        if not entries:
            if log_failure:
                self._warn(_("No annotations of the selected types found in {0}.").format(
                    os.path.basename(path)))
            return False

        # One book for each library book matched, else for each title and author
        library_index = self._get_library_index()
        books = {}
        unmatched_id = 0
        for entry in entries:
            cid = self._match_library_book(library_index, entry['title'], entry['author'])
            if cid is not None:
                key = ('library', cid)
            else:
                key = ('file', entry['title'], entry['author'])
            if key not in books:
                if cid is None:
                    unmatched_id -= 1
                    book_id = unmatched_id
                else:
                    book_id = cid
                books[key] = {'book_id': book_id, 'entries': []}
                book_mi = BookStruct()
                book_mi.active = True
                book_mi.author = entry['author'] or ''
                book_mi.book_id = book_id
                book_mi.title = entry['title']
                book_mi.uuid = None
                book_mi.reader_app = self.app_name
                book_mi.cid = cid
                books[key]['book_mi'] = book_mi
            books[key]['entries'].append(entry)

        for key in books:
            book = books[key]
            book_mi = book['book_mi']
            book_mi.annotations = len(book['entries'])
            book_mi.last_update = max([entry['timestamp'] for entry in book['entries']])
            self.add_to_books_db(self.books_db, book_mi)
            self.annotated_book_list.append(book_mi)

            for entry in sorted(book['entries'], key=lambda e: e['timestamp']):
                ann_mi = AnnotationStruct()
                ann_mi.book_id = book['book_id']
                ann_mi.annotation_id = entry['timestamp']
                ann_mi.last_modification = entry['timestamp']
                ann_mi.ann_type = entry['kind'].capitalize()
                ann_mi.highlight_color = UNSPECIFIED_COLOR
                ann_mi.highlight_text = entry.get('highlight_text')
                ann_mi.note_text = entry.get('note_text')
                ann_mi.location = entry['location']
                ann_mi.location_sort = entry['location_sort']
                self.add_to_annotations_db(self.annotations_db, ann_mi)
            self.update_book_last_annotation(self.books_db, book_mi.last_update, book['book_id'])

        self.update_timestamp(self.annotations_db)
        self.update_timestamp(self.books_db)
        self.commit()

        self.annotated_book_list.sort(key=lambda book_mi: (book_mi.title or '').lower())
        self._log(" %d entries, %d books, %d matched with the library" % (
            len(entries), len(books), len([b for b in books if b[0] == 'library'])))
        return True

    # Helpers
    def _get_library_index(self):
        '''
        {title key: [(library id, author key)]}, built from the library scanner
        which the plugin starts whenever its menu is shown
        '''
        index = {}
        scanner = getattr(self.parent, 'library_scanner', None)
        if scanner is None:
            return index
        if scanner.isRunning():
            scanner.wait()
        for title, info in (scanner.title_map or {}).items():
            authors = _author_key(' '.join(info['authors']))
            index.setdefault(_title_key(title), []).append((info['id'], authors))
        return index

    def _match_library_book(self, library_index, title, author):
        '''
        Return the id of the library book with this title and these authors,
        or None. A title alone is not enough: those go through the usual
        confirmation of the plugin.
        '''
        candidates = library_index.get(_title_key(title), [])
        author_key = _author_key(author)
        if not author_key:
            return None
        found = [cid for cid, authors in candidates if authors == author_key]
        if len(found) == 1:
            return found[0]
        return None

    def _warn(self, msg):
        self._log("WARNING: %s" % msg)
        MessageBox(MessageBox.WARNING,
                   _('Error importing annotations'),
                   '<p>%s</p>' % msg,
                   show_copy_button=False,
                   parent=self.opts.gui).exec_()
