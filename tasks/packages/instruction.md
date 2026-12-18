The project in `/app` builds a static site. The address of a post comes from its title. This works badly for titles with
accents, punctuation or other scripts. For example, the title `Café Crème & Co` becomes `café-crème-&-co`, and
`Привет, мир` becomes `привет,-мир`.

Use the `python-slugify` package to make the address, so that these titles become `cafe-creme-co` and `privet-mir`. The
project does not use this package yet. A `slug` in the header of a post still wins.
