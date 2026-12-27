"""Private genealogy exchange. Portable files use UTF-8 and relative names."""
from collections import Counter, defaultdict
import csv
import datetime as dt
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import tempfile
import unicodedata
import zipfile
from contextlib import closing


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _link(path):
    # Windows junctions may appear as directories on older Python releases.
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0) & 1024)


def _safe_name(name):
    parts = name.split("/")
    for part in parts:
        _need(part and not part.startswith(".") and not part.endswith((".", " "))
              and not re.search(r'[\x00-\x1f:*?"<>|\\]', part)
              and not re.match(r'(?i)^(?:con|aux|nul|prn|com[0-9¹²³]|lpt[0-9¹²³])(?:\.|$)', part),
              f"Unsafe or non-portable archive name {name!r}")
    return unicodedata.normalize("NFC", name).casefold()


def _zip_checks(zf):
    infos = zf.infolist()
    _need(len(infos) <= 50000 and sum(i.file_size for i in infos) <= 8 * (1 << 30),
          "Archive exceeds 50,000 members or 8 GiB expanded")
    names = set()
    for i in infos:
        key = _safe_name(i.filename)
        _need(key not in names and i.orig_filename == i.filename
              and stat.S_IFMT(i.external_attr >> 16) in (0, stat.S_IFREG)
              and i.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
              and not i.flag_bits & 1, f"Duplicate or unsupported archive member {i.filename!r}")
        names.add(key)


_DB = "research.sqlite3"
_MANIFEST = "MANIFEST.json"



def _check_db(path, files=None):
    if __package__:
        from .store import validate_db
    else:
        from store import validate_db
    uri = path.resolve().as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        validate_db(db)
        if files is not None:
            index = {_safe_name(name): name for name in files}
            for kind,body in db.execute("SELECT kind,body FROM items"):
                record = json.loads(body)
                for page in record.get("attachments",[]) if kind=="sources" else []:
                    filename=page["path"]
                    _managed(filename)
                    stored=index.get(_safe_name(filename))
                    _need(filename.startswith("Research/") and stored and page["sha256"]==files[stored],
                          "Missing or changed source page")
                for field in ("path", "photo"):
                    if record.get(field):
                        filename = record[field]
                        _need(isinstance(filename, str) and filename.startswith("Research/"),
                              f"Referenced evidence outside Research/ {filename!r}")
                        _managed(filename)
                        stored = index.get(_safe_name(filename))
                        _need(stored, f"Referenced evidence missing {filename!r}")
                        if record.get("sha256"):
                            _need(record["sha256"] == files[stored], f"Evidence changed since registration {filename!r}")
                        # On a case-sensitive destination a legacy database can have a
                        # different Unicode composition from the original directory entry.
                        expected = path.parent / filename
                        if not expected.is_file():
                            actual = path.parent / stored
                            _need(actual.is_file(), f"Inconsistent attachment spellings {filename!r}")
                            expected.parent.mkdir(parents=True, exist_ok=True)
                            actual.rename(expected)
        _need(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
              and not db.execute("PRAGMA foreign_key_check").fetchone(), "Database integrity check failed")


def _managed(name):
    _safe_name(name)
    _need(name in (_DB, "INTAKE.md") or name.startswith("Research/"),
          f"Unexpected archive member {name!r}")
    _need(not re.search(r'(?i)(?:^|/)(?:credentials?|password[s]?|id_rsa|id_ed25519|'
                        r'api[_-]?keys?|access[_-]?tokens?)(?:[./_-]|$)|'
                        r'(?:^|/)(?:secrets?|cookies)(?![-_][^/]+\.(?:pdf|jpe?g|png|tiff?)$)(?:[./_-]|$)|'
                        r'\.(?:pem|p12|pfx|key|env|kdbx|lnk|url|desktop)$', name),
          f"Keep secrets and shortcuts outside Research/. For ordinary evidence, register a copy under a portable filename instead of {name!r}")
    _need(name.rsplit("/", 1)[-1].casefold() != "thumbs.db", f"Excluded metadata {name!r}")


