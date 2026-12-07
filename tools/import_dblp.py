"""Write the ISCAS programme files from dblp (only this atlas has this tool).

ISCAS has a thousand or more papers a year, so the papers are not copied by hand: they come from dblp
(https://dblp.org/db/conf/iscas/), which lists every paper of the proceedings with its authors,
and gives every author a *dblp person id* ("pid"). Two people with the same name have different
pids (dblp prints them "Gang Li 0015", "Gang Li 0001"), so the pid tells people apart better than
the name.

Input: a text file with one line per dblp record, fields separated by a TAB:
    year, dblp key, dblp type, title, authors, pages, doi [, crossref]
where authors are "Name#pid" joined by ";". It is made from the dblp XML dump
(https://dblp.org/xml/, records with crossref conf/iscas/<year>), the same form as the dblp search API gives.

Run:  python3 tools/import_dblp.py dblp-iscas.tsv 1993 1994 ... 2026
It writes data/programs/iscas<year>.txt for the years named, and the dblp ids of all people
at the end of data/people.yaml (after the line "# dblp ids, written by tools/import_dblp.py").

How a person is written in a programme file: "Gang Li {Gang Li Dblpgcxccffyfb}".
The page shows the name as dblp prints it, without the number ("Gang Li").
The part in braces is the person's id: the name plus the dblp pid written in letters
(digits 0-9 -> a-j, "/" -> x, "-" -> y). So every dblp person is exactly one circle:
two people with one name are never joined, and one person is never split.
Panels ("... (panel session)", "Panel: ...") are written as @panel and keynotes ("Keynote: ...")
as @keynote: shown, but not counted as papers (dblp lists almost none for ISCAS).
Records with no authors (front matter, the proceedings themselves) are left out.

More input files may follow the first one: rows of the same form for papers of the ISCAS proceedings
that dblp lacks (found in the one-time completeness check against OpenAlex and Crossref; their key is
"doi:<doi>"). There an author may have no dblp id ("Name#"): such a person is written by name only.
Their type "Invited Talk" is written as @invited (an invited talk printed in the proceedings, not a paper),
"Tutorial" as @talk.
"""
import collections
import html
import pathlib
import re
import sys

from atlas_lib import DATA, PROGRAMS, name_key, title_key

MARK = "# dblp ids, written by tools/import_dblp.py (do not edit by hand below this line)"
KEYNOTE = re.compile(r"^keynote\b", re.I)                       # "Keynote: ..."
PANEL = re.compile(r"\(panel[^)]*\)|^panel\b", re.I)            # "(panel session)", "Panel: ..."
SUFFIX = re.compile(r"\s+\d{4}$")          # dblp homonym number: "Gang Li 0015"


def code(pid):
    out = []
    for c in pid.lower():
        if c.isdigit():
            out.append("abcdefghij"[int(c)])
        elif c.isalpha():
            out.append(c)
        elif c == "/":
            out.append("x")
        else:
            out.append("y")
    return "Dblp" + "".join(out)


def clean_title(t):
    t = html.unescape(t).strip().replace("|", "/")
    t = re.sub(r"\s+", " ", t)
    if t.endswith(".") and not t.endswith(".."):
        t = t[:-1]
    if t[:1] in "@#":
        t = "​" + t     # a title may not start like a command or a comment
    return t


