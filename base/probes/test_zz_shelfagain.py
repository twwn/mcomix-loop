"""24 copies of ShelfDrawnAgainTest's from-the-top test, logging every
display_covers() call on failure to SHELF_LOG (copy into test/ to run)."""
import os
import traceback

from mcomix.library import book_area

from .test_shelf import ShelfDrawnAgainTest

LOG = os.environ.get('SHELF_LOG', '/tmp/shelf.log')
_real = book_area._BookArea.display_covers


class _Probe(ShelfDrawnAgainTest):
    def setUp(self):
        self.calls = []

        def display(area, collection_id):
            self.calls.append((collection_id, area._library.filter_string,
                               ''.join(traceback.format_stack(limit=6)[:-1])))
            return _real(area, collection_id)
        book_area._BookArea.display_covers = display
        self.addCleanup(setattr, book_area._BookArea, 'display_covers', _real)
        super().setUp()

    def test_what_is_shown_again_is_shown_from_the_top(self):
        try:
            super().test_what_is_shown_again_is_shown_from_the_top()
        except AssertionError:
            with open(LOG, 'a') as out:
                out.write('==== %s\n' % self.id())
                for collection, text, stack in self.calls:
                    out.write('-- %r %r\n%s' % (collection, text, stack))
            raise


for name in dir(ShelfDrawnAgainTest):
    if name.startswith('test_') and name != 'test_what_is_shown_again_is_shown_from_the_top':
        setattr(_Probe, name, None)
for i in range(24):
    globals()['Probe%d' % i] = type('Probe%d' % i, (_Probe,), {})
del _Probe
