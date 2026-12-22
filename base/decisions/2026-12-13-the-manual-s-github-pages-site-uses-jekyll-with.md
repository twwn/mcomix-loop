---
type: Ruling
title: "The manual's GitHub Pages site uses Jekyll with the just-the-docs theme"
tags: [installation]
generated: { by: mcomix-loop/claude, at: "2026-12-13T11:07:29Z" }
---

The manual on GitHub Pages is built by Jekyll (actions/jekyll-build-pages) with the just-the-docs theme, fetched as a remote theme pinned to a commit; not Astro Starlight or another site generator. The files under docs/ and the root Markdown pages stay plain GitHub Markdown: the front matter the theme needs (title, sidebar order, a list of sections on long pages) is added to copies when the site is staged, by tools/pages_site.py, which pages.yml runs.
