# astrogibbon.github.io

The website of [PanoStitch](https://github.com/AstroGibbon363/panostitch): https://astrogibbon.github.io

Served by GitHub Pages straight from the `main` branch: whatever is pushed here is online a minute later.

| File | What it is |
|---|---|
| `build.py` | All the texts, in English, Czech, German, Spanish, French and Polish |
| `template.html` | The layout of the page, with `{{name}}` where a text goes |
| `style.css` | Colours, fonts and spacing |
| `images/` | The pictures |
| `index.html`, `cs/`, `de/`, `es/`, `fr/`, `pl/` | The pages themselves, **written by `build.py`**; don't edit them by hand |

## Changing something

1. Change a text in `build.py` (every language has its own block), the layout in `template.html`, or the look in `style.css`.
2. Run `python3 build.py` (Python 3, nothing else needed). It writes the six pages.
3. Open `index.html` in a browser to check, then commit and push.

A new release needs nothing: the download button always asks GitHub for the latest release.
Only the manual and changelog links point at a fixed version (`TAG` at the top of `build.py`).
