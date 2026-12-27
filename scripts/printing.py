"""Locate a trusted system browser and print generated HTML in isolation."""
import os
from pathlib import Path

if __package__:
    from .store import require
else:
    from store import require


def find_browser():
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


def print_to_pdf(html, path):
    import subprocess
    require(isinstance(html, str) and html, "PDF export requires the local generated reference")
    binary = find_browser()
    require(binary, "Install Chromium or print the local reference from a browser using Save as PDF")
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
    require(run.returncode == 0 and path.is_file() and path.stat().st_size > 1024,
          "PDF rendering failed. Try Print in a local browser.")