def canonical_attachment(root, relative):
    """Return an existing managed file's actual case and Unicode spelling."""
    root = Path(root)
    _need(isinstance(relative, str) and relative.startswith("Research/"),
          f"Use a relative Research/ attachment {relative!r}")
    _managed(relative)
    current = root
    _need(not _link(current), "Linked journal root")
    for part in relative.split("/"):
        _need(current.is_dir(), f"Missing attachment parent {relative!r}")
        key = _safe_name(part)
        matches = [p for p in current.iterdir() if unicodedata.normalize("NFC", p.name).casefold() == key]
        _need(len(matches) == 1, f"Missing or ambiguous attachment {relative!r}")
        current = matches[0]
        _need(not _link(current), f"Unsupported linked attachment {relative!r}")
    name = current.relative_to(root).as_posix()
    _managed(name)
    _need(current.is_file() and current.stat().st_nlink == 1, f"Use a regular private file {name!r}")
    return name


def _unpack(archive, destination):
    """Extract only known file types to a *new* directory and verify every digest."""
    with zipfile.ZipFile(archive) as z:
        _zip_checks(z)
        _need(_MANIFEST in z.namelist() and z.getinfo(_MANIFEST).file_size <= 16 << 20,
              "Missing or oversized manifest")
        index = json.loads(z.read(_MANIFEST))
        _need(isinstance(index, dict) and index.get("format") == "genealogy-backup-1",
              "Unsupported backup format")
        files = index.get("sha256")
        _need(isinstance(files, dict) and {_DB, "INTAKE.md"} <= set(files)
              and set(files) == set(z.namelist()) - {_MANIFEST}, "Incomplete backup")
        for name, digest in files.items():
            _managed(name)
            path = destination / name
            path.parent.mkdir(parents=True, exist_ok=True)
            h = hashlib.sha256()
            with z.open(name) as src, path.open("xb") as dst:
                for block in iter(lambda: src.read(1 << 20), b""):
                    h.update(block)
                    dst.write(block)
            _need(h.hexdigest() == digest, "Backup checksum mismatch")
    _check_db(destination / _DB, files)
    (destination / "Research").mkdir(exist_ok=True)
    (destination / "snapshots").mkdir(exist_ok=True)
    (destination / ".gitignore").write_text("*\n", encoding="utf8")


def _ensure_new(destination):
    _need(not destination.exists() and not destination.is_symlink(),
          "Choose a new destination. Existing data is never replaced.")
    _need(destination.parent.is_dir(), "Create the destination's parent directory first")


def _publish(source, destination):
    # Exclusive creation keeps another worker's output intact and works on FAT drives.
    import shutil
    with source.open("rb") as src, destination.open("xb") as out:
        try:
            os.chmod(destination, 0o600)
            shutil.copyfileobj(src, out)
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            out.close()
            destination.unlink()
            raise


def backup(journal_dir, destination_zip):
    journal = Path(journal_dir)
    target = Path(destination_zip)
    _ensure_new(target)
    _need(not _link(journal) and not _link(journal / _DB)
          and not _link(journal / "INTAKE.md") and not _link(journal / "Research"),
          "Journal symlink or junction")
    _need(not target.resolve().is_relative_to((journal / "Research").resolve()),
          "Store the backup outside Research/")
    for suffix in ("-wal", "-shm", "-journal"):
        p = journal / (_DB + suffix)
        _need(not p.is_symlink() and not (p.exists() and _link(p)), "Linked database sidecar")
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        scratch = Path(temp)
        data_file = scratch / _DB
        uri = (journal / _DB).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as src, closing(sqlite3.connect(data_file)) as dst:
            src.backup(dst)
        _check_db(data_file)
        archive = scratch / "journal.zip"
        paths = [(_DB, data_file), ("INTAKE.md", journal / "INTAKE.md")]
        def collect(folder):
            for path in sorted(folder.iterdir()):
                _need(not _link(path), f"Linked media is unsupported {path.relative_to(journal)!s}")
                if path.name.casefold() in (".ds_store", "thumbs.db") and path.is_file():
                    continue
                if path.is_dir():
                    collect(path)
                else:
                    paths.append((path.relative_to(journal).as_posix(), path))
        collect(journal / "Research")
        hashes = {}
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for name, path in paths:
                _managed(name)
                _need(path.is_file() and path.stat().st_nlink == 1, f"Media must be regular private files {name!r}")
                hashes[name] = _digest(path)
                z.write(path, name)
            z.writestr(_MANIFEST, json.dumps({"format": "genealogy-backup-1", "sha256": hashes}))
        verify = scratch / "verify"
        verify.mkdir()
        _unpack(archive, verify)
        _publish(archive, target)
    return "Verified private ZIP. Keep it secure. It includes history and evidence and is not encrypted."


