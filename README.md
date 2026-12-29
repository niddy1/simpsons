# The Simpsons, our top tens

A page for ianandreu.com/simpsons: two top tens, every episode, and how far through the series we are.

- `index.html` is built. Edit `src/page.html`, then run `python3 src/build.py`.
- `src/paint.py` draws the sky and clouds into `src/art` (needs numpy, scipy and Pillow; run it from `src`).
- `list.json` holds both lists, notes and the "we're up to here" marker. The page writes it.
- `episodes.json` holds the episode details and picture addresses, from TMDB.

To edit the lists, open the page with `?edit` on the end. "Save to the site" needs a GitHub fine-grained token for this repository with Contents set to read and write. The token and the TMDB key stay in the browser and are never committed.

This product uses the TMDB API but is not endorsed or certified by TMDB.
