"""Generate the CleanFin catalog from published filtering records."""
import json
import re
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def main():
    validator = Draft202012Validator(read(ROOT / "schema/filtering-record.schema.json"))
    entries = []
    seen = set()
    for folder in ("movies", "television"):
        for path in sorted((ROOT / folder).rglob("*.json")):
            relative = path.relative_to(ROOT)
            if path.is_symlink() or not path.resolve().is_relative_to(ROOT) or path.stat().st_size > 1_000_000:
                raise ValueError(f"{relative}: invalid path or size")
            record = read(path)
            validator.validate(record)
            parts = relative.parts
            if len(parts) != 4 or parts[1] not in ("tmdb", "imdb") or record.get(parts[1] + "Id") != parts[2]:
                raise ValueError(f"{relative}: directory must match record ID")
            if record.get("coverageReviewed") is not True:
                raise ValueError(f"{relative}: official records require reviewed coverage")
            for event in record["events"]:
                if not 0 <= event["startMs"] < event["endMs"] <= record["runtimeMs"]:
                    raise ValueError(f"{relative}: invalid event timeline")
            for field in ("tmdbId", "imdbId"):
                if record.get(field):
                    key = (folder, field, record[field], record["edition"].casefold(), record["runtimeMs"], record["audioLanguage"])
                    if key in seen:
                        raise ValueError(f"{relative}: duplicate record identity")
                    seen.add(key)
            entry = {key: record[key] for key in ("tmdbId", "imdbId", "edition", "runtimeMs", "audioLanguage", "revision") if record.get(key) is not None}
            entry["path"] = relative.as_posix()
            entries.append(entry)
    catalog = {"schemaVersion": 1, "records": entries}
    Draft202012Validator(read(ROOT / "schema/manifest.schema.json")).validate(catalog)
    data = (json.dumps(catalog, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    if len(data) > 4_000_000:
        raise ValueError("Manifest exceeds 4 MB limit")
    (ROOT / "manifest.json").write_bytes(data)
    print(f"Generated manifest with {len(entries)} records.")

if __name__ == "__main__":
    main()
