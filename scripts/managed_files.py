"""Portable attachment names and exclusive creation of private exports."""
import os
from pathlib import Path
import re
import unicodedata

if __package__:
    from .store import require
else:
    from store import require

DATABASE = "research.sqlite3"


def is_link(path):
    # Windows junctions may appear as directories on older Python releases.
    return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0) & 1024)


def portable_name(name):
    parts = name.split("/")
    for part in parts:
        require(part and not part.startswith(".") and not part.endswith((".", " "))
              and not re.search(r'[\x00-\x1f:*?"<>|\\]', part)
              and not re.match(r'(?i)^(?:con|aux|nul|prn|com[0-9¹²³]|lpt[0-9¹²³])(?:\.|$)', part),
              f"Unsafe or non-portable archive name {name!r}")
    return unicodedata.normalize("NFC", name).casefold()


def check_managed(name):
    portable_name(name)
    require(name in (DATABASE, "INTAKE.md") or name.startswith("Research/"),
          f"Unexpected archive member {name!r}")
    require(not re.search(r'(?i)(?:^|/)(?:credentials?|password[s]?|id_rsa|id_ed25519|'
                        r'api[_-]?keys?|access[_-]?tokens?)(?:[./_-]|$)|'
                        r'(?:^|/)(?:secrets?|cookies)(?![-_][^/]+\.(?:pdf|jpe?g|png|tiff?)$)(?:[./_-]|$)|'
                        r'\.(?:pem|p12|pfx|key|env|kdbx|lnk|url|desktop)$', name),
          f"Keep secrets and shortcuts outside Research/. For ordinary evidence, register a copy under a portable filename instead of {name!r}")
    require(name.rsplit("/", 1)[-1].casefold() != "thumbs.db", f"Excluded metadata {name!r}")


def canonical_attachment(root, relative):
    """Return an existing managed file's actual case and Unicode spelling."""
    root = Path(root)
    require(isinstance(relative, str) and relative.startswith("Research/"),
          f"Use a relative Research/ attachment {relative!r}")
    check_managed(relative)
    current = root
    require(not is_link(current), "Linked journal root")
    for part in relative.split("/"):
        require(current.is_dir(), f"Missing attachment parent {relative!r}")
        key = portable_name(part)
        matches = [p for p in current.iterdir() if unicodedata.normalize("NFC", p.name).casefold() == key]
        require(len(matches) == 1, f"Missing or ambiguous attachment {relative!r}")
        current = matches[0]
        require(not is_link(current), f"Unsupported linked attachment {relative!r}")
    name = current.relative_to(root).as_posix()
    check_managed(name)
    require(current.is_file() and current.stat().st_nlink == 1, f"Use a regular private file {name!r}")
    return name


def ensure_new(destination):
    require(not destination.exists() and not destination.is_symlink(),
          "Choose a new destination. Existing data is never replaced.")
    require(destination.parent.is_dir(), "Create the destination's parent directory first")


def publish(source, destination):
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
