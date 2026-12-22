"""Probe: a screenshot of the Enhance image card over the pages."""
import os
import subprocess
import time

from test import MComixTest, pump, wait_for

from mcomix import enhance_panel
from mcomix import theme


def spin(n=25):
    for _ in range(n):
        pump()
        time.sleep(0.01)


class EnhanceShot(MComixTest):

    def test_probe(self):
        theme.follow_theme()
        self.open_main_window_on_a_book()
        window = self.window
        window.set_default_size(1100, int(os.environ.get("PROBE_H", "760")))
        window.present()
        self.assertTrue(wait_for(lambda: window.get_mapped()))
        wait_for(window.imagehandler.page_is_available, seconds=20)
        spin(60)
        panel = window.show_panel(enhance_panel.EnhancePanel)
        spin(80)
        shot = os.environ.get('PROBE_SHOT', '/tmp/enhance.png')
        result = subprocess.run(['import', '-window', 'root', shot],
                                capture_output=True, text=True, timeout=20)
        bounds = panel.compute_bounds(window)[1]
        print('PROBE import', result.returncode, result.stderr.strip(),
              'card', bounds.get_x(), bounds.get_y(), bounds.get_width(),
              bounds.get_height(), 'window', window.get_width(),
              window.get_height())
        window.hide_panel(enhance_panel.EnhancePanel)
