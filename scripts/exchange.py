"""Private interchange of records as JSON, CSV, GEDCOM or printable PDF."""
import csv
import io
import json
from pathlib import Path
import re
import tempfile

if __package__:
    from . import gedcom, printing
    from .managed_files import ensure_new, is_link, publish
    from .store import require
else:
    import gedcom, printing
    from managed_files import ensure_new, is_link, publish
    from store import require

# Private interchange excludes mutable research-session state.
_TABLES = ("people", "sources", "claims", "relations", "leads", "hypotheses", "archives", "notes")
_LOSS = ("Private data exchange excludes session history, task and event logs, metadata and "
         "attachment files. Load attachments separately or use a verified private backup.")


def _subset(data):
    return {kind: data[kind] for kind in _TABLES if kind in data}


def _csv(data):
    # Store fields as JSON values to distinguish strings, booleans, arrays and null.
    # A row label prefixed with a literal character avoids formula execution.
    out = io.StringIO(newline="")
    writer = csv.writer(out)
    writer.writerow(["table", "record", "field", "json"])
    for kind, rows in data.items():
        for row in rows:
            for key, value in row.items():
                writer.writerow([kind, "#" + row["id"], "." + key,
                                 json.dumps(value, ensure_ascii=False, allow_nan=False)])
    return out.getvalue()


def _uncsv(text):
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    require(next(reader, None) == ["table", "record", "field", "json"], "Unexpected CSV header")
    rows = {}
    previous = csv.field_size_limit(16 * 1024 * 1024)
    try:
        for kind, record, field, value in reader:
            require(kind in _TABLES and record.startswith("#") and field.startswith("."),
                  "Invalid exchange row")
            row = rows.setdefault((kind, record[1:]), {})
            require(field[1:] not in row, "Duplicate CSV field")
            row[field[1:]] = json.loads(value)
    finally:
        csv.field_size_limit(previous)
    result = {}
    for (kind, ident), row in rows.items():
        require(ident == row.get("id"), "Mismatched record identifier")
        result.setdefault(kind, []).append(row)
    return result


def export_data(data, fmt, destination_path, html=None):
    path = Path(destination_path)
    ensure_new(path)
    records = _subset(data)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        output = Path(tmp) / "reference.pdf"
        if fmt == "pdf":
            printing.print_to_pdf(html, output)
            message = "Private print view. Check layout, missing local images and translations before use."
        else:
            require(fmt in ("json", "csv", "gedcom"), "Unsupported export format")
            if fmt == "json":
                value = json.dumps(records, ensure_ascii=False, allow_nan=False, indent=2)
            elif fmt == "csv":
                value = _csv(records)
            else:
                value = gedcom.export_tree(records)
            output.write_bytes(value.encode("utf8"))
            message = gedcom.LOSS if fmt == "gedcom" else _LOSS
        publish(output, path)
    return message


def import_data(fmt, src_path):
    require(fmt in ("json", "csv", "gedcom"), "Unsupported import format")
    path = Path(src_path)
    require(path.is_file() and not is_link(path), "Use a local data file")
    text = path.read_text(encoding="utf-8-sig")
    try:
        data = {"json": json.loads, "csv": _uncsv, "gedcom": gedcom.import_tree}[fmt](text)
    except csv.Error as error:
        raise ValueError("Malformed exchange CSV") from error
    require(isinstance(data, dict) and set(data) <= set(_TABLES), "Unknown interchange table")
    for kind, rows in data.items():
        require(isinstance(rows, list), "Invalid data table")
        for row in rows:
            require(isinstance(row, dict) and isinstance(row.get("id"), str)
                  and re.fullmatch(r"[A-Za-z0-9_.-]{1,120}", row["id"]), "Invalid record ID")
            # Disclosure consent belongs to the destination project.
            row.pop("public", None)
            if kind == "leads":
                row.pop("assessment",None)
                if row.get("state") in ("active","exhausted"):
                    row.update(state="review", worker="", dry=0)
    return data
