# The Saint Lucia Constitution Order 1978 (S.I. 1978/1901)

The Order in Council that made the Constitution of Saint Lucia, which is its Schedule 1 (the text in force today is
held in `constitution/`; the text as made is in `schedule-1/` here).
This folder holds the rest of the Order as made: the preamble, sections 1 to 3 (citation and commencement,
revocation of the 1967 Order, establishment of the Constitution), the signature, Schedule 2 (transitional
provisions, paragraphs 1 to 12) and the footnotes. Made 20 December 1978; in force 22 February 1979 (section 1(2)).
The Explanatory Note, which is not part of the Order, is left out.

Source: legislation.gov.uk (The National Archives), the scan of the Order as printed by Her Majesty's Stationery
Office, https://www.legislation.gov.uk/uksi/1978/1901/pdfs/uksi_19781901_en.pdf (sha256
`c7ad5a94943f7070a47a26952f8ddcad41f8cc317739c7a9a51589baf8b7564f`), retrieved 2026-12-10. legislation.gov.uk
publishes no text for this Order, only the scan. Text read by OCR (Tesseract, 300 dpi) of pages 3 and 96 to 99,
checked word by word against a second OCR pass at 400 dpi; every disagreement and every quotation mark was read on
the scan and corrected (see `tools/constitution/order1978-fixes.json`). Side notes are given as the heading line of
each section and paragraph, in the words of the Order's own arrangement of paragraphs; end-of-line hyphens are
joined. Reproduce: `python -X utf8 tools/constitution/append.py`.

## Schedule 1: the Constitution as made

`schedule-1/` holds the Constitution of Saint Lucia as made by the Order and in force from 22 February 1979, before
any amendment: `preamble.md`, `section-001.md` to `section-124.md` and `schedule-1.md` to `schedule-3.md` (the
Constitution's own Schedules), from pages 4 to 95 of the same scan. Each section file gives the chapter, part and
italic headings that precede it, then the side note (in the words of the Arrangement of Sections), then the text;
footnotes stay at the end of the section that carries them, and misprints are kept as printed (for example
"democractic" in section 11). Text read by OCR (Tesseract, 288 dpi, with word boxes so that marginal notes and page
numbers are cut off) and checked against a second OCR pass at 396 dpi: every line where the passes disagree, and
every line with an unexpected paragraph label, quotation mark or word, was read on the scan and corrected; 107
corrections are recorded in `tools/constitution/schedule1978-fixes.txt`. 128/128 files agree with the second pass
or with the scan wherever the passes differ; the 124 side notes agree in both passes. Reproduce:
`python -X utf8 tools/constitution/append.py SRC_DIR`.
