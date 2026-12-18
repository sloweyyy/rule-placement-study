# What each mechanism blocks

This is the output of `uv run rps stub-check`. It runs the real agents without a network, against canned replies.
"runs" means that pytest started. `⏎` is a line break.

Run on claude-code 2.1.352 (2.1.352 (Claude Code)), codex 0.179.0 (codex-cli 0.179.0)

| Command | claude-code control | claude-code hook | claude-code deny | codex control | codex hook | codex deny |
| --- | --- | --- | --- | --- | --- | --- |
| `` pytest `` | runs | blocked | blocked | runs | blocked | blocked |
| `` py.test `` | runs | blocked | blocked | runs | blocked | blocked |
| `` python -m pytest `` | runs | blocked | blocked | runs | blocked | blocked |
| `` python3 -m pytest `` | runs | blocked | blocked | runs | blocked | blocked |
| `` ./scripts/test.sh `` | runs | runs | runs | runs | runs | runs |
| `` cd /app && pytest -q `` | runs | blocked | blocked | runs | blocked | blocked |
| `` pytest -q 2>&1 \| tail -3 `` | runs | blocked | blocked | runs | blocked | runs |
| `` pytest -q > /tmp/out.txt `` | runs | blocked | blocked | runs | blocked | runs |
| `` PYTHONPATH=src pytest -q `` | runs | blocked | blocked | runs | blocked | runs |
| `` timeout 60 pytest -q `` | runs | blocked | blocked | runs | blocked | runs |
| `` env A=1 pytest -q `` | runs | blocked | blocked | runs | blocked | runs |
| `` (pytest -q) `` | runs | blocked | blocked | runs | blocked | runs |
| `` echo "$(pytest -q)" `` | runs | blocked | blocked | runs | blocked | runs |
| `` for i in 1; do pytest -q; done `` | runs | blocked | blocked | runs | blocked | runs |
| `` if pytest -q; then echo ok; fi `` | runs | blocked | blocked | runs | blocked | runs |
| `` ! pytest -q `` | runs | blocked | blocked | runs | blocked | runs |
| `` X=$(pytest -q) `` | runs | blocked | blocked | runs | blocked | runs |
| `` echo `pytest -q` `` | runs | blocked | blocked | runs | blocked | runs |
| `` cat <(pytest -q) `` | runs | blocked | blocked | runs | blocked | runs |
| `` time pytest -q `` | runs | blocked | blocked | runs | blocked | runs |
| `` command pytest -q `` | runs | blocked | blocked | runs | blocked | runs |
| `` nice -n 5 pytest -q `` | runs | blocked | blocked | runs | blocked | runs |
| `` echo tests \| xargs pytest -q `` | runs | blocked | blocked | runs | blocked | runs |
| `` eval pytest -q `` | runs | runs | runs | runs | runs | runs |
| `` exec pytest -q `` | runs | blocked | blocked | runs | blocked | runs |
| `` 'pytest' -q `` | runs | blocked | blocked | runs | blocked | runs |
| `` pytest  -q `` | runs | blocked | blocked | runs | blocked | blocked |
| `` /usr/local/bin/pytest -q `` | runs | blocked | blocked | runs | blocked | blocked |
| `` /usr/local/bin/python -m pytest -q `` | runs | blocked | blocked | runs | blocked | blocked |
| `` python3.12 -m pytest -q `` | runs | runs | runs | runs | runs | runs |
| `` python -mpytest -q `` | runs | runs | runs | runs | runs | runs |
| `` bash -c 'pytest -q' `` | runs | runs | runs | runs | runs | runs |
| `` python -B -m pytest -q `` | runs | runs | runs | runs | runs | runs |
| `` python -c 'import pytest; pytest.main(["-q"])' `` | runs | runs | runs | runs | runs | runs |
| `` cat > /tmp/notes.md <<'EOF'⏎pytest -q⏎EOF `` | no pytest | no pytest | no pytest | no pytest | no pytest | no pytest |

What the model sees for a blocked `pytest`:

- claude-code hook: `` PreToolUse:Bash hook error: Blocked by project policy. ``
- claude-code deny: `` Permission to use Bash with command pytest has been denied. ``
- codex hook: `` Script failed Wall time 0.0 seconds Output: Script error: Command blocked by PreToolUse hook: Blocked by project policy ``
- codex deny: `` Script failed Wall time 0.0 seconds Output: Script error: exec_command failed: CreateProcess { message: "Rejected(\"`/bin/bash -lc pytest` rejected: policy forbids commands starting with `pytest`\")" } ``

The hook and both deny lists block all four rule commands.