def main():
    srcs = [pathlib.Path(a) for a in sys.argv[1:] if not a.isdigit()]
    years = {int(y) for y in sys.argv[1:] if y.isdigit()}
    rows = collections.defaultdict(list)
    skipped = collections.Counter()
    skipped_other = collections.Counter()
    pid_of = {}                                   # person id in the atlas -> dblp pid
    lines = [l for s in srcs for l in s.read_text(encoding="utf-8").splitlines() if l.strip()]
    extra = collections.Counter()
    # one id per dblp person, even when papers print the name in two ways:
    # the id is made from the spelling used most often
    # (dblp's own records first: a name printed with initials in an added item never names the person)
    spellings = collections.defaultdict(collections.Counter)
    for added in (False, True):
        for line in lines:
            if line.split("\t")[1].startswith("doi:") != added:
                continue
            for a in html.unescape(line.split("\t")[4]).split(";"):
                name, _, pid = a.rpartition("#")
                if pid and (not added or pid not in spellings):
                    spellings[pid][SUFFIX.sub("", name).strip()] += 1
    main_name = {pid: sorted(c.items(), key=lambda x: (-x[1], x[0]))[0][0] for pid, c in spellings.items()}
    for line in lines:
        f = line.split("\t")
        if len(f) not in (7, 8):
            raise SystemExit(f"bad line: {line[:80]}")
        year, key, typ, title, authors, pages, doi = f[:7]
        crossref = f[7] if len(f) == 8 else ""
        year = int(year)
        if year not in years or typ == "Editorship":
            continue
        if crossref and not re.fullmatch(r"conf/iscas/\d{4}", crossref):
            skipped_other[crossref] += 1     # not the ISCAS proceedings
            continue
        people = []
        for a in html.unescape(authors).split(";"):
            if not a:
                continue
            name, _, pid = a.rpartition("#")
            shown = SUFFIX.sub("", name).strip()
            if not pid:                       # not in dblp: the name as printed
                people.append(shown)
                continue
            full = f"{main_name[pid]} {code(pid)}"
            people.append(f"{shown} {{{full}}}")
            pid_of[name_key(full)] = pid
        if not people:
            skipped[year] += 1
            continue
        m = re.match(r"\d+", pages or "")
        if key.startswith("doi:"):
            extra[year] += 1
        rows[year].append((int(m.group()) if m else 10 ** 6, key, clean_title(title), people, doi, typ))
    for year in sorted(rows):
        only_added = extra[year] == len(rows[year])
        lines = [f"# ISCAS {year}",
                 "# source: https://dblp.org/db/conf/iscas/",
                 "#   (dblp XML dump https://dblp.org/xml/ of 2026-12-04, read 2026-12-07)",
                 "# All papers of the proceedings as dblp lists them, in the order of their first pages.",
                 "# GAP: no sessions or session chairs (dblp lists the papers only); panels and keynotes are marked @panel / @keynote.",
                 f"# Left out: {skipped[year]} records with no authors."]
        if only_added:     # dblp does not list this symposium at all
            lines[1:4] = ["# source: the IEEE records of the proceedings (DOI 10.1109/ISCAS.<year>.*) in OpenAlex",
                          "#   (https://api.openalex.org, read 2026-12-07) and Crossref (https://api.crossref.org); dblp does not list this year",
                          "# All papers of the proceedings with their authors as printed, in the order of their first pages;",
                          "#   an author is joined to a dblp person only when exactly one fits (otherwise written by name only).",
                          "# GAP: no sessions or session chairs."]
            del lines[6]
        elif extra[year]:
            lines.insert(3, f"#   + {extra[year]} items of the proceedings that dblp lacks, from OpenAlex and Crossref (IEEE DOI records,"
                            " read 2026-12-07); authors not in dblp are written by name only")
        seen, body = set(), []
        for art, key, title, people, doi, typ in sorted(rows[year]):
            tk = title_key(title)
            if tk in seen:     # dblp lists a few papers twice (two records, one paper)
                lines.append(f"# dblp lists this paper twice, kept once: {title}")
                continue
            seen.add(tk)
            kind = ("@invited " if typ == "Invited Talk" else "@talk " if typ == "Tutorial" else "@panel " if PANEL.search(title)
                    else "@keynote " if KEYNOTE.search(title) else "")
            body.append(f"{kind}{title} | {'; '.join(people)}")
        lines += body
        (PROGRAMS / f"iscas{year}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"iscas{year}.txt: {len(body)} items")
    # dblp ids of every person in every programme file (old years too)
    path = DATA / "people.yaml"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    head = text.split(MARK)[0].rstrip() + "\n\n"
    old = {}
    for m in re.finditer(r"- \{id: (name:[a-z0-9-]+), dblp: \"([^\"]+)\"\}", text.split(MARK)[1] if MARK in text else ""):
        old[m.group(1)] = m.group(2)
    old.update(pid_of)
    used = set()
    for p in PROGRAMS.glob("iscas*.txt"):
        for m in re.finditer(r"\{([^}]+)\}", p.read_text(encoding="utf-8")):
            used.add(name_key(m.group(1)))
    body = [f"  - {{id: {k}, dblp: \"{old[k]}\"}}" for k in sorted(used) if k in old]
    if "info:" not in head:
        head += "info:\n"
    path.write_text(head + MARK + "\n" + "\n".join(body) + "\n", encoding="utf-8")
    print(f"people.yaml: {len(body)} dblp ids")
    for c, n in sorted(skipped_other.items()):
        print(f"left out (not the ISCAS proceedings): {c}: {n}")


if __name__ == "__main__":
    main()
