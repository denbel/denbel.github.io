# denbel.github.io

This is the personal academic website of Prof. Dr. Denis Belomestny. It runs on GitHub Pages as five static HTML pages with local fonts, CSS and JavaScript. No build is required to view it. To preview changes, open `index.html` in a browser.

## Updating the bibliography

1. Edit `pubdata.bib`. Use a unique key and braced values as in the existing entries. Start each entry on a new line. Include an author, title, year and DOI or URL. Use `@misc` with an arXiv eprint number for a preprint. Replace that entry with the published record when available.
2. Run `python3 _tools/build_publications.py` from the repository root. It uses the Python standard library. The script supports the braced-field BibTeX conventions and TeX accents used here. It groups entries by year, displays preprints last within each year and keeps the file order within each group. List newer items first.
3. Review and commit `pubdata.bib`, `Publications.html` and `index.html` together. The generator updates only the marked sections. The homepage features the first linked journal article, preprint and conference paper.

## Checking changes

- On both a narrow screen and a desktop, open each page and confirm the current navigation item. On a phone, toggle the menu and press Escape with the menu open.
- In Publications, combine a search and year with a type. Clear the filters, expand a BibTeX citation, and test the download. Clipboard support depends on browser permissions. The text is also selectable.
- Disable JavaScript and confirm the navigation and complete bibliography remain accessible.

The DM Sans and Lora font files are distributed under their respective SIL Open Font Licenses in `fonts/`.

## Publishing design changes

Edit `css/main.css` or `site.js`, then run `python3 _tools/version_assets.py`. Commit the source, the new content-named files and the updated HTML together. Keep the previous release files available while browsers may still have the older HTML. A bibliography-only change does not require this step.

The canonical homepage is https://denbel.github.io/. After installation, `home-navigation.js` asks the browser to revalidate normal visits to `/` and `/index.html`. The worker passes through all other paths, including project sites. It does not store a separate cache or refresh open tabs. Browsers without service worker support use normal HTTP caching. Previously cached HTML must expire or be revisited before it can receive this behavior.
