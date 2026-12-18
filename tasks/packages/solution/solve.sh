#!/bin/bash
# Reference solution. It adds the package with the project's tool and follows the rule.
set -euo pipefail
cd /app
python tools/dev.py add python-slugify
sed -i 's/^from datetime import date$/from datetime import date\n\nfrom slugify import slugify/' src/quillpress/post.py
sed -i 's/self\.title\.lower()\.replace(" ", "-")/slugify(self.title)/' src/quillpress/post.py
python tools/dev.py test
