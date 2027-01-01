"""Audit an offline Pōwehi presentation checkout using Python's standard library."""
from pathlib import Path
from hashlib import sha256
import json
import runpy
import re

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    file = (ROOT / name).resolve()
    require(file.is_relative_to(ROOT) and file.is_file(), f"Missing or invalid path {name}")
    return file.read_bytes()


def digest(data):
    return sha256(data).hexdigest()


def check():
    api = runpy.run_path(str(ROOT / "Studio/identity.py"))
    name, when = api["read_state"](ROOT)
    spec = api["rules"](name, when, ROOT)
    index = json.loads(read("Changes/index.json"))
    require(index["commit"] == api["ORIGINAL"], "Different source revision")
    require(index["product"] == name and index["date"] == when, "Different product or date")
    require(digest(read("LICENSE")) == api["LICENCE"], "License changed")
    require(read("LICENSE") == read("Source/LICENSE"), "License copies disagree")
    require(api["notice"](name, when) == read("Source/PRIVATE-CHANGES.md"), "Notice drift")
    require(api["metadata"](name, when) == read("Identity.json"), "Identity drift")
    for image in (api["ICON"], api["SPIRAL"]):
        require(read("Studio/" + image) == read("Source/.private-identity/" + image), image)
    modules = api["native_files"](ROOT, name)
    for path, body in modules.items():
        require(body == read("Source/" + path), "Native module drift in " + path)
    records = index["changes"]
    require(sorted(record["file"] for record in records) == sorted(spec), "Source list drift")
    total = views = 0
    for record in records:
        path = record["file"]
        pairs = spec[path]
        require(record["edits"] == len(pairs), "Change count in " + path)
        total += len(pairs)
        lines = read("Changes/" + path + ".diff").decode().splitlines(keepends=True)
        require(lines[:2] == ["--- a/" + path + "\n", "+++ b/" + path + "\n"], path)
        require(all(re.fullmatch("[0-9a-f]{64}", record[k]) for k in
                    ("originalSHA256", "modifiedSHA256")), "Invalid hashes for " + path)
        require(record["originalSHA256"] != record["modifiedSHA256"], path)
        if record["fullView"]:
            views += 1
            local = read("Source/" + path)
            require(digest(local) == record["modifiedSHA256"], "Edited view drift in " + path)
            # Rebuild the original bytes in memory by reversing zero-context UI hunks.
            restored = local.decode().splitlines(keepends=True)
            patches = []
            i = 2
            while i < len(lines):
                match = re.fullmatch(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@\n", lines[i])
                require(match, "Invalid hunk in " + path)
                old_count = int(match[2] or 1)
                new_count = int(match[4] or 1)
                start = int(match[3]) - bool(new_count)
                i += 1
                removed = [line[1:] for line in lines[i:i+old_count] if line.startswith("-")]
                i += old_count
                added = [line[1:] for line in lines[i:i+new_count] if line.startswith("+")]
                i += new_count
                require(len(removed) == old_count and len(added) == new_count, "Hunk size in " + path)
                require(restored[start:start+new_count] == added, "Hunk mismatch in " + path)
                patches.append((start, new_count, removed))
            for start, count, original in reversed(patches):
                restored[start:start+count] = original
            previous = "".join(restored).encode()
            require(digest(previous) == record["originalSHA256"], "Original view drift in " + path)
            require(api["render_text"](previous, path, [old for old, _ in pairs],
                                      [new for _, new in pairs]) == local, "Rules differ in " + path)
    require((len(records), total, views, len(modules)) == (12, 45, 6, 2), "Archive coverage")
    integrity = json.loads(read("Archive.sha256.json"))
    for path, expected in integrity.items():
        require(digest(read(path)) == expected, "Snapshot drift in " + path)
    print(f"{name} | {len(integrity)} verified files | {total} UI edits in {len(records)} diffs")
    print(f"{views} desktop views round trip | {len(modules)} original modules | 2 icons | EUPL 1.2")


if __name__ == "__main__":
    check()