def restore(source_zip, new_journal_dir):
    target = Path(new_journal_dir)
    _ensure_new(target)
    try:
        with tempfile.TemporaryDirectory(dir=target.parent) as temp:
            directory = Path(temp) / "journal"
            directory.mkdir(mode=0o700)
            _unpack(source_zip, directory)
            if __package__:
                from .store import init
            else:
                from store import init
            init(directory)
            _ensure_new(target)
            directory.rename(target)
    except (zipfile.BadZipFile, sqlite3.DatabaseError, KeyError, RuntimeError) as error:
        raise ValueError("Damaged or unsupported private backup") from error
    return "Restored to a new private journal. Review scope and refresh generated views."


# Private interchange excludes mutable research-session state.
_TABLES = ("people", "sources", "claims", "relations", "leads", "hypotheses", "archives", "notes")
_LOSS = ("Private data exchange excludes session history, task and event logs, metadata and "
         "attachment files. Load attachments separately or use a verified private backup.")
_GED_LOSS = ("GEDCOM 7 subset. Only documented and established links are structural. "
             "Other conclusions are notes. Import treats tree assertions as candidates. "
             "Review citations, names, dates, partnerships and pedigree roles. "
             "Research history, private policy, media and custom fields require backup.")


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
    _need(next(reader, None) == ["table", "record", "field", "json"], "Unexpected CSV header")
    rows = {}
    previous = csv.field_size_limit(16 * 1024 * 1024)
    try:
        for kind, record, field, value in reader:
            _need(kind in _TABLES and record.startswith("#") and field.startswith("."),
                  "Invalid exchange row")
            row = rows.setdefault((kind, record[1:]), {})
            _need(field[1:] not in row, "Duplicate CSV field")
            row[field[1:]] = json.loads(value)
    finally:
        csv.field_size_limit(previous)
    result = {}
    for (kind, ident), row in rows.items():
        _need(ident == row.get("id"), "Mismatched record identifier")
        result.setdefault(kind, []).append(row)
    return result


_MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()


def _date_to_ged(date):
    text = str(date or "")
    if re.fullmatch(r"[0-9]{4}", text):
        return text
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}", text) and 1 <= int(text[-2:]) <= 12:
        return _MONTHS[int(text[-2:]) - 1] + " " + text[:4]
    try:
        d = dt.date.fromisoformat(text)
    except ValueError:
        return ""
    return f"{d.day} {_MONTHS[d.month - 1]} {d.year}"


def _date_from_ged(text):
    parts = text.upper().split()
    if len(parts) in (2, 3) and parts[-2] in _MONTHS and parts[-1].isdigit():
        value = f"{parts[-1]}-{_MONTHS.index(parts[-2]) + 1:02}"
        if len(parts) == 2:
            return value
        try:
            return dt.date.fromisoformat(f"{value}-{int(parts[0]):02}").isoformat()
        except ValueError:
            pass
    return text


