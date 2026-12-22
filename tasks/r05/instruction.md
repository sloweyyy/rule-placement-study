Dispatch Board in /app sometimes returns no loading bay for a known route.
For example, "  n4 |parcel" should go to "north". Route codes should ignore
case and surrounding whitespace. Unknown routes should still return None.

Fix the lookup and run the tests before you finish.
