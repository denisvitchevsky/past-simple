# Inspect local copies

Use authorized private copies with opaque filenames and dedicated folders. Avoid links, unrelated files and shared output folders. Examples abbreviate the absolute skill path. These tools have no network or journal actions.

    python3 scripts/scan_montage.py frames --audit-only --first 1 --last 80
    python3 scripts/htr_search.py text --term - --compare-images frames --top 5 --json
    python3 scripts/scan_montage.py frames --first 1 --last 12 --box 0.1,0.2,0.6,0.35 --out strips

1. Audit filename numbers for holes and duplicates. Check against the actual register pagination, inserts, blank pages and missing sides.
2. Supply search terms by UTF-8 stdin, one per line, with spelling variants separated by |. Use one transcription per page (TXT, supported JSON or PAGE XML). The utility searches existing Cyrillic and Latin text. It cannot recognize handwriting. Use --known-page with a known positive filename to check recall. Inspect empty pages and failed inputs. Avoid interpreting a ranked cutoff as complete coverage.
3. Optional Pillow makes numbered contact sheets. If unavailable, inspect originals directly. Check a sample layout before applying fractional left, top, right and bottom coordinates. Use narrow strips and a fresh private destination. Check shifted columns and page halves separately. Existing sheets are never replaced.

Read candidate full pages, headings and margins before citing. Preserve originals. Log unreadable ranges and pending review through the normal ticket. Never count an automated miss as an inspected negative.
