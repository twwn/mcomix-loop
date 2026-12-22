"""vptr.py X Y SECS [--click]: a virtual pointer in a wlroots compositor, put
at X,Y of its output and kept there, unmoved, for SECS seconds; --click
presses and releases the left button once it is there.

The protocol's Python module is generated beside a temporary folder from
wlr-virtual-pointer-unstable-v1.xml, which lies beside this file: pywayland
ships the wayland-protocols modules, not wlroots' own."""
import pathlib
import subprocess
import sys
import tempfile
import time

from pywayland.client import Display

XML = pathlib.Path(__file__).with_name('wlr-virtual-pointer-unstable-v1.xml')
CORE = '/usr/share/wayland/wayland.xml'
BTN_LEFT = 0x110


def main() -> int:
    click = '--click' in sys.argv
    x, y, seconds = (int(arg) for arg in sys.argv[1:4])
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(['pywayland-scanner', '-i', CORE, str(XML), '-o', folder + '/vp'], check=True)
        sys.path.insert(0, folder)
        from vp.wlr_virtual_pointer_unstable_v1 import ZwlrVirtualPointerManagerV1
        from vp.wayland import WlOutput, WlSeat
    found = {}

    def on_global(registry, name, interface, version):
        for proxy in (ZwlrVirtualPointerManagerV1, WlSeat, WlOutput):
            if interface == proxy.name and interface not in found:
                found[interface] = registry.bind(name, proxy, 1)

    size = {}
    with Display() as display:
        registry = display.get_registry()
        registry.dispatcher['global'] = on_global
        display.roundtrip()
        output = found['wl_output']
        output.dispatcher['mode'] = lambda o, flags, w, h, r: size.update(w=w, h=h)
        display.roundtrip()
        pointer = found[ZwlrVirtualPointerManagerV1.name].create_virtual_pointer(found['wl_seat'])
        pointer.motion_absolute(0, x, y, size['w'], size['h'])
        pointer.frame()
        display.roundtrip()
        print(f'vptr: at {x},{y} of {size["w"]}x{size["h"]}', file=sys.stderr, flush=True)
        if click:
            for state in (1, 0):
                time.sleep(.05)
                pointer.button(int(time.monotonic() * 1000) & 0xffffffff, BTN_LEFT, state)
                pointer.frame()
                display.roundtrip()
        time.sleep(seconds)
    return 0


if __name__ == '__main__':
    sys.exit(main())
