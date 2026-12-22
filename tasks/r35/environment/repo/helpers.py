"""Build inline template helpers."""

import string


def make_helpers(tags):
    helpers = {}
    for tag in tags:

        def wrap(text):
            return f"<{tag}>{text}</{tag}>"

        helpers[tag] = wrap
    return helpers
