# Motorized bench vise: agent notes

## Dates

At the start of a session, run `date +%F` and use that for every date you write: docs, issue and pull request text, ADR status lines, notes.

- Never write a date from memory or by adding a day. If a file needs a date and you have not run `date` this session, run it first.
- Check an existing date before copying it. A date in a neighboring file may be wrong.

## Project map

No nested `AGENTS.md` files yet, so this file covers every folder.

| Folder | Role | Notes |
|--------|------|-------|
| `idea.md` | owner's note | The original idea. Do not rewrite it |
| `*.png` | reference photos | The AliExpress vise. The one with dimensions is the source for sizes |
| `README.md` | `docs` | Public front page. Keep it in step with concept v3 |
| `docs/research/` | `docs` | Prior-art research (`report.md`), scores and Venn diagram |
| `docs/pricing/` | `docs` | Parts cost and selling price estimate |
| `docs/grippy/` | `docs` | Later direction: voice-controlled helping hand |
| `docs/motorized-bench-vise/` | `docs` | Drawings. `concept-v1.svg` is the first sketch |
| `docs/motorized-bench-vise/concept-v2/` | `docs` | Older concept with a taller pod. Kept for comparison |
| `docs/motorized-bench-vise/concept-v3/` | `docs` | Current concept. `draw.py` generates every SVG there |
| `tool/` | tooling | Checked edit tool |

## Shared skills

Before writing docs or drawing labels that people read, load `antislop:antislop` in **during** mode, plus `antislop:antislop-copywriting` and `antislop:antislop-human`.

## Harness: Claude

Never write `python3 - <<'EOF' … str.replace … EOF` (or similar throwaway scripts) to change files. They do nothing when the text is missing, half-apply a batch, and waste tokens and permission prompts.

Use the checked edit tool at `tool/edit.py` (Python 3 standard library only). It checks every edit first and writes nothing unless all of them pass.

```bash
python3 tool/edit.py replace FILE --old TEXT --new TEXT [--all] [--expect N] [--within START [END]] [--dry-run]
python3 tool/edit.py apply [SPEC.json] [--dry-run]    # JSON list on stdin if no file
python3 tool/edit.py section FILE --start MARK --end MARK --new-file NEW.md
python3 tool/edit.py stash FILE...
python3 tool/edit.py restore FILE...
```

- **Several edits that must all apply or none:** `python3 tool/edit.py apply` with a JSON list (one `"file"`, `"old"`, `"new"` per entry; add `"all": true` or `"expect": N` when more than one match is meant).
- **A change limited to one region:** `replace` with `--within "START" "END"`.
- **Replace a whole markdown section from a file:** `section`.
- **A temporary change you must undo:** `stash`, change, run, then `restore`.
- Add `--dry-run` to see the diff first. Use `--old=-1` (with `=`) when the text starts with a dash.
- Text with several lines or quotes goes in a file (`--old-file`, `--new-file`) or in the JSON, never in shell quoting.
- Changing the tool itself? Run `python3 -m unittest tool/edit_test.py` from the workspace root after copying `edit_test.py` next to it.

## Harness: Cursor

- **One exact change:** use the native Edit tool. It is the simplest.
- **Same change in many places, or several edits that must all apply or none:** `python3 tool/edit.py apply` (same contract as under Harness: Claude).
- **A change limited to one region, or a whole section swap:** `tool/edit.py` `replace` / `section`.
- Do not invent a second edit script. Use `tool/edit.py` installed by `project-agents-md`.

## Workspace notes

- Change `draw.py` and run it again. Never hand-edit the SVGs it writes.
- Label sizes as measured from the photo, taken from the listing, or assumed. Nothing has been measured on a real vise yet.
- `docs/research/idea.md` is frozen for the overlap check. New directions go in a new file.
- The GitHub repo is public: `masgari/motorized-small-bench-vise`. Never commit or push unless the owner asks.
