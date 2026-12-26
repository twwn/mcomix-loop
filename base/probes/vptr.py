"""vptr.py X Y SECS [--click | --hold HELD [--to X2 Y2]]: a virtual pointer in
a wlroots compositor, put at X,Y of its output and kept there, unmoved, for
SECS seconds; --click presses and releases the left button once it is there.
--hold presses it, keeps it still for HELD seconds, carries it with --to in
small steps to X2,Y2 (a drag), and lets go.

The protocol's Python module is generated beside a temporary folder from
wlr-virtual-pointer-unstable-v1.xml, which lies beside this file: pywayland
ships the wayland-protocols modules, not wlroots' own."""
import argparse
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
    parser = argparse.ArgumentParser()
    for name in ('x', 'y'):
        parser.add_argument(name, type=int)
    parser.add_argument('seconds', type=float)
    parser.add_argument('--click', action='store_true')
    parser.add_argument('--hold', type=float)
    parser.add_argument('--to', type=int, nargs=2)
    args = parser.parse_args()
    x, y, seconds = args.x, args.y, args.seconds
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

        def now():
            return int(time.monotonic() * 1000) & 0xffffffff

        def button(state):
            time.sleep(.05)
            pointer.button(now(), BTN_LEFT, state)
            pointer.frame()
            display.roundtrip()
            print(f'vptr: button {state} {time.monotonic():.2f}', file=sys.stderr, flush=True)

        if args.click or args.hold is not None:
            button(1)
            time.sleep(args.hold or 0)
            if args.to:
                steps = 40
                for step in range(1, steps + 1):
                    pointer.motion_absolute(now(), x + (args.to[0] - x) * step // steps,
                                            y + (args.to[1] - y) * step // steps, size['w'], size['h'])
                    pointer.frame()
                    display.roundtrip()
                    time.sleep(.025)
                time.sleep(.3)
            button(0)
        time.sleep(seconds)
    return 0


if __name__ == '__main__':
    sys.exit(main())
