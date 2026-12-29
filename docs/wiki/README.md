# User guides

The pages of this folder are the user documentation, published with MkDocs at <https://mmornati.github.io/home-assistant-csnet-home>. This file itself is only for contributors.

- The order and titles of the pages are in the `nav` of `mkdocs.yml`: a new page has to be added there.
- Links between pages are relative (`Sensors-Reference.md#water-pressure`).
- Images are in `docs/images/`. Use screenshots without personal data.
- A change users can see updates the matching page in the same pull request. Release notes (`docs/release-notes.md`) are written at release time.

Check the site as CI builds it:

```bash
pip install -r docs/requirements.txt
mkdocs build --strict
```

`--strict` fails on a broken link between pages.