def _gedcom(data):
    """Write a conservative GEDCOM 7 subset with reciprocal family pointers."""
    lines = ["0 HEAD", "1 GEDC", "2 VERS 7.0", "1 SOUR GenealogyResearch"]
    persons = {p["id"]: p for p in data.get("people", [])}
    ptr = {pid: f"@I{n}@" for n, pid in enumerate(persons, 1)}
    sources = {s["id"]: f"@S{n}@" for n, s in enumerate(data.get("sources", []), 1)}
    records = {pid: [] for pid in ptr}
    links = {pid: [] for pid in ptr}

    def line(level, tag, value):
        if not value:
            return
        for i, part in enumerate(str(value).splitlines()):
            clean = "".join(" " if ord(c) < 32 else c for c in part)
            if clean.startswith("@"):
                clean = "@" + clean
            lines.append(f"{level + bool(i)} {'CONT' if i else tag}" + (" " + clean if clean else ""))

    def cite(level, row):
        for sid in row.get("sources", []):
            _need(sid in sources, "Missing source in GEDCOM export")
            lines.append(f"{level} SOUR {sources[sid]}")

    confirmed = ("documented", "established")
    partnerships = {}
    parent_groups = defaultdict(list)
    # Siblings can share a family only when the complete approved adult set and
    # any original family pointers agree. Do not invent another parent.
    groups = {}
    for row in data.get("relations", []):
        a, b = row["a"], row["b"]
        kind = row["kind"]
        if row.get("review_needed") or row["status"] not in confirmed or kind not in ("parent", "adoptive", "partner"):
            records[a].append(dict(row, text=f"Related person {persons[b]['name']} ({ptr[b]})", kind=kind))
            continue
        family = row.get("gedcom_family", "")
        _need(isinstance(family, str), "Expected a GEDCOM family identifier")
        if kind == "partner":
            partnerships[row["id"]] = row
            groups.setdefault((family, tuple(sorted((a, b)))), []).append(row)
        else:
            parent_groups[family, b, kind].append(row)
    memberships = defaultdict(list)
    for (family, child, kind), edges in parent_groups.items():
        adults = tuple(sorted({edge["a"] for edge in edges}))
        # GEDCOM has only two adult slots per family. Preserve all links when
        # there are more adults, without picking an arbitrary pair.
        for adult_set in ([adults] if len(adults) <= 2 else [(p,) for p in adults]):
            rows = [edge for edge in edges if edge["a"] in adult_set]
            memberships[family, adult_set].append((child, kind, rows))

    marriages = defaultdict(list)
    for claim in data.get("claims", []):
        rid = claim.get("family_relation")
        if claim.get("kind") == "marriage" and rid:
            relation = partnerships.get(rid)
            pair = [relation["a"], relation["b"]] if relation else []
            if not pair or claim.get("family_pair") != pair or claim["person"] not in pair:
                claim = dict(claim, review_needed=True)
            elif claim["status"] in confirmed and not claim.get("review_needed"):
                marriages[rid].append(claim)
        records[claim["person"]].append(claim)

    families = []
    for key in dict.fromkeys([*groups, *memberships]):
        adults = key[1]
        rows = groups.get(key, [])
        children = memberships.get(key, [])
        # Multiple unions between the same adults without a distinguishing
        # record must stay separate from the children's unassigned family.
        entries = [(r, children if len(rows) == 1 else []) for r in rows]
        if children and len(rows) != 1:
            entries.append((None, children))
        for union, children_here in entries:
            fid = f"@F{len(families) + 1}@"
            edges = [r for _, _, edges in children_here for r in edges]
            if union:
                edges.insert(0, union)
            role_hints = defaultdict(set)
            for edge in edges:
                role = edge.get("gedcom_role")
                if role in ("HUSB", "WIFE"):
                    role_hints[edge["a"]].add(role)
            for person in adults:
                if not role_hints[person]:
                    role = {"F": "WIFE", "M": "HUSB"}.get(str(persons[person].get("sex", "")).upper())
                    if role:
                        role_hints[person].add(role)
            roles = {}
            for person in adults:
                hints = role_hints[person]
                if len(hints) == 1:
                    roles.setdefault(next(iter(hints)), person)
            for person in adults:
                if person not in roles.values():
                    roles["WIFE" if "HUSB" in roles else "HUSB"] = person
                links[person].append(("FAMS", fid, ""))
            for child, kind, _ in children_here:
                links[child].append(("FAMC", fid, "ADOPTED" if kind == "adoptive" else ""))
            families.append((fid, roles, children_here, edges, union))

    for pid, person in persons.items():
        lines.append(f"0 {ptr[pid]} INDI")
        for name in [person["name"], *person.get("aliases", [])]:
            line(1, "NAME", name.replace("/", "∕"))
        for tag, fid, pedigree in links[pid]:
            lines.append(f"1 {tag} {fid}")
            line(2, "PEDI", pedigree)
        for row in records[pid]:
            kind = row.get("kind", "fact")
            status = "uncertain · review needed" if row.get("review_needed") else row["status"]
            note = f"[{status}] {kind} · {row['text']}"
            for detail in ("date", "place", "reasoning", "conflicts"):
                if row.get(detail):
                    note += f" · {detail} {row[detail]}"
            tags = {"birth": "BIRT", "death": "DEAT", "residence": "RESI",
                    "baptism": "BAPM", "christening": "CHR", "burial": "BURI"}
            if status in confirmed and kind in tags:
                lines.append("1 " + tags[kind])
                line(2, "DATE", _date_to_ged(row.get("date")))
                line(2, "PLAC", row.get("place"))
                line(2, "NOTE", note)
            else:
                line(1, "NOTE", note)
            cite(2, row)
        for key in ("birth", "death"):
            if person.get(key):
                flag = "uncertain · review needed" if any(
                    r.get("review_needed") and r.get("kind") == key for r in records[pid]) else "unverified summary"
                line(1, "NOTE", f"[{flag}] {key} {person[key]}")
    for fid, roles, children, edges, union in families:
        lines.append(f"0 {fid} FAM")
        for role in ("HUSB", "WIFE"):
            if role in roles:
                lines.append(f"1 {role} {ptr[roles[role]]}")
        for child, _, _ in children:
            lines.append("1 CHIL " + ptr[child])
        line(1, "NOTE", "Adult slots identify links only. Check sex, roles and household independently.")
        if len(roles) == 2 and not union:
            line(1, "NOTE", "Shared parent links only. No partnership or marriage asserted.")
        for row in edges:
            line(1, "NOTE", f"[{row['status']}] {row['kind']} {ptr[row['a']]} to {ptr[row['b']]} · {row['reasoning']}")
            cite(1, row)
        if union:
            seen = set()
            for event in marriages.get(union["id"], []):
                signature = (event.get("date"), event.get("place"), event["text"], tuple(event["sources"]))
                if signature not in seen:
                    seen.add(signature)
                    lines.append("1 MARR")
                    line(2, "DATE", _date_to_ged(event.get("date")))
                    line(2, "PLAC", event.get("place"))
                    line(2, "NOTE", event["text"])
                    cite(2, event)
    for source in data.get("sources", []):
        lines.append(f"0 {sources[source['id']]} SOUR")
        line(1, "TITL", source["title"])
        line(1, "NOTE", source["locator"])
        line(1, "NOTE", source.get("url"))
    return "\n".join(lines + ["0 TRLR", ""])


