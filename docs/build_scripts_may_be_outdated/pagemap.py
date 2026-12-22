"""Read the rendered PDF, locate every contents entry, figure and table, and
emit the real page numbers (decimal for the body, Roman for front matter)."""
import re, subprocess, json, sys

PDF = sys.argv[1]
n_pages = int(re.search(r"Pages:\s+(\d+)",
               subprocess.run(["pdfinfo", PDF], capture_output=True, text=True).stdout).group(1))

pages = []
for i in range(1, n_pages + 1):
    txt = subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-layout", PDF, "-"],
                         capture_output=True, text=True).stdout
    pages.append(re.sub(r"[ \t]+", " ", txt))

# body page 1 = the physical page carrying the Chapter 1 title
body_start = next(i for i, t in enumerate(pages, 1)
                  if re.search(r"^\s*Chapter 1\s*$", t, re.M)
                  and re.search(r"^\s*Introduction\s*$", t, re.M))

ROMAN = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii"]


def label_for(phys):
    if phys >= body_start:
        return str(phys - body_start + 1)
    # front matter: Roman numbering starts on the acknowledgement page
    fm_start = next(i for i, t in enumerate(pages, 1) if "ACKNOWLEDGEMENT" in t)
    return ROMAN[phys - fm_start] if phys >= fm_start else ""


def find(pattern, start=1, flags=re.M):
    rx = re.compile(pattern, flags)
    for i in range(start, n_pages + 1):
        if rx.search(pages[i - 1]):
            return i
    return None


out = {"body_start": body_start, "pages": n_pages, "toc": {}, "figs": {}, "tabs": {}}

# ── front matter anchors
for key, pat in [("ack", r"ACKNOWLEDGEMENT"), ("abs", r"^\s*ABSTRACT\s*$"),
                 ("toc", r"TABLE OF CONTENTS"), ("lof", r"LIST OF FIGURES"),
                 ("lot", r"LIST OF TABLES"), ("abbr", r"^\s*ABBREVIATIONS\s*$")]:
    pg = find(pat)
    out["toc"][key] = label_for(pg) if pg else ""

# ── chapters
CH = {1: "Introduction", 2: "Background Study", 3: "Design and Development Process",
      4: "Implementation, Results and Analysis",
      5: "Individual Contribution, Teamwork and Reflection",
      6: "Conclusion and Future Scope"}
for n in CH:
    pg = find(rf"^\s*Chapter {n}\s*$", body_start)
    out["toc"][f"ch{n}"] = label_for(pg) if pg else ""

# ── sections: match "N.M Title" at the start of a line
SEC = re.compile(r"^\s*(\d\.\d)\s+\S", re.M)
seen = {}
for i in range(body_start, n_pages + 1):
    for m in SEC.finditer(pages[i - 1]):
        k = m.group(1)
        if k not in seen:
            seen[k] = label_for(i)
out["toc"].update({f"s{k}": v for k, v in seen.items()})

# ── references and appendices
pg = find(r"^\s*REFERENCES\s*$", body_start)
out["toc"]["refs"] = label_for(pg) if pg else ""
pg = find(r"^\s*Appendix I\s*$", body_start)
out["toc"]["appx"] = label_for(pg) if pg else ""

# ── figure and table captions
for i in range(body_start, n_pages + 1):
    for m in re.finditer(r"Fig\.\s(\d\.\d):", pages[i - 1]):
        out["figs"].setdefault(m.group(1), label_for(i))
    for m in re.finditer(r"Table\s((?:\d\.\d)|(?:[IV]+\.\d)):", pages[i - 1]):
        out["tabs"].setdefault(m.group(1), label_for(i))

print(json.dumps(out, indent=1))
