# Targeted retrieval

## Search locally

Run `lookup -` with a UTF-8 JSON object on stdin, or `lookup FILE` with a private project-relative JSON file.

```json
{"terms":["García","Garcia"],"files":true,"limit":8,"offset":0,"accent_insensitive":true}
```

Supply 1–40 literal terms. Optional source limits the scope to one registered source ID. Files adds registered text, Markdown, CSV and TSV attachments checked against the stored digest. Search the source title, locator, transcription and translation before reopening an archive. Check per-term counts, then inspect each useful hit’s source, field, line and original excerpt. A line may serve multiple terms. Exact matching uses normalized text. Optional accent-insensitive suggestions need confirmation. Preserve original names and accents.

To continue, use the returned next_offset as offset with identical terms, settings and journal. Stop at null. Restart paging if records change. Narrow by source rather than loading the whole result when a single locator suffices. A first page or a failed OCR search cannot establish absence. For history, including earlier versions, pass one literal term through stdin to `find -`.

## Coordinate acquisition

Confirm scope and current access before each use. Prefer [permitted structured retrieval](research.md#choose-a-retrieval-route). For a shared file or search result first reserve the question via begin or reserve. Keep the same --worker NAME throughout. Run `asset TICKET key.json` using consistent, case-sensitive identifiers, for example

```json
{"archive":"A1","collection":"registers","edition":"scan-2","item":"image-12","side":"page","permission":"local-use-v1","version":"original"}
```

Use page, front or back consistently. Identify OCR by engine and settings in version. For an index page, use a stable digest of the exact query, filters, sort and cursor in item. Never save credentials or signed URLs. A permission label records the current basis for reuse and cannot authorize a request.

- **fetch** — The assigned worker alone retrieves the item. If retention is permitted, [stage and preserve](#keep-the-original) supported originals once. For other formats save under genealogy-journal/Research/ and register path, title, kind, locator and access date with `put`. Repeat the same asset command with source_id added to the key object to link the verified file.
- **pending** — The current ticket already owns this item. Check for a local copy, then register it or abandon the claim. Do not replay a download blindly.
- **wait** — Continue other authorized work. Let the original worker finish or resume its open ticket. Do not fetch a second copy.
- **reuse** — Inspect the returned source ID and verify permission, edition, transcription settings and digest. If anything changed, resolve the mismatch first. Reuse never proves another person was searched for.

Before settling, register the file or abandon your pending acquisition by adding `"abandon":true` to the original key. Use abandonment when retrieval failed or storage is prohibited. Never take over another worker’s unfinished acquisition. Capture visual inspection in notes, transcription on the source and separate evidence events for each research question.

If the original acquisition key is lost, inspect the worker’s pending ticket in `resume`. After verifying the worker has stopped and checking for a partial download, the same worker can release a specific claim with `asset TICKET -` and `{"claim":"OPAQUE_ID_FROM_CLAIMS","abandon":true}`. Recheck claim_count before closing.

## Keep the original

After launch, proactively save original scans, photographs and documents when the project scope and provider permit private retention. Use the highest useful legible resolution. Keep the original bytes separate from crops and OCR. For restricted records keep a citation and locator only. Never save a login page, access challenge, session URL, credential or unrelated personal data.

For a new PDF, JPEG, PNG, WebP or GIF, stage the file in the private project outside the journal. Inspect it and call `preserve -` with a UTF-8 object like this.

```json
{"file":"staging/page.jpg","permission":"Archive permits personal copies","source":{"id":"S14","title":"Marriage register","locator":"Register 6, leaf 82","kind":"original","archive":"Municipal archive","document_type":"Marriage entry","place":"Example town","date":"1892","accessed":"2026-01-21","subjects":["P1"],"gallery":true,"examined":true}}
```

This registers a new source and reuses matching stored bytes by SHA-256. It preserves the staging file. Check the returned ID and digest, then use source_id with the pending asset key. Reuse an existing source for the same citation. Distinct citations can describe different entries on one page. Never count copies as independent corroboration. Check access rights before each reuse. Preserve authoritative locators, original wording, translations, uncertainty and disagreements. Record separate observations for each question. See [document metadata](../docs/CONTRACT.md#private-documents).

Set gallery to false for inventories, search logs, comparison sheets, research guides and administrative material. Mark actual subjects only from the evidence. Do not label all relatives cited in a discussion as subjects of the original. Check gallery captions and direct versus related links when generating the private family reference.
