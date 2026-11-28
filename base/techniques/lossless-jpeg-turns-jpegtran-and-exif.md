---
type: Technique
title: "Lossless JPEG turns: jpegtran and the Exif orientation"
tags: [code]
sources:
  - { resource: "repo:mcomix/jpeg_turn.py" }
  - { resource: "repo:test/test_write_turn.py" }
generated: { by: mcomix-loop/claude-opus-5-5, at: "2026-11-23T19:45:00+01:00" }
---

- **Exif orientation as a turn and a mirror**: orientation 1..8 maps to (mirrored, degrees clockwise): 1 (no, 0), 2 (yes, 0), 3 (no, 180), 4 (yes, 180), 5 (yes, 270), 6 (no, 90), 7 (yes, 90), 8 (no, 270). Turning a shown picture d more degrees gives (mirrored, turn + d mod 360); jpeg_turn.turned() is that table and its inverse. PIL.ImageOps.exif_transpose() is the reference a test compares against.
- **jpegtran `-copy all -perfect -rotate 90|180|270`** (or -flip, -transpose, -transverse for a mirrored start) turns the compressed blocks without loss, but `-perfect` fails on a size that leaves part MCU blocks on the edge that moves: for 4:2:0 a width or height not a multiple of 16, for 4:4:4 of 8. Without -perfect jpegtran drops the edge or (with -trim) crops; neither is lossless. Then set the Exif tag to 1 so viewers do not turn it again. Decoded, a turned-blocks picture differs from the original turned in pixels by up to 3 levels (chroma upsampling), so compare with a tolerance; the tag path is exact.
- **Writing only the tag**: the orientation is a SHORT in IFD0 of the APP1 Exif block; editing its two bytes in place keeps every other tag and the scan bytes. A picture with no Exif gets an APP1 after the JFIF APP0 (Pillow's `Image.Exif().tobytes()` gives the payload). The scan (from FF DA on) staying byte-equal is the test that nothing was re-encoded.
- **Probe** (at 6f4022f2): generated JPEGs of 64x48, 61x37, 64x37, orientations none/1/2/3/5/6/8, 4:4:4 and 4:2:0, turns 90/180/270, Exif preference on and off, jpegtran present and patched away (jpeg_turn._jpegtran -> None): 504 cases, 0 mismatches; 106 by blocks, 202 by tag, 196 refused. The session scratchpad's jt_probe.py (not kept; rebuild from this line, run under xvfb-run since it imports mcomix).
- **In the window** (FileActions.write_turn): an archive's turned picture is a copy in a 'turned.*' folder beside the unpacked page, standing for the member through FileHandler.stand_for(), which must also copy the member's _name_table entry, since ask_for_files() looks every page path up there (KeyError otherwise). A folder's file is rewritten with tools.atomic_write and imagehandler.forget_picture() drops the cached pixbuf, else the old picture is drawn with no turn.
