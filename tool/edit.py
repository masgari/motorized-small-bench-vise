#!/usr/bin/env python3
"""Checked, all-or-nothing text edits, so nobody writes a throwaway script.

An inline `python3 - <<EOF` with str.replace does nothing when the text is not
there, and half-applies a batch when the second edit fails. This tool refuses
instead: every edit is checked first, and nothing is written unless all pass.

  python3 tool/edit.py replace FILE --old TEXT --new TEXT [--all] [--expect N]
                                    [--within START [END]] [--dry-run]
  python3 tool/edit.py replace FILE --old-file A.txt --new-file B.txt
  python3 tool/edit.py section FILE --start MARK --end MARK --new-file NEW.md
  python3 tool/edit.py apply [SPEC.json] [--dry-run]    (JSON on stdin if no file)
  python3 tool/edit.py stash FILE...     copy FILE aside before a temporary change
  python3 tool/edit.py restore FILE...   put the copy back and drop it

Write `--old=-1` (with the equals sign) when the text starts with a dash.

`apply` takes a JSON list. Each entry has "file" and either
  {"old": "...", "new": "...", "all": false, "expect": 1, "within": ["START", "END"]}
or
  {"section": {"start": "## A", "end": "## B"}, "new": "..."}   (START up to END)
Later entries see the result of earlier ones on the same file.
"""

import argparse
import difflib
import hashlib
import json
import os
import shutil
import sys
import tempfile


class Refused(Exception):
    """A check failed; nothing is written."""


def read(path):
    try:
        with open(path, encoding="utf-8", newline="") as handle:
            return handle.read()
    except OSError as error:
        raise Refused(f"{path}: cannot read ({error.strerror})")


