"""Verified private journal backup and restore, including registered originals."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import stat
import tempfile
import zipfile

if __package__:
    from .managed_files import DATABASE, check_managed, ensure_new, is_link, portable_name, publish
    from .store import digest, init, require, validate_db
else:
    from managed_files import DATABASE, check_managed, ensure_new, is_link, portable_name, publish
    from store import digest, init, require, validate_db

_MANIFEST = "MANIFEST.json"


def _zip_checks(zf):
    infos = zf.infolist()
    require(len(infos) <= 50000 and sum(i.file_size for i in infos) <= 8 * (1 << 30),
          "Archive exceeds 50,000 members or 8 GiB expanded")
    names = set()
    for i in infos:
        key = portable_name(i.filename)
        require(key not in names and i.orig_filename == i.filename
              and stat.S_IFMT(i.external_attr >> 16) in (0, stat.S_IFREG)
              and i.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
              and not i.flag_bits & 1, f"Duplicate or unsupported archive member {i.filename!r}")
        names.add(key)


def _check_db(path, files=None):
    uri = path.resolve().as_uri() + "?mode=ro&immutable=1"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        validate_db(db)
        if files is not None:
            index = {portable_name(name): name for name in files}
            for kind,body in db.execute("SELECT kind,body FROM items"):
                record = json.loads(body)
                for page in record.get("attachments",[]) if kind=="sources" else []:
                    filename=page["path"]
                    check_managed(filename)
                    stored=index.get(portable_name(filename))
                    require(filename.startswith("Research/") and stored and page["sha256"]==files[stored],
                          "Missing or changed source page")
                for field in ("path", "photo"):
                    if record.get(field):
                        filename = record[field]
                        require(isinstance(filename, str) and filename.startswith("Research/"),
                              f"Referenced evidence outside Research/ {filename!r}")
                        check_managed(filename)
                        stored = index.get(portable_name(filename))
                        require(stored, f"Referenced evidence missing {filename!r}")
                        if record.get("sha256"):
                            require(record["sha256"] == files[stored], f"Evidence changed since registration {filename!r}")
                        # On a case-sensitive destination a legacy database can have a
                        # different Unicode composition from the original directory entry.
                        expected = path.parent / filename
                        if not expected.is_file():
                            actual = path.parent / stored
                            require(actual.is_file(), f"Inconsistent attachment spellings {filename!r}")
                            expected.parent.mkdir(parents=True, exist_ok=True)
                            actual.rename(expected)
        require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
              and not db.execute("PRAGMA foreign_key_check").fetchone(), "Database integrity check failed")


def _unpack(archive, destination):
    """Extract only known file types to a *new* directory and verify every digest."""
    with zipfile.ZipFile(archive) as z:
        _zip_checks(z)
        require(_MANIFEST in z.namelist() and z.getinfo(_MANIFEST).file_size <= 16 << 20,
              "Missing or oversized manifest")
        index = json.loads(z.read(_MANIFEST))
        require(isinstance(index, dict) and index.get("format") == "genealogy-backup-1",
              "Unsupported backup format")
        files = index.get("sha256")
        require(isinstance(files, dict) and {DATABASE, "INTAKE.md"} <= set(files)
              and set(files) == set(z.namelist()) - {_MANIFEST}, "Incomplete backup")
        for name, digest in files.items():
            check_managed(name)
            path = destination / name
            path.parent.mkdir(parents=True, exist_ok=True)
            h = hashlib.sha256()
            with z.open(name) as src, path.open("xb") as dst:
                for block in iter(lambda: src.read(1 << 20), b""):
                    h.update(block)
                    dst.write(block)
            require(h.hexdigest() == digest, "Backup checksum mismatch")
    _check_db(destination / DATABASE, files)
    (destination / "Research").mkdir(exist_ok=True)
    (destination / "snapshots").mkdir(exist_ok=True)
    (destination / ".gitignore").write_text("*\n", encoding="utf8")


def backup(journal_dir, destination_zip):
    journal = Path(journal_dir)
    target = Path(destination_zip)
    ensure_new(target)
    require(not is_link(journal) and not is_link(journal / DATABASE)
          and not is_link(journal / "INTAKE.md") and not is_link(journal / "Research"),
          "Journal symlink or junction")
    require(not target.resolve().is_relative_to((journal / "Research").resolve()),
          "Store the backup outside Research/")
    for suffix in ("-wal", "-shm", "-journal"):
        p = journal / (DATABASE + suffix)
        require(not p.is_symlink() and not (p.exists() and is_link(p)), "Linked database sidecar")
    with tempfile.TemporaryDirectory(dir=target.parent) as temp:
        scratch = Path(temp)
        data_file = scratch / DATABASE
        uri = (journal / DATABASE).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as src, closing(sqlite3.connect(data_file)) as dst:
            src.backup(dst)
        _check_db(data_file)
        archive = scratch / "journal.zip"
        paths = [(DATABASE, data_file), ("INTAKE.md", journal / "INTAKE.md")]
        def collect(folder):
            for path in sorted(folder.iterdir()):
                require(not is_link(path), f"Linked media is unsupported {path.relative_to(journal)!s}")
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
                check_managed(name)
                require(path.is_file() and path.stat().st_nlink == 1, f"Media must be regular private files {name!r}")
                hashes[name] = digest(path)
                z.write(path, name)
            z.writestr(_MANIFEST, json.dumps({"format": "genealogy-backup-1", "sha256": hashes}))
        verify = scratch / "verify"
        verify.mkdir()
        _unpack(archive, verify)
        publish(archive, target)
    return "Verified private ZIP. Keep it secure. It includes history and evidence and is not encrypted."


def restore(source_zip, new_journal_dir):
    target = Path(new_journal_dir)
    ensure_new(target)
    try:
        with tempfile.TemporaryDirectory(dir=target.parent) as temp:
            directory = Path(temp) / "journal"
            directory.mkdir(mode=0o700)
            _unpack(source_zip, directory)
            init(directory)
            ensure_new(target)
            directory.rename(target)
    except (zipfile.BadZipFile, sqlite3.DatabaseError, KeyError, RuntimeError) as error:
        raise ValueError("Damaged or unsupported private backup") from error
    return "Restored to a new private journal. Review scope and refresh generated views."
