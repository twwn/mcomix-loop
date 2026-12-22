---
type: Ruling
title: "Preferences: a preference that does nothing while another is off is greyed, not hidden"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T22:09:07Z" }
---

In the Preferences dialog a control whose preference has no effect while another preference is off is made insensitive (greyed), never hidden, together with its label, and becomes sensitive again as soon as that other preference is turned on. This holds for: the background colour button while the dynamic background colour is chosen, and the thumbnail background colour button likewise; 'Steps past the edge before the page turns' and 'Count the steps also when the page fits' while 'Turn the page when scrolling past its edge' is off; 'Where a click lands' while 'Flip pages with a left click' is off; 'Rendering intent' while the screen colour profile entry is empty; 'Show the time beside the page number' while 'Page number in fullscreen' is Never. A preference that still applies in some case without the other (the wheel pause after a page turn, going on into the next folder, the previous folder's first page) is not greyed. Reason: GNOME's guidelines grey a control that cannot act, so that it stays where it is found and shows what it waits on.
