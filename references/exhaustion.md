# When a search stalls

Keep the underlying question stable. A failed spelling search retires a method, not the question. The same rules apply in persistent, independent and guided sessions. This review is internal unless the next step needs a user decision.

The journal returns `review` for a lead needing attention and `reassess` for a long open task. Check evidence flags separately from method decisions. Three consecutive closed searches without a candidate or evidence pause new searches on this lead. Split observations on one ticket count once. A cancellation alone does not count. After three checkpoints on an open task, reconsider the approach and preserve your cursor. Settle the ticket before assessment. A pause is never proof of absence.

Reuse saved results. For missing context use `get leads L1`, `get events --lead L1 --recent --limit 5` and relevant `coverage L1 ARCHIVE --runs`. Check truncation before conclusions. For previous methods use `strategies L1` and page with `--offset` using next_offset only if needed. Full `history leads L1` is for explicit audits or unresolved ambiguity. Verify distinct collections from provenance. Different files alone cannot prove independence. Use `assess L1 FILE` with the current lead revision. Use the owning worker for a claimed lead. The assessment may also run after release on a ready lead.

## Retire one method

If another concrete test is available, use the short form. It records the observations since the last assessment and preserves ownership. It requires fresh work, a different next test and a reason to revisit the method.

```json
{
  "_rev": "CURRENT",
  "scope": "strategy",
  "strategy": "Search the civil birth index by surname",
  "reason": "The index omits the mother's maiden name, which would distinguish the two households.",
  "next": "Compare the mothers named in the two marriage entries.",
  "reopen_when": "A full birth entry or a corrected index becomes available."
}
```

Follow the saved next test. Do not rename an old query to reset the counter. If a previously checked range matters again, record the new fact or improved access that justifies a repeat. If no useful method remains, assess the whole question.

## Assess the question

Account for each avenue in the authorized scope. Use real event IDs returned by the journal. This example concerns a specific missing entry. It results in a blocked lead because one relevant leaf is unavailable.

```json
{
  "_rev": "CURRENT",
  "scope": "question",
  "reason": "The surviving entries do not identify the household. One page remains unreadable.",
  "reopen_when": "A legible copy of the damaged leaf becomes available.",
  "avenues": {
    "names": {"status":"searched","reason":"Checked original script, maiden name and both transliterations.","nicknames":"Searched the family nickname Kit and the full name from the marriage record.","events":["E1"]},
    "geography": {"status":"searched","reason":"Checked both districts on either side of the boundary change.","events":["E1","E2"]},
    "collections": {"status":"searched","reason":"Compared civil entries with a separately compiled household list.","events":["E1","E2"]},
    "associates": {"status":"searched","reason":"Checked relatives, neighbors and the two witnesses.","events":["E2"]},
    "relationships": {"status":"inapplicable","reason":"The question is whether this exact entry exists, regardless of kinship."},
    "coverage": {"status":"unavailable","reason":"Leaf 12 is illegible in the only permitted copy.","events":["E3"]}
  }
}
```

- **Promising** means there is a useful permitted test left. Add a top-level `next`. Continue the lead even if another route is unavailable. Consider siblings versus cousins, aunts, in-laws and step relationships when relevant.
- **Unavailable** means a relevant route depends on access, consent, a clearer copy or another change. If nothing promising remains, the question is blocked. State the dependency in `reopen_when`. Never count an inaccessible page as negative evidence.
- **Searched** requires at least one checked observation on this lead. Cite all candidates and evidence and explain why they do or do not settle the question. For independent collections cite separate searches with distinct registered upstream sources or archival collections. Verify actual independence yourself. Different IDs alone cannot establish it.
- For searched **names**, include `nicknames` with the forms tested and their basis, or explain why no additional forms apply. If a useful nickname remains untested, mark names promising. Distinguish family testimony, documented aliases and speculative search terms. Do not expand a nickname into a formal name on a profile without evidence.
- **Inapplicable** needs a specific explanation. Use it only when the avenue cannot answer the question. A difficult search still merits assessment.
- **Exhausted** is computed only when all routes are searched or inapplicable and coverage is searched. Explain every earlier gap, cancellation or incomplete range in a top-level `gaps` note, including how it was covered or why it cannot affect this question. If still relevant, mark that avenue unavailable or promising. Omit `next` for blocked and exhausted decisions. A deadline or usage limit is a reason to pause and save progress, never to claim exhaustion.

Use `put leads` to resolve a released question with a reason and cited sources. To park work temporarily, use blocked with a dependency. Use `reopen L1` after a trigger changes. Review older exhausted leads without checklists before relying on them. The private Research view shows the current assessment. Earlier decisions remain in lead history. This checklist validates structure and links. The agent remains responsible for reasoning and scope.
