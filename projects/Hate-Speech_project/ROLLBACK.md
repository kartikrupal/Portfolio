# 🔄 Project Rollback Guide

If any logic modification, training test, or code change does not perform as expected, you can restore previous states instantly.

## Quick Rollback to Original State

To revert `app.py` and `templates/index.html` back to the exact pristine state prior to these improvements, run:

```bash
python rollback.py restore v1_original
```

## Available Commands

| Command | Action |
|---|---|
| `python rollback.py list` | List all saved snapshots |
| `python rollback.py create <name>` | Save current working code as a new named snapshot |
| `python rollback.py restore <name>` | Overwrite current code with snapshot `<name>` |
| `python rollback.py restore v1_original` | **Instant rollback** to the initial code |

## Saved Snapshots
- `v1_original`: The original untouched `app.py` and `templates/index.html`.
