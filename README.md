# ISCAS Authors Atlas

**Open the atlas: https://zebozebo702.github.io/ISCAS_atlas/**

A map of the people of **ISCAS (the IEEE International Symposium on Circuits and Systems)**,
the flagship symposium of the IEEE Circuits and Systems Society, held every spring since 1968,
with a thousand or more papers a year.

- Every circle is a person who wrote a paper at ISCAS.
- A line joins two people who wrote a paper together. A thicker line means more joint papers.
- People linked by a chain of co-authors (a co-author of a co-author, and so on) form a *group*.
  The colours show the largest groups.

Click a circle to see the person's ISCAS papers and co-authors.
Type a name or a word of a title in the search box.

## What is inside

The atlas has the papers of the 39 ISCAS symposia from ISCAS 1988 (21st) to ISCAS 2026 (59th).
ISCAS 1968-1987 are named in the list of symposia, but their papers are not in the atlas yet:
no open database has them. ISCAS 2027 (Bordeaux) is named too.
The proceedings carry no edition number; the atlas counts ISCAS 1968 as the 1st (so ISCAS 2026 is the 59th).
The exact numbers of the current build are in [`data/stats.json`](data/stats.json).

## Where the data come from

- **Papers and authors**: from **dblp**, the computer science bibliography (https://dblp.org/db/conf/iscas/):
  every paper of the proceedings with its authors, read from the dblp XML dump (https://dblp.org/xml/).
  dblp lists ISCAS 1993-1995 and 1999-2026.
  `tools/import_dblp.py` turns it into one text file per year in [`data/programs/`](data/programs/).
  Panels and keynotes are marked as such and counted apart from the papers.
- **What dblp lacks**: every year was compared once with the IEEE records of the proceedings
  (DOI 10.1109/ISCAS.<year>...) in OpenAlex (https://openalex.org/) and Crossref (https://www.crossref.org/).
  dblp does not list ISCAS 1988-1992 and 1996-1998 at all, and lacks about 280 papers of ISCAS 2002
  and a few of other years. These 6,258 items were added from those records, with the authors as printed;
  each programme file says how many. Front matter (welcome messages, committee lists, indexes) is left out,
  and the tutorials of ISCAS 2007 are shown as talks.
- **Dates and places** of the symposia: the dblp records of the proceedings, the table of past symposia
  in the ISCAS Organizing Guide of the IEEE Circuits and Systems Society
  (https://ieee-cas.org/files/ieeecass/2026-04/iscas-organizing-guide-2026.pdf) for 1978-1998, and the
  society's list of conferences (https://ieee-cas.org/conference-events/society-conferences/past-conferences)
  for 2026 and 2027. They are in [`data/workshops.yaml`](data/workshops.yaml).

## How a person is found

dblp gives every author an id of their own and keeps people with the same name apart
("Gang Li 0001", "Gang Li 0015"). The atlas follows dblp exactly: one dblp person is one circle,
and the circle links to the person's dblp page. If dblp is wrong (one person split in two, or two
people joined), the fix is a line in [`data/people.yaml`](data/people.yaml). Even better, tell dblp,
so that every user of dblp gets the fix.
An author of an added item (see above) is joined to a dblp person only when exactly one ISCAS author of dblp
fits the printed name in nearby years, or exactly one dblp person has exactly this full name;
otherwise the author is shown by the name as printed ("J.R. Smith"), apart from any dblp person.

## Not in yet

- ISCAS 1968-1987: no open database has their papers (printed proceedings only).
- ISCAS 2027 (June 2027).
- Sessions, session chairs and most keynotes (dblp lists the papers only).
- Affiliations.

## One of several conference atlases

This atlas is built with the same tools and the same data format as the other conference atlases
(for example the [IWLS Authors Atlas](https://github.com/ZeboZebo702/IWLS_ATLAS)). Every build also writes
[`docs/exchange.json`](docs/exchange.json) in the shared format described in
[`CONFERENCE-ATLAS.md`](CONFERENCE-ATLAS.md), so that a combined atlas can follow one person
across conferences.

## Files

| File | What it is |
|---|---|
| `data/atlas.yaml` | settings of this atlas: name, links, texts of the page |
| `data/programs/iscas<year>.txt` | the papers of one symposium ([format](data/programs/README.md)) |
| `data/workshops.yaml` | number, year, dates and place of every ISCAS symposium |
| `data/people.yaml` | fixes to dblp, and the dblp id of every person |
| `data/authors.csv` | one line per person: name, papers, co-authors, group |
| `data/papers.csv` | one line per paper |
| `data/layout.json` | positions of the circles (kept between builds) |
| `docs/index.html`, `docs/atlas.js` | the web page (served by GitHub Pages) |
| `docs/exchange.json` | all data in the shared format of the conference atlases |
| `tools/` | the scripts below |

## Building it again

```
pip install -r requirements.txt
python3 tools/import_dblp.py dblp-iscas.tsv extra-iscas.tsv 1988 1989 ... 2026   # the papers
python3 tools/check_atlas.py           # are the data files correct?
python3 tools/build_atlas.py           # build docs/atlas.js, docs/exchange.json, data/*.csv, data/stats.json
python3 tools/build_atlas.py --layout  # the same, with new positions for everyone
```

The page uses [vis-network](https://visjs.github.io/vis-network/) for the drawing.

## Visit counter

The page counts visits with [GoatCounter](https://www.goatcounter.com/). It sets no cookies and
stores no personal data: only the page, the site a visitor came from, the country, the browser
and the screen size.