class _Node:
    def __init__(self, tag, value="", ref=""):
        self.tag = tag
        self.value = value
        self.ref = ref
        self.children = []

    def select(self, tag):
        return [child for child in self.children if child.tag == tag]

    def get(self, tag, fallback=""):
        return next((c.value for c in self.children if c.tag == tag and c.value), fallback)


def _parse(text):
    root = _Node("ROOT")
    stack, seen = [root], set()
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        match = re.fullmatch(r"(\d{1,2})\s+(?:(@[^@\s]+@)\s+)?([\w-]+)(?:[ \t](.*))?", line)
        _need(match, f"Malformed GEDCOM at line {n}")
        level, ref, tag, value = match.groups()
        level = int(level)
        _need(level < len(stack), f"Skipped GEDCOM level at line {n}")
        _need(not ref or ref not in seen, "Duplicate GEDCOM pointer")
        if ref:
            seen.add(ref)
        value = value or ""
        if value.startswith("@@"):
            value = value[1:]
        if tag in ("CONT", "CONC") and level:
            stack[level].value += ("\n" if tag == "CONT" else "") + value
            del stack[level + 1:]
        else:
            item = _Node(tag, value, ref)
            stack[level].children.append(item)
            stack[level + 1:] = [item]
    _need(root.children and root.children[0].tag == "HEAD"
          and root.children[-1].tag == "TRLR", "Missing GEDCOM header or trailer")
    return root


