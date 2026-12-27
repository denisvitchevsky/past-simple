"""GEDCOM import and export with conservative handling of evidence and family roles."""
from collections import Counter, defaultdict
import datetime as dt
import hashlib
import json
import re

if __package__:
    from .store import require
else:
    from store import require

LOSS = ("GEDCOM 7 subset. Only documented and established links are structural. "
             "Other conclusions are notes. Import treats tree assertions as candidates. "
             "Review citations, names, dates, partnerships and pedigree roles. "
             "Research history, private policy, media and custom fields require backup.")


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


def export_tree(data):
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
            require(sid in sources, "Missing source in GEDCOM export")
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
        require(isinstance(family, str), "Expected a GEDCOM family identifier")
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
        require(match, f"Malformed GEDCOM at line {n}")
        level, ref, tag, value = match.groups()
        level = int(level)
        require(level < len(stack), f"Skipped GEDCOM level at line {n}")
        require(not ref or ref not in seen, "Duplicate GEDCOM pointer")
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
    require(root.children and root.children[0].tag == "HEAD"
          and root.children[-1].tag == "TRLR", "Missing GEDCOM header or trailer")
    return root


def import_tree(text):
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
        require(indi.ref, "Missing individual pointer")
        pid = ids[indi.ref] = key + "P" + str(n)
        names = [x.value.replace("/", "").strip() for x in indi.select("NAME") if x.value.strip(" /")]
        people.append(dict(id=pid, name=names[0] if names else indi.ref, aliases=names[1:]))
        for link in indi.select("FAMC"):
            pedigrees[(indi.ref, link.value)] = (link.get("PEDI"), link.get("STAT"))
        for event in indi.children:
            if event.tag not in ("FAMS", "FAMC", "SOUR"):
                collect_event(indi, pid, event, individual_tags)
    require(people, "No individuals found in GEDCOM")
    ambiguous_families = 0
    for number, fam in enumerate(root.select("FAM"), 1):
        parent_roles = {p.value: p.tag for p in fam.children if p.tag in ("HUSB", "WIFE")}
        parents = [p.value for p in fam.children if p.tag in ("HUSB", "WIFE") and p.value != "@VOID@"]
        kids = [c.value for c in fam.select("CHIL") if c.value != "@VOID@"]
        require(all(x in ids for x in parents + kids), "Unresolved family pointer")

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
    notice = LOSS
    if ambiguous_families:
        notice += f" {ambiguous_families} shared-parent families have no explicit union. Check adult roles."
    if preserved:
        notice += " Skipped structured mapping. Check raw notes for " + ", ".join(
            f"{tag} ({count})" for tag, count in sorted(preserved.items())) + "."
    return dict(people=people, sources=source_rows, claims=claims, relations=relations,
                notes=[dict(id=key + "N1", title="GEDCOM import limitations", text=notice, kind="other"),
                       *raw_notes])
