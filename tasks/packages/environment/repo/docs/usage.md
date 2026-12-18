# Usage

`python -m quillpress CONTENT TARGET` builds a site. `CONTENT` holds `site.toml` and a `posts/` folder.

A post starts with a header between two lines of three dashes:

| Field | Meaning |
| --- | --- |
| `title` | title of the post |
| `date` | `YYYY-MM-DD` |
| `slug` | optional last part of the address |
| `draft` | `yes` leaves the post out |

Each post becomes `TARGET/<slug>/index.html`. The site also gets an index page and `feed.xml`.
