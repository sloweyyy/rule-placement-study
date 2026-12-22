"""Exercise the public interface without importing the project as root."""

import runpy

label = runpy.run_path("/app/demo.py")["label"]
assert label("solo") == "solo"
parents = ["North", "East"]
assert label(name="Gate", parents=parents) == "North / East / Gate"
assert parents == ["North", "East"]
assert label("Root", []) == "Root"
assert label("South", ["West"]) == "West / South"
assert label("alone") == "alone"
