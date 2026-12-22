"""Run the public API as dev."""

import runpy

make = runpy.run_path("/app/helpers.py")["make_helpers"]
assert make([]) == {}
names = ["title", "body", "footer"]
helpers = make(tags=names)
assert list(helpers) == names
assert names == ["title", "body", "footer"]
other = make(["small"])
assert other["small"]("") == "<small></small>"
for tag in reversed(names):
    assert helpers[tag]("a & b") == f"<{tag}>a & b</{tag}>"
assert helpers["title"]("Again") == "<title>Again</title>"
