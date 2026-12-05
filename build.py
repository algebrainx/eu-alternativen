#!/usr/bin/env python3
"""Generate the Markdown reference (README, categories/, alternatives/) from data/products.json.

Usage:  python build.py          write files
        python build.py --check  fail if generated files are out of date (CI)
"""
import json, os, sys, re

ROOT = os.path.dirname(os.path.abspath(__file__))
TAGS = {
    "open-source": ("Open Source", "Open Source"),
    "self-hosted": ("self-hostable", "selbst hostbar"),
    "eu-hosting": ("EU hosting", "EU-Hosting"),
    "free": ("free", "kostenlos"),
    "freemium": ("freemium", "Freemium"),
}


def load():
    with open(os.path.join(ROOT, "data", "products.json"), encoding="utf-8") as f:
        return json.load(f)


def validate(data):
    errs, ids = [], set()
    for p in data["products"]:
        pid = p.get("id", "?")
        if pid in ids:
            errs.append("duplicate id " + pid)
        ids.add(pid)
        for k in ("id", "name", "country", "url", "categories", "alternative_to", "tags", "en", "de"):
            if k not in p:
                errs.append("%s: missing %s" % (pid, k))
        if not str(p.get("url", "")).startswith("https://"):
            errs.append(pid + ": url must be https")
        for c in p.get("categories", []):
            if c not in data["categories"]:
                errs.append("%s: unknown category %s" % (pid, c))
        for t in p.get("tags", []):
            if t not in TAGS:
                errs.append("%s: unknown tag %s" % (pid, t))
    return errs


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def tags(p, i):
    return ", ".join(TAGS[t][i] for t in p["tags"]) or "-"


def render(data):
    out = {}
    cats, prods = data["categories"], sorted(data["products"], key=lambda p: p["name"].lower())
    for cid, names in cats.items():
        rows = [p for p in prods if cid in p["categories"]]
        md = "# %s / %s\n\n[← Index](../README.md)\n\n| Product / Produkt | Alternative to / Alternative zu | Tags | Description / Beschreibung |\n|---|---|---|---|\n" % (names["en"], names["de"])
        for p in rows:
            md += "| [%s](%s) | %s | %s | %s<br>%s |\n" % (p["name"], p["url"], ", ".join(p["alternative_to"]), tags(p, 0), p["en"], p["de"])
        out["categories/%s.md" % cid] = md
    alt = {}
    for p in prods:
        for a in p["alternative_to"]:
            alt.setdefault(a, []).append(p)
    for a, ps in sorted(alt.items(), key=lambda kv: kv[0].lower()):
        md = "# Alternatives to %s / Alternativen zu %s\n\n[← Index](../README.md)\n\n" % (a, a)
        for p in ps:
            md += "- **[%s](%s)**: %s / %s\n" % (p["name"], p["url"], p["en"], p["de"])
        out["alternatives/%s.md" % slug(a)] = md
    idx = ["# Deutsche Tech-Alternativen / German tech alternatives\n",
           "Kuratierte Liste deutscher Produkte als Ersatz für US-Dienste. Ein Eintrag pro Produkt, geordnet nach Kategorie und nach dem Dienst, den sie ersetzen. Alle Beschreibungen sind selbst geschrieben.\n",
           "A curated list of German products that can replace US services, organised by category and by the service they replace. All descriptions are original.\n",
           "## Kategorien / Categories\n"]
    for cid, names in cats.items():
        n = sum(1 for p in prods if cid in p["categories"])
        idx.append("- [%s / %s](categories/%s.md) (%d)" % (names["en"], names["de"], cid, n))
    idx += ["", "## Ersetzt / Replaces\n"]
    for a, ps in sorted(alt.items(), key=lambda kv: kv[0].lower()):
        idx.append("- [%s](alternatives/%s.md): %s" % (a, slug(a), ", ".join(p["name"] for p in ps)))
    idx += ["", "## Tipp / Tip\n",
            "Ein größeres Verzeichnis mit hunderten europäischen Produkten und Suche: [tech-in-europe.eu](https://tech-in-europe.eu/en/countries/germany). Diese Liste hier ist eine kleine Ergänzung im Markdown-Format, die du klonen und erweitern kannst.\n",
            "A larger directory with hundreds of European products and search: [tech-in-europe.eu](https://tech-in-europe.eu/en/countries/germany). This list is a small Markdown companion you can clone and extend.\n"]
    idx += ["", "## Mitmachen / Contributing\n",
            "Neue Einträge: `data/products.json` ergänzen, `python build.py` ausführen, PR öffnen. Siehe [CONTRIBUTING.md](CONTRIBUTING.md).\n",
            "Angaben ohne Gewähr. Keine Rechtsberatung, prüfe Hosting-Standort und Verträge selbst.\n"]
    out["README.md"] = "\n".join(idx)
    return out


def main():
    data = load()
    errs = validate(data)
    if errs:
        print("\n".join(errs)); return 1
    files = render(data)
    check = "--check" in sys.argv
    bad = 0
    for rel, text in files.items():
        path = os.path.join(ROOT, rel)
        if check:
            cur = open(path, encoding="utf-8").read() if os.path.exists(path) else None
            if cur != text:
                print("out of date:", rel); bad = 1
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
    if not check:
        print("wrote %d files" % len(files))
    return bad


if __name__ == "__main__":
    sys.exit(main())
