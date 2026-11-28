"""Probe, not a test: what is drawn at and under the Open dialog's action bar."""

import os

from gi.repository import Graphene, Gtk

from . import MainWindowOpenTest, pump, wait_frames

OUT = os.environ.get('PROBE_OUT', '/tmp')


def _walk(widget, depth=0):
    yield widget, depth
    child = widget.get_first_child()
    while child is not None:
        if not isinstance(child, Gtk.Popover):
            yield from _walk(child, depth + 1)
        child = child.get_next_sibling()


class ChooserLineProbe(MainWindowOpenTest):

    def test_probe(self):
        from mcomix import file_chooser_main_dialog, theme
        from mcomix.preferences import prefs
        prefs['colour scheme'] = os.environ.get('PROBE_SCHEME', 'black')
        theme.follow_theme()
        print('PROBE adw', theme._started)
        file_chooser_main_dialog.open_main_filechooser_dialog(None, self.window)
        pump()
        dialog = file_chooser_main_dialog._main_filechooser_dialog
        try:
            wait_frames(dialog, 6)
            row = dialog.get_content_area().get_next_sibling()
            for widget, depth in _walk(row):
                print('PROBE ROW', '  ' * depth, type(widget).__name__,
                      widget.get_css_name(), widget.get_css_classes(),
                      widget.get_visible(), widget.get_margin_top())
            ok, c = dialog.filechooser.compute_bounds(dialog)
            print('PROBE GAPS above', c.get_y(), 'below',
                  dialog.get_height() - c.get_y() - c.get_height())
            bar = dialog._descendant(dialog.filechooser, Gtk.DropDown).get_ancestor(Gtk.ActionBar)
            ok, top = bar.compute_bounds(dialog)
            print('PROBE dialog', dialog.get_width(), dialog.get_height(),
                  'bar y', top.get_y(), 'h', top.get_height())
            for widget, depth in _walk(dialog):
                ok, b = widget.compute_bounds(dialog)
                if not ok or not widget.get_mapped():
                    continue
                if b.get_y() + b.get_height() < top.get_y() - 1:
                    continue
                print('PROBE', '  ' * depth, type(widget).__name__,
                      widget.get_css_name(), widget.get_css_classes(),
                      'y=%g h=%g x=%g w=%g' % (b.get_y(), b.get_height(),
                                               b.get_x(), b.get_width()))
            paintable = Gtk.WidgetPaintable.new(dialog)
            snapshot = Gtk.Snapshot()
            paintable.snapshot(snapshot, dialog.get_width(), dialog.get_height())
            node = snapshot.to_node()
            node.write_to_file(os.path.join(OUT, 'chooser.node'))
            for widget, depth in _walk(dialog):
                ok, b = widget.compute_bounds(dialog)
                if ok and widget.get_mapped() and abs(
                        b.get_y() + b.get_height() - 570) <= 1:
                    print('PROBE ENDS570', type(widget).__name__,
                          widget.get_css_name(), widget.get_css_classes(),
                          'y=%g h=%g x=%g w=%g' % (b.get_y(), b.get_height(),
                                                   b.get_x(), b.get_width()))
                if ok and widget.get_mapped() and abs(b.get_y() - 570) <= 1:
                    print('PROBE STARTS570', type(widget).__name__,
                          widget.get_css_name(), widget.get_css_classes())
            renderer = dialog.get_native().get_renderer()
            texture = renderer.render_texture(node, Graphene.Rect().init(
                0, 0, dialog.get_width(), dialog.get_height()))
            texture.save_to_png(os.path.join(OUT, 'chooser.png'))
        finally:
            file_chooser_main_dialog._close_main_filechooser_dialog()
