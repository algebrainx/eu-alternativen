# Contributing / Mitmachen

1. Add an entry to `data/products.json` (fields: id, name, country, url, categories, alternative_to, tags, en, de).
2. Write the descriptions yourself. Do not copy text from other directories.
3. Run `python build.py` and commit the generated files.
4. `python -m unittest discover -s tests` must pass. CI also runs `python build.py --check`.

Only list products you can verify (company location, hosting). Mark gaps honestly.
