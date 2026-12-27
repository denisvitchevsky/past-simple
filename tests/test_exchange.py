"""Synthetic, private temporary projects only."""
import csv
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
import zipfile

from scripts import backup, exchange as ex, gedcom, managed_files, printing, store


class ExchangeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.data = {
            "people": [{"id": "P1", "name": "@A", "aliases": ["姓名", "A /name/"]},
                       {"id": "P2", "name": "К", "living": False},
                       {"id": "P3", "name": "=1+1"}],
            "claims": [{"id": "C1", "kind": "birth", "date": "1888-02-29",
                        "place": "Place", "person": "P2", "status": "documented",
                        "text": "test\n0 TRLR\n1 DATA", "sources": ["S1"]}],
            "relations": [{"id": "R1", "kind": "parent", "a": "P1", "b": "P2",
                           "status": "possible", "sources": ["S1"], "reasoning": "test"},
                          {"id": "R2", "kind": "adoptive", "a": "P3", "b": "P2",
                           "status": "established", "sources": ["S1"], "reasoning": "test"}],
            "sources": [{"id": "S1", "title": "כרך", "locator": "f. 4", "kind": "original"}],
        }

    def test_json_and_csv(self):
        for fmt in ("json", "csv"):
            filename = self.root / fmt
            ex.export_data(dict(self.data, meta={"token": "hidden"}, tasks=[{}], events=[{}]), fmt, filename)
            self.assertEqual(ex.import_data(fmt, filename), self.data)
            self.assertNotIn("hidden", filename.read_text(encoding="utf8"))
            with self.assertRaises(ValueError):
                ex.export_data({}, fmt, filename)
            if fmt == "csv":
                with filename.open(encoding="utf8", newline="") as f:
                    self.assertFalse(any(v.startswith(("=", "@", "+")) for row in csv.reader(f) for v in row))

    def test_disclosure_not_inherited(self):
        path = self.root / "x.json"
        path.write_text('{"people":[{"id":"A","public":true}]}', encoding="utf8")
        self.assertNotIn("public", ex.import_data("json", path)["people"][0])
        for data in ('{"people":[{"id":"A/B"}]}', '{"tasks":[]}'):
            path.write_text(data, encoding="utf8")
            with self.assertRaises(ValueError):
                ex.import_data("json", path)

    def test_gedcom_evidence_and_caution(self):
        filename = self.root / "sample.ged"
        ex.export_data(self.data, "gedcom", filename)
        text = filename.read_text(encoding="utf8")
        self.assertEqual(text.splitlines().count("0 TRLR"), 1)
        self.assertIn("2 DATE 29 FEB 1888", text)
        self.assertIn("2 SOUR @S1@", text)
        self.assertIn("1 FAMC @F1@", text)
        self.assertEqual(text.count("1 CHIL"), 1)
        self.assertIn("[possible] parent", text)
        output = ex.import_data("gedcom", filename)
        self.assertEqual(len(output["people"]), 3)
        self.assertEqual(output["people"][0]["name"], "@A")
        self.assertEqual(output["relations"][0]["kind"], "adoptive")
        self.assertEqual(output["relations"][0]["status"], "possible")
        birth = next(c for c in output["claims"] if c["kind"] == "birth")
        self.assertEqual(birth["date"], "1888-02-29")
        self.assertIn("0 TRLR", birth["text"])
        self.assertIn(output["sources"][1]["id"], birth["sources"])
        self.assertEqual(output["sources"][1]["title"], "כרך")

    def test_external_tree_does_not_confirm(self):
        base = """0 HEAD
1 GEDC
2 VERS 5.5.1
0 @P1@ INDI
1 NAME A /One/
1 DEAT
2 DATE ABT 1950
2 SOUR @S2@
3 PAGE 43
0 @P2@ INDI
1 NAME B /Two/
0 @F@ FAM
1 WIFE @P1@
1 CHIL @P2@
0 TRLR
"""
        ged = self.root / "import.ged"
        ged.write_text(base, encoding="utf-8-sig")
        data = ex.import_data("gedcom", ged)
        self.assertEqual(data["people"][0]["name"], "A One")
        death = next(c for c in data["claims"] if c["kind"] == "death")
        self.assertIn("43", death["reasoning"])
        self.assertEqual(death["status"], "possible")
        self.assertEqual(data["relations"][0]["a"], data["people"][0]["id"])
        for invalid in [base.replace("CHIL @P2@", "CHIL @P3@"), base.replace("0 TRLR", ""),
                        base.replace("@P1@", "@P2@"), base.replace("2 DATE", "4 DATE")]:
            ged.write_text(invalid, encoding="utf8")
            with self.assertRaises(ValueError):
                ex.import_data("gedcom", ged)

    def _backup(self):
        journal = self.root / "genealogy-journal"
        store.init(journal)
        original = store.Journal(journal)
        self.addCleanup(original.db.close)
        original.intake().write_text("Question", encoding="utf8")
        original.meta("confirmed", store.digest(original.intake()))
        original.save("people", self.data["people"][0])
        (journal / "Research" / "仮.txt").write_text("abc", encoding="utf8")
        (journal / "snapshots" / "old").write_text("exclude", encoding="utf8")
        (journal / ".env").write_text("exclude", encoding="utf8")
        target = self.root / "backup.zip"
        backup.backup(journal, target)
        return journal, target

    def test_verified_zip(self):
        journal, target = self._backup()
        dest = self.root / "other project"
        backup.restore(target, dest)
        self.assertEqual((dest / "Research" / "仮.txt").read_text(encoding="utf8"), "abc")
        self.assertEqual((dest / ".gitignore").read_text().strip(), "*")
        self.assertFalse((dest / ".env").exists())
        self.assertFalse((dest / "snapshots" / "old").exists())
        loaded = store.Journal(dest)
        self.addCleanup(loaded.db.close)
        self.assertTrue(loaded.confirmed())
        self.assertEqual(loaded.one("people", "P1"), self.data["people"][0])
        with self.assertRaises(ValueError):
            backup.restore(target, journal)

    def test_zip_corruption_and_names(self):
        _, target = self._backup()
        with zipfile.ZipFile(target) as z:
            files = {x: z.read(x) for x in z.namelist()}
        for i, name in enumerate(("Research/../outside", "Research/Up:stream", "../outside",
                                  "Research/CON.txt", "Research/.env", "Research/a\\b", "INTAKE.md")):
            archive = self.root / f"bad{i}.zip"
            with zipfile.ZipFile(archive, "w") as z:
                index = json.loads(files[backup._MANIFEST])
                if name != "INTAKE.md":
                    index["sha256"][name] = hashlib.sha256(b"bad").hexdigest()
                for k, v in dict(files, **{name: b"bad", backup._MANIFEST: json.dumps(index)}).items():
                    z.writestr(k, v)
            with self.assertRaises(ValueError):
                backup.restore(archive, self.root / "destination")
            self.assertFalse((self.root / "destination").exists())
            self.assertFalse((self.root / "outside").exists())

    @unittest.skipIf(os.name == "nt", "Windows symlink creation requires developer privileges")
    def test_symlink_rejected(self):
        journal, target = self._backup()
        (journal / "Research" / "link").symlink_to(target)
        with self.assertRaises(ValueError):
            backup.backup(journal, self.root / "other.zip")

    def test_cli_transfer(self):
        import subprocess
        import sys
        runner = Path(ex.__file__).resolve().parent
        def command(folder, *args, program="work.py"):
            return subprocess.run([sys.executable, "-B", str(runner / program), *args], cwd=folder,
                                  encoding="utf8", capture_output=True, check=True, timeout=20,
                                  env=dict(os.environ, PYTHONUTF8="1")).stdout
        def project(folder):
            folder.mkdir()
            command(folder, "--install", program="preflight.py")
            (folder / "genealogy-journal" / "INTAKE.md").write_text("Test case", encoding="utf8")
            command(folder, "confirm")
            command(folder, "start", "--user-ready")
        home = self.root / "from"
        project(home)
        (home / "input.json").write_text(json.dumps(self.data), encoding="utf8")
        command(home, "import", "json", "input.json")
        for fmt in ("json", "csv", "gedcom"):
            other = self.root / fmt
            project(other)
            command(home, "export", fmt, "out")
            (home / "out").rename(other / "incoming")
            command(other, "import", fmt, "incoming")
            command(other, "check")
            self.assertIn("@A", command(other, "get", "people"))
        command(home, "backup", "private.zip")
        command(home, "restore", "private.zip", "recovered")
        command(home / "recovered", "check")

    def test_review_needed_flows_to_uncertain_notes(self):
        self.data["claims"][0]["review_needed"] = True
        self.data["relations"][1]["review_needed"] = True
        output = gedcom.export_tree(self.data)
        for tag in ("1 BIRT", "1 FAMC", "1 FAMS", "1 CHIL", "0 @F"):
            self.assertNotIn(tag, output)
        self.assertIn("[uncertain · review needed] birth", output)
        self.assertIn("[uncertain · review needed] adoptive", output)

    def test_marriage_baptism_and_unmapped_events(self):
        text = """0 HEAD
1 GEDC
2 VERS 7.0
0 @P1@ INDI
1 NAME Test
1 BAPM
2 DATE 6 NOV 1870
2 PLAC Old Town
1 _MIGRATION
2 DATE 1890
2 _DETAIL Old address
1 _OTHER Untyped original
0 @P2@ INDI
1 NAME Two
0 @F1@ FAM
1 HUSB @P1@
1 WIFE @P2@
1 MARR
2 DATE 1899
2 PLAC Church
2 SOUR @S1@
3 PAGE 32
0 @S1@ SOUR
1 TITL Village register
0 TRLR"""
        data = gedcom.import_tree(text)
        marriages = [c for c in data["claims"] if c["kind"] == "marriage"]
        self.assertEqual(len(marriages), 2)
        self.assertTrue(all(c["date"] == "1899" and c["place"] == "Church"
                            and "32" in c["reasoning"] and c["status"] == "possible" for c in marriages))
        baptism = next(c for c in data["claims"] if c["kind"] == "baptism")
        self.assertEqual(baptism["date"], "1870-11-06")
        self.assertIn("_MIGRATION", data["notes"][0]["text"])
        self.assertIn("_OTHER", data["notes"][0]["text"])
        self.assertIn("Untyped original", str(data["notes"]))
        self.assertIn("Old address", str(data["notes"]))
        self.assertNotIn("1 MARR", gedcom.export_tree(data))
        for item in [*marriages, baptism, *data["relations"]]:
            item["status"] = "documented"
        self.assertEqual(gedcom.export_tree(data).count("1 MARR\n"), 1)
        self.assertIn("1 BAPM", gedcom.export_tree(data))
        data["relations"][0]["review_needed"] = True
        self.assertNotIn("1 MARR", gedcom.export_tree(data))

    def test_attachment_spelling_and_restore(self):
        root = self.root / "new"
        store.init(root)
        (root / "INTAKE.md").write_text("draft", encoding="utf8")
        doc = root / "Research" / "Cafe\u0301.tif"
        doc.write_bytes(b"test")
        actual = managed_files.canonical_attachment(root, "Research/CAFÉ.TIF")
        self.assertEqual(actual, "Research/" + next(doc.parent.iterdir()).name)
        for name in ("hidden.env", ".hidden", "CON.txt", "missing.txt", "secret.key"):
            with self.assertRaisesRegex(ValueError, name):
                managed_files.canonical_attachment(root, "Research/" + name)
        saved = "Research/Café.tif"
        db = store.Journal(root)
        db.save("sources", dict(id="S", title="Example", kind="other", locator="1",
                                path=saved, sha256=store.digest(doc)))
        db.db.close()
        target = self.root / "unicode.zip"
        dest = self.root / "restored"
        backup.backup(root, target)
        backup.restore(target, dest)
        self.assertEqual((dest / saved).read_bytes(), b"test")

    def test_browser_lookup_ignores_path(self):
        from unittest.mock import patch
        fake = self.root / "chromium"
        fake.write_text("dummy", encoding="utf8")
        fake.chmod(0o700)
        with patch.dict(os.environ, PATH=str(self.root)):
            self.assertNotEqual(str(fake), printing.find_browser())

    def test_household_groups_without_assuming_partner_or_marriage(self):
        self.data["people"].append({"id":"P4", "name":"Second child"})
        self.data["people"][0]["sex"] = "F"
        self.data["people"][1]["sex"] = "M"
        edges = self.data["relations"] = [
            dict(id=a+b, kind="parent", a=a, b=b, reasoning="cited birth", status="documented", sources=["S1"])
            for a in ("P1","P2") for b in ("P3","P4")]
        result = gedcom.export_tree(self.data)
        self.assertEqual(result.count("0 @F1@ FAM"), 1)
        self.assertNotIn("0 @F2@", result)
        self.assertIn("1 HUSB @I2@", result)
        self.assertIn("1 WIFE @I1@", result)
        self.assertEqual(result.count("1 CHIL @I"), 2)
        self.assertEqual(result.count("1 FAMC @F1@"), 2)
        self.assertEqual(result.count("1 FAMS @F1@"), 2)
        self.assertNotIn("1 MARR", result)
        imported = gedcom.import_tree(result)
        self.assertEqual([r["kind"] for r in imported["relations"]], ["parent"] * 4)
        self.assertIn("no explicit union", imported["notes"][0]["text"])
        self.assertEqual(len({r["gedcom_family"] for r in imported["relations"]}), 1)
        edges.append(dict(edges[0], id="partner1", kind="partner", a="P1", b="P2"))
        confirmed = gedcom.export_tree(self.data)
        self.assertNotIn("0 @F2@", confirmed)
        self.assertNotIn("1 MARR", confirmed)
        self.assertEqual(sum(r["kind"]=="partner" for r in gedcom.import_tree(confirmed)["relations"]),1)

    def test_stale_pair_and_unlinked_marriage(self):
        pair = self.data["relations"][1]
        pair["kind"] = "partner"
        original = [pair["a"], pair["b"]]
        event = self.data["claims"][0]
        event.update(kind="marriage", family_relation=pair["id"], family_pair=original)
        text = gedcom.export_tree(self.data)
        self.assertIn("1 MARR\n", text)
        imported = gedcom.import_tree(text)
        edge = next(r for r in imported["relations"] if r["kind"] == "partner")
        for claim in (r for r in imported["claims"] if r["kind"] == "marriage"):
            self.assertEqual(claim["family_pair"], [edge["a"], edge["b"]])
        pair["a"] = "P1"
        self.assertNotIn("1 MARR", gedcom.export_tree(self.data))
        self.assertIn("[uncertain · review needed] marriage", gedcom.export_tree(self.data))
        pair["a"] = original[0]
        del event["family_pair"]
        self.assertNotIn("1 MARR", gedcom.export_tree(self.data))
        event["family_pair"] = original
        pair["id"] = "other"
        self.assertNotIn("1 MARR", gedcom.export_tree(self.data))

    def test_preserve_maternal_slot_and_separate_unions(self):
        tree = """0 HEAD
1 GEDC
2 VERS 7.0
0 @A@ INDI
1 NAME A
0 @B@ INDI
1 NAME B
0 @C@ INDI
1 NAME C
0 @F1@ FAM
1 WIFE @A@
1 CHIL @B@
0 @F2@ FAM
1 WIFE @A@
1 CHIL @C@
0 TRLR"""
        data = gedcom.import_tree(tree)
        for edge in data["relations"]:
            edge["status"] = "established"
        text = gedcom.export_tree(data)
        self.assertEqual(text.count("1 WIFE @I1@"), 2)
        self.assertNotIn("1 HUSB", text)
        self.assertEqual(text.count("1 CHIL"), 2)

    def test_hyphenated_evidence_filename(self):
        root, _ = self._backup()
        evidence = root / "Research" / "Secret-letter.pdf"
        evidence.write_bytes(b"fictional")
        self.assertEqual(managed_files.canonical_attachment(root, "Research/Secret-letter.pdf"), "Research/Secret-letter.pdf")
        target = self.root / "new.zip"
        backup.backup(root, target)
        with zipfile.ZipFile(target) as z:
            self.assertIn("Research/Secret-letter.pdf", z.namelist())
        (root / "Research" / "secrets-private.json").write_text("{}", encoding="utf8")
        with self.assertRaisesRegex(ValueError, "secrets-private.json"):
            backup.backup(root, self.root / "blocked.zip")
