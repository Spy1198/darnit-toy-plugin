# darnit-toyhygiene

A toy, three-control compliance standard packaged as a third-party
[darnit](https://github.com/darnitdevorg/darnit) plugin. I built it as a newcomer,
from darnit's plugin docs, to find where the docs help and where they don't.
See [FRICTION_LOG.md](FRICTION_LOG.md) for what I hit.

| Control | Requirement | How it is checked |
|---|---|---|
| TPH-01 | SECURITY.md exists | `file_exists` with `existence = true` (presence is the whole requirement) |
| TPH-02 | Every line in `requirements*.txt` pins with `==` | `exec` of `grep`; exit 1 (no unpinned line) is PASS, exit 0 is FAIL |
| TPH-03 | At least one `test_*.py` / `*_test.py` is tracked | `exec` of `git ls-files` plus a CEL `expr` with `expr_decides = true` |

Each control ends with a `manual` step, so a check that cannot conclude shows
the reviewer what to look at instead of passing.

## AI disclosure

This plugin and `FRICTION_LOG.md` were produced by Claude Code (an AI agent) working from the darnit docs only, in an unattended session on 16 Dec 2026, then checked by a separate review pass. See the note at the top of the friction log.