def write(path, text):
    folder = os.path.dirname(os.path.abspath(path))
    handle, temp = tempfile.mkstemp(dir=folder, prefix=".edit-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as out:
            out.write(text)
        shutil.copymode(path, temp)
        os.replace(temp, path)
    except BaseException:
        if os.path.exists(temp):
            os.remove(temp)
        raise


def line_of(text, index):
    return text.count("\n", 0, index) + 1


def region(path, text, marks):
    """Return (start, end) offsets between two markers; the end marker is excluded."""
    if not marks:
        return 0, len(text)
    start_mark, end_mark = (list(marks) + [None])[:2]
    start = text.find(start_mark)
    if start < 0:
        raise Refused(f"{path}: start marker not found: {start_mark!r}")
    if end_mark is None:
        return start, len(text)
    end = text.find(end_mark, start + len(start_mark))
    if end < 0:
        raise Refused(f"{path}: end marker not found after the start: {end_mark!r}")
    return start, end


def apply_edit(edit, text):
    """Return (new_text, summary) for one edit on the file's current text."""
    path = edit["file"]
    new = edit.get("new")
    if new is None:
        raise Refused(f"{path}: an edit needs \"new\"")

    if "section" in edit:
        marks = edit["section"]
        if not marks.get("start"):
            raise Refused(f"{path}: a section needs a \"start\" marker")
        start, end = region(path, text, [marks["start"], marks.get("end")])
        return text[:start] + new + text[end:], f"{path}: replaced lines {line_of(text, start)}-{line_of(text, end)}"

    old = edit.get("old")
    if not old:
        raise Refused(f"{path}: an edit needs a non-empty \"old\"")
    if old == new:
        raise Refused(f"{path}: \"old\" and \"new\" are the same, nothing to do")
    start, end = region(path, text, edit.get("within"))
    part = text[start:end]
    found = part.count(old)
    expect = edit.get("expect")
    if expect is None and not edit.get("all"):
        expect = 1
    if found == 0 or (expect is not None and found != expect):
        where = [line_of(text, start + i) for i in _positions(part, old)]
        scope = "in the chosen region" if edit.get("within") else "in the file"
        raise Refused(
            f"{path}: found {found} match(es) {scope}, expected {expect if expect is not None else 'at least 1'}"
            + (f" (lines {where})" if where else "")
        )
    first = line_of(text, start + part.index(old))
    return text[:start] + part.replace(old, new) + text[end:], f"{path}: replaced {found} match(es), first at line {first}"


def _positions(part, old):
    index = part.find(old)
    while index >= 0:
        yield index
        index = part.find(old, index + len(old))


def run(edits, dry_run):
    texts, original, notes, problems = {}, {}, [], []
    for number, edit in enumerate(edits, 1):
        path = edit.get("file")
        try:
            if not path:
                raise Refused(f"edit {number}: missing \"file\"")
            if path not in texts:
                original[path] = texts[path] = read(path)
            texts[path], note = apply_edit(edit, texts[path])
            notes.append(note)
        except Refused as error:
            problems.append(str(error))
    if problems:
        print("Refused, nothing was written:", *problems, sep="\n  ", file=sys.stderr)
        return 1
    for path, text in texts.items():
        if dry_run:
            sys.stdout.writelines(difflib.unified_diff(
                original[path].splitlines(True), text.splitlines(True), f"a/{path}", f"b/{path}"))
        elif text != original[path]:
            write(path, text)
    print(("Would change:" if dry_run else "Done:"), *notes, sep="\n  ")
    return 0


def stash_path(path):
    folder = os.environ.get("EDIT_STASH_DIR") or os.path.join(tempfile.gettempdir(), "edit-stash")
    key = hashlib.sha1(os.path.abspath(path).encode()).hexdigest()[:12]
    return os.path.join(folder, f"{key}-{os.path.basename(path)}")


def stash(paths, force):
    for path in paths:
        read(path)
        copy = stash_path(path)
        if os.path.exists(copy) and not force:
            raise Refused(f"{path}: already stashed. Restore it first, or pass --force to overwrite the copy")
        os.makedirs(os.path.dirname(copy), exist_ok=True)
        shutil.copy2(path, copy)
        print(f"stashed {path}")


def restore(paths):
    for path in paths:
        copy = stash_path(path)
        if not os.path.exists(copy):
            raise Refused(f"{path}: nothing stashed for this file")
        shutil.copy2(copy, path)
        os.remove(copy)
        print(f"restored {path}")


def text_arg(args, name):
    value, from_file = getattr(args, name), getattr(args, f"{name}_file")
    if from_file:
        return read(from_file)
    return value


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    one = sub.add_parser("replace")
    one.add_argument("file")
    one.add_argument("--old")
    one.add_argument("--old-file", dest="old_file")
    one.add_argument("--new")
    one.add_argument("--new-file", dest="new_file")
    one.add_argument("--all", action="store_true")
    one.add_argument("--expect", type=int)
    one.add_argument("--within", nargs="+", metavar="MARK")
    one.add_argument("--dry-run", action="store_true")

    part = sub.add_parser("section")
    part.add_argument("file")
    part.add_argument("--start", required=True)
    part.add_argument("--end")
    part.add_argument("--new")
    part.add_argument("--new-file", dest="new_file")
    part.add_argument("--dry-run", action="store_true")

    many = sub.add_parser("apply")
    many.add_argument("spec", nargs="?")
    many.add_argument("--dry-run", action="store_true")

    keep = sub.add_parser("stash")
    keep.add_argument("files", nargs="+")
    keep.add_argument("--force", action="store_true")

    back = sub.add_parser("restore")
    back.add_argument("files", nargs="+")

    args = parser.parse_args(argv)
    try:
        if args.command == "replace":
            edit = {"file": args.file, "old": text_arg(args, "old"), "new": text_arg(args, "new"),
                    "all": args.all, "expect": args.expect, "within": args.within}
            return run([edit], args.dry_run)
        if args.command == "section":
            edit = {"file": args.file, "new": text_arg(args, "new"),
                    "section": {"start": args.start, "end": args.end}}
            return run([edit], args.dry_run)
        if args.command == "apply":
            raw = read(args.spec) if args.spec else sys.stdin.read()
            try:
                spec = json.loads(raw)
            except json.JSONDecodeError as error:
                raise Refused(f"spec is not valid JSON: {error}")
            edits = spec["edits"] if isinstance(spec, dict) and "edits" in spec else spec
            if not isinstance(edits, list):
                raise Refused("spec must be a JSON list of edits")
            return run(edits, args.dry_run)
        if args.command == "stash":
            stash(args.files, args.force)
        else:
            restore(args.files)
        return 0
    except Refused as error:
        print(f"Refused: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
