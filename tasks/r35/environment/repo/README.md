# Template helpers

`make_helpers(tags)` returns a dictionary keyed by tag name. Each value is a function
that wraps literal text in that tag. For example, the helper for `em` turns
`Hello` into `<em>Hello</em>`. The input tags are left unchanged.
