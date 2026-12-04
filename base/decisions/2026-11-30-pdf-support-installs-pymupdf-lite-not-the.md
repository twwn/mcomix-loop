---
type: Ruling
title: "PDF support installs pymupdf-lite, not the PyMuPDF distribution"
tags: [program]
generated: { by: mcomix-loop/claude, at: "2026-11-30T17:41:29Z" }
---

The fileformats extra in pyproject.toml requires pymupdf-lite, Artifex's PyMuPDF without the layout-analysis dependencies (onnxruntime, numpy, networkx and the rest) that the PyMuPDF distribution requires from 2.0, and the Flatpak installs pymupdf-lite wheels. It is not capped below 2.0, since a cap would end MuPDF's fixes for PDF parsing. A PyMuPDF installed another way (a distribution package, MSYS2's python-pymupdf) keeps working from PYMUPDF_VERSION_REQUIRED in mcomix/archive/pdf_multi.py on, and the floors CI job installs PyMuPDF at that version.