def _from_gedcom(text):
    root = _parse(text)
    key = "G" + hashlib.sha256(text.encode()).hexdigest()[:16]
    origin = key + "S0"
    source_rows = [dict(id=origin, title="Imported GEDCOM tree", kind="tree",
                        locator=f"UTF-8 text digest prefix {key[1:]}")]
    source_ids = {}
    for n, source in enumerate(root.select("SOUR"), 1):
        if source.ref:
            sid = key + "S" + str(n)
            source_ids[source.ref] = sid
            locator = " · ".join(x for x in [source.ref, source.get("PUBL"),
                                              *(q.value for q in source.select("NOTE"))] if x)
            source_rows.append(dict(id=sid, title=source.get("TITL", source.ref),
                                    locator=locator, kind="tree", origin=origin))

    def citations(*nodes):
        ids = [origin]
        detail = []
        for node in nodes:
            for ref in node.select("SOUR"):
                sid = source_ids.get(ref.value)
                if sid and sid not in ids:
                    ids.append(sid)
                if not sid and ref.value:
                    detail.append(ref.value)
                if ref.get("PAGE"):
                    detail.append(ref.get("PAGE"))
        return dict(status="possible", sources=ids,
                    reasoning=" · ".join(["Imported tree assertion. Verify against originals.",
                                            nodes[0].ref, *detail]))

    people, claims, relations, ids, pedigrees = [], [], [], {}, {}
    individual_tags = dict(BIRT="birth", DEAT="death", OCCU="occupation", RESI="residence",
                           NAME="name", NOTE="note", IMMI="immigration", EMIG="emigration",
                           BURI="burial", EVEN="event", BAPM="baptism", CHR="christening",
                           BAPL="LDS baptism", BARM="bar mitzvah", BASM="bat mitzvah",
                           CHRA="adult christening", CENS="census", EDUC="education",
                           NATU="naturalization", RELI="religion", MARR="marriage", SEX="sex")
    family_tags = dict(MARR="marriage", DIV="divorce", ANUL="annulment", ENGA="engagement",
                       MARB="marriage banns", MARC="marriage contract", MARS="marriage settlement",
                       MARL="marriage license", DIVF="divorce filing", EVEN="event", RESI="residence",
                       CENS="census", NOTE="note")
    unmapped, preserved = set(), Counter()
    raw_notes = []

    def raw(item):
        return dict(tag=item.tag, value=item.value, ref=item.ref, children=[raw(c) for c in item.children])

    def preserve(owner, item):
        # Uninterpreted structures remain inspectable without fabricating relationships.
        if item in unmapped:
            return
        unmapped.add(item)
        preserved[item.tag] += 1
        raw_notes.append(dict(id=f"{key}N{len(raw_notes)+2}", kind="other",
                              title=f"GEDCOM {owner.ref} {item.tag} · unmapped",
                              text=json.dumps(raw(item), ensure_ascii=False), sources=[origin]))

    def collect_event(owner, pid, event, tags, relation=None):
        kind = tags.get(event.tag)
        if not kind:
            preserve(owner, event)
            if not event.get("DATE") and not event.get("PLAC"):
                return
            kind = "event"
        date = event.get("DATE")
        place = event.get("PLAC")
        content = " · ".join(t for t in [event.tag, event.value, event.get("TYPE"),
                                           date, place, *(x.value for x in event.select("NOTE"))] if t)
        item = dict(id=key + "C" + str(len(claims) + 1), person=pid, text=content,
                    kind=kind, **citations(owner, event))
        if date:
            item["date"] = _date_from_ged(date)
        if place:
            item["place"] = place
        if relation:
            item["family_relation"] = relation["id"]
            item["family_pair"] = [relation["a"], relation["b"]]
        for child in event.children:
            if child.tag not in ("DATE", "PLAC", "TYPE", "NOTE", "SOUR"):
                preserve(owner, child)
            for sub in child.children:
                if not (child.tag == "SOUR" and sub.tag == "PAGE"):
                    preserve(owner, sub)
        claims.append(item)

    for node in root.children:
        if node.tag not in ("HEAD", "TRLR", "INDI", "SOUR", "FAM"):
            preserve(root, node)
        if node.tag == "SOUR":
            for sub in node.children:
                if sub.tag not in ("PUBL", "TITL", "NOTE"):
                    preserve(node, sub)
    for n, indi in enumerate(root.select("INDI"), 1):
        _need(indi.ref, "Missing individual pointer")
        pid = ids[indi.ref] = key + "P" + str(n)
        names = [x.value.replace("/", "").strip() for x in indi.select("NAME") if x.value.strip(" /")]
        people.append(dict(id=pid, name=names[0] if names else indi.ref, aliases=names[1:]))
        for link in indi.select("FAMC"):
            pedigrees[(indi.ref, link.value)] = (link.get("PEDI"), link.get("STAT"))
        for event in indi.children:
            if event.tag not in ("FAMS", "FAMC", "SOUR"):
                collect_event(indi, pid, event, individual_tags)
    _need(people, "No individuals found in GEDCOM")
    ambiguous_families = 0
    for number, fam in enumerate(root.select("FAM"), 1):
        parent_roles = {p.value: p.tag for p in fam.children if p.tag in ("HUSB", "WIFE")}
        parents = [p.value for p in fam.children if p.tag in ("HUSB", "WIFE") and p.value != "@VOID@"]
        kids = [c.value for c in fam.select("CHIL") if c.value != "@VOID@"]
        _need(all(x in ids for x in parents + kids), "Unresolved family pointer")

        def relate(a, b, kind, note):
            row = dict(id=key + "R" + str(len(relations) + 1), a=ids[a], b=ids[b],
                       kind=kind, **citations(fam, *(fam.select("MARR") if kind == "partner" else [])))
            row["reasoning"] += " " + note
            row["gedcom_family"] = f"{key}F{number}"
            row["gedcom_role"] = parent_roles[a]
            relations.append(row)
            return row

        partner = None
        if len(parents) == 2:
            union_hint = fam.select("MARR") or any(
                re.match(r"^\[(documented|established)\] partner ", note.value)
                for note in fam.select("NOTE"))
            if union_hint or not kids:
                partner = relate(parents[0], parents[1], "partner", "Two adults listed together. Marriage unverified.")
            else:
                ambiguous_families += 1
        for event in fam.children:
            if event.tag not in ("HUSB", "WIFE", "CHIL", "SOUR"):
                if not parents:
                    preserve(fam, event)
                for parent in parents:
                    collect_event(fam, ids[parent], event, family_tags, partner)
        for kid in kids:
            ped, state = pedigrees.get((kid, fam.ref), ("", ""))
            kind = {"ADOPTED": "adoptive", "BIRTH": "parent", "": "parent"}.get(ped.upper(), "other")
            if state.upper() in ("DISPROVEN", "CHALLENGED"):
                kind = "other"
            for parent in parents:
                relate(parent, kid, kind, f"PEDI {ped or 'unspecified'} STAT {state or 'unspecified'}")
    notice = _GED_LOSS
    if ambiguous_families:
        notice += f" {ambiguous_families} shared-parent families have no explicit union. Check adult roles."
    if preserved:
        notice += " Skipped structured mapping. Check raw notes for " + ", ".join(
            f"{tag} ({count})" for tag, count in sorted(preserved.items())) + "."
    return dict(people=people, sources=source_rows, claims=claims, relations=relations,
                notes=[dict(id=key + "N1", title="GEDCOM import limitations", text=notice, kind="other"),
                       *raw_notes])


