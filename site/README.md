# Site tooling

Static site for the solutions in this repository. Everything uses the Python 3
standard library only. The site output goes to `docs/` (ready for GitHub Pages,
served from the `docs/` folder).

## Layout

- `site/build.py`: static site generator
- `site/import_package.py`: imports a solution article package
- `site/static/`: CSS, JS and favicon copied to `docs/assets/`
- `site/content/<num-slug>/article.md`: optional article per problem, with
  `assets/` (images and GIFs) and `extras/` (material that is not shown on the site)
- `docs/`: generated output. Do not edit by hand; it is wiped on every build.

## Build

```sh
python3 site/build.py
```

The build reads `README.md` (problem table), `LOG.md` (runtime and memory),
`kotlin/*.kt`, `python/*.py` and `site/content/`. It cleans `docs/` and writes the
whole site again. Output is deterministic and all links are relative, so the site
works at `/` and under a sub-path such as `/leetcode/`.

Problems without an article show the approach and complexity notes from the
solution file headers. If `site/content/0080-remove-duplicates-from-sorted-array-ii/article.md`
is missing, the build recreates a temporary placeholder (front matter
`placeholder: true`) from those notes. Placeholders are labelled "Solution notes"
and are not counted as deep-dive articles.

Articles use the built-in Markdown renderer (tables, fenced code, nested lists,
`> [!NOTE]` / `> **Tip:**` callouts). Set `SITE_MARKDOWN=lib` to use the optional
`markdown` package instead, if it is installed.

## Import a solution article package

```sh
python3 site/import_package.py 0080-remove-duplicates-from-sorted-array-ii /path/to/package-dir/
python3 site/import_package.py <num-slug> <package-dir> --dry-run    # show the plan only
python3 site/import_package.py <num-slug> <package-dir> --no-build   # skip the rebuild
```

The importer picks the main markdown file in the package and keeps only the
technical article. Sections such as a LinkedIn teaser, feed teaser, placement
guide, validation notes, image lists and metadata are moved to
`site/content/<num-slug>/extras/`. Image references (markdown, `<img>` tags and
bare file names) are rewritten to `assets/<file>`, the images are copied, any
placeholder is replaced, and the site is rebuilt.

Front matter keys used by the site: `title`, `description` (meta description),
`cover` (asset file name shown above the article), `placeholder`.

## Preview locally

```sh
python3 -m http.server 8000 --directory docs
```

Then open http://localhost:8000/.
