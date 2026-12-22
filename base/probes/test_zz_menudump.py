"""Dump the library cover menu's Gio.MenuModel to $MENUDUMP: copy under
test/, run sealed under Xvfb at the old and the new code, cmp the two."""
import os
from .test_library_dialog import _OneBookTest


def _dump(model, depth=0, out=None):
    out = [] if out is None else out
    for i in range(model.get_n_items()):
        attrs = {}
        it = model.iterate_item_attributes(i)
        while it.next():
            attrs[it.get_name()] = str(it.get_value())
        out.append('  ' * depth + repr(sorted(attrs.items())))
        links = model.iterate_item_links(i)
        while links.next():
            out.append('  ' * depth + '<' + links.get_name() + '>')
            _dump(links.get_value(), depth + 1, out)
    return out


class Dump(_OneBookTest):
    def test_dump(self):
        lines = _dump(self.dialog.book_area._book_menu.get_menu_model())
        with open(os.environ['MENUDUMP'], 'w') as f:
            f.write('\n'.join(lines))