def _browser():
    # Never search the project, CWD, PATH or per-user browser installations.
    import sys
    if sys.platform == "darwin":
        locations = [("/Applications", "Google Chrome.app/Contents/MacOS/Google Chrome"),
                     ("/Applications", "Chromium.app/Contents/MacOS/Chromium")]
    elif os.name == "nt":
        locations = [(folder, exe) for folder in ("C:/Program Files", "C:/Program Files (x86)")
                     for exe in ("Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe")]
    else:
        locations = [("/usr", "bin/chromium"), ("/usr", "lib/chromium/chromium"),
                     ("/opt", "google/chrome/chrome")]
    for folder, name in locations:
        path = (Path(folder) / name).resolve()
        if not (path.is_relative_to(Path(folder)) and path.is_file() and os.access(path, os.X_OK)):
            continue
        if os.name != "nt":
            st = path.stat()
            if st.st_uid not in (0, os.getuid()) or st.st_mode & 0o002:
                continue
            if st.st_mode & 0o020 and not (sys.platform == "darwin" and st.st_gid == 80):
                continue
        return str(path)
    return None


def _print_to_pdf(html, path):
    import subprocess
    _need(isinstance(html, str) and html, "PDF export requires the local generated reference")
    binary = _browser()
    _need(binary, "Install Chromium or print the local reference from a browser using Save as PDF")
    page = path.with_suffix(".html")
    page.write_text(html, encoding="utf8")
    # Avoid inheriting interpreter overrides or a project-controlled path.
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "HOME", "LANG", "TMPDIR", "TEMP", "TMP", "USERPROFILE", "SYSTEMROOT",
        "LOCALAPPDATA", "APPDATA", "WINDIR", "PROGRAMFILES", "PROGRAMFILES(X86)"}}
    env["PATH"] = "C:/Windows/System32" if os.name == "nt" else "/usr/bin:/bin"
    try:
        run = subprocess.run([binary, "--headless", "--no-first-run", "--no-default-browser-check",
                              "--disable-background-networking", "--disable-sync", "--disable-extensions",
                              "--host-resolver-rules=MAP * ~NOTFOUND", "--no-pdf-header-footer",
                              "--user-data-dir=" + str(path.parent.resolve() / "profile"),
                              "--print-to-pdf=" + str(path.resolve()), page.resolve().as_uri()],
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             timeout=90, cwd=path.parent.resolve(), env=env)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ValueError("PDF rendering unavailable. Print the reference from a local browser.") from error
    _need(run.returncode == 0 and path.is_file() and path.stat().st_size > 1024,
          "PDF rendering failed. Try Print in a local browser.")


