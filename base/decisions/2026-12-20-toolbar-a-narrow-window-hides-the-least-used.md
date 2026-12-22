---
type: Ruling
title: "Toolbar: a narrow window hides the least used buttons; no overflow button"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-12-20T22:38:06Z" }
---

The main window's toolbar asks only for the width of Previous page and Next page, so the window can be as narrow as the menubar. Where the window is too narrow for every button, the toolbar hides buttons, least used first, in this order: Magnifying lens, Manual zoom, Slideshow, Fit to size, Fit height, Continuous mode, Manga mode, Previous archive, Next archive, Go to page, First page, Last page, Fit width, Double page, Best fit, Fullscreen, Library. Previous page and Next page always stay. The order of the buttons that stay never changes, and a separator goes when the buttons on one side of it are all hidden. There is no overflow button (GTK 3's toolbar had an overflow arrow): every button has its key, its menubar entry and its place in the page's right-click menu, and a 'more' menu would duplicate them. The default window width ('window width') is 960, wide enough for every button.