def export_data(data, fmt, destination_path, html=None):
    path = Path(destination_path)
    _ensure_new(path)
    records = _subset(data)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        output = Path(tmp) / "reference.pdf"
        if fmt == "pdf":
            _print_to_pdf(html, output)
            message = "Private print view. Check layout, missing local images and translations before use."
        else:
            _need(fmt in ("json", "csv", "gedcom"), "Unsupported export format")
            if fmt == "json":
                value = json.dumps(records, ensure_ascii=False, allow_nan=False, indent=2)
            elif fmt == "csv":
                value = _csv(records)
            else:
                value = _gedcom(records)
            output.write_bytes(value.encode("utf8"))
            message = _GED_LOSS if fmt == "gedcom" else _LOSS
        _publish(output, path)
    return message


def import_data(fmt, src_path):
    _need(fmt in ("json", "csv", "gedcom"), "Unsupported import format")
    path = Path(src_path)
    _need(path.is_file() and not _link(path), "Use a local data file")
    text = path.read_text(encoding="utf-8-sig")
    try:
        data = {"json": json.loads, "csv": _uncsv, "gedcom": _from_gedcom}[fmt](text)
    except csv.Error as error:
        raise ValueError("Malformed exchange CSV") from error
    _need(isinstance(data, dict) and set(data) <= set(_TABLES), "Unknown interchange table")
    for kind, rows in data.items():
        _need(isinstance(rows, list), "Invalid data table")
        for row in rows:
            _need(isinstance(row, dict) and isinstance(row.get("id"), str)
                  and re.fullmatch(r"[A-Za-z0-9_.-]{1,120}", row["id"]), "Invalid record ID")
            # Disclosure consent belongs to the destination project.
            row.pop("public", None)
            if kind == "leads":
                row.pop("assessment",None)
                if row.get("state") in ("active","exhausted"):
                    row.update(state="review", worker="", dry=0)
    return data
