"""Synthetic queries for local retrieval, without an outside search provider."""
from pathlib import Path
import tempfile
import unittest
from scripts import lookup, store


class LookupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'journal'
        store.init(self.root)
        self.journal = store.Journal(self.root)
        self.addCleanup(self.journal.db.close)
        self.journal.save('sources', dict(id='A', title='Book', locator='page 1',
                          transcription='North\n' * 50 + 'NoRTH and Raré\nNORTH and Rare\n'))
        self.journal.save('sources', dict(id='B', title='Another', locator='Second',
                          translation='Raré\nRare'))

    def test_rare_and_shared_terms(self):
        query = dict(terms=['north', 'rare'], accent_insensitive=True)
        first = lookup.lookup(self.journal, query)
        self.assertEqual(first['matches'], 54)
        self.assertEqual(first['counts'], [dict(term='north', exact=52, suggested=0),
                                           dict(term='rare', exact=2, suggested=2)])
        self.assertIn('Rare', first['hits'][0]['excerpt'])
        self.assertEqual(first['hits'][0]['line'], 52)
        self.assertEqual(first['hits'][0]['exact'], ['north', 'rare'])
        self.assertEqual(first['next_offset'], 8)
        self.assertTrue(first['truncated'])
        pages = []
        while True:
            page = lookup.lookup(self.journal, dict(query, offset=len(pages), limit=3))
            pages.extend(page['hits'])
            if page['next_offset'] is None:
                break
        self.assertEqual(pages[:8], first['hits'])
        self.assertEqual(len(pages), 54)
        self.assertEqual(len({(p['source'], p['field'], p['line']) for p in pages}), 54)
        self.assertEqual(sum(p['suggested'] == ['rare'] for p in pages), 2)
        self.assertEqual(lookup.lookup(self.journal, dict(query, offset=100))['hits'], [])

    def test_opt_in_and_original_spelling(self):
        strict = lookup.lookup(self.journal, dict(terms=['RARE'], source='A'))
        self.assertEqual(strict['matches'], 1)
        self.assertEqual(strict['counts'][0]['suggested'], 0)
        folded = lookup.lookup(self.journal, dict(terms=['RARE'], source='A', accent_insensitive=True))
        self.assertEqual(folded['hits'][1]['excerpt'], 'NoRTH and Raré')
        self.assertEqual(folded['hits'][1]['suggested'], ['RARE'])

    def test_file_references_and_integrity(self):
        file = self.root / 'Research' / 'text.txt'
        text = 'North\n' + 'ß   ' * 200 + 'Étoile  Слово'
        file.write_text(text, encoding='utf-8-sig')
        self.journal.save('sources', dict(id='C', title='Book', locator='Test',
                          path='Research/text.txt', sha256=store.digest(file)))
        query = dict(terms=['etoile слово'], accent_insensitive=True)
        self.assertFalse(lookup.lookup(self.journal, query)['hits'])
        query['files'] = True
        hit = lookup.lookup(self.journal, query)['hits'][0]
        self.assertIn('Étoile  Слово', hit['excerpt'])
        self.assertEqual((hit['source'], hit['field'], hit['line']), ('C', 'attachment', 2))
        file.write_text('changed', encoding='utf8')
        with self.assertRaises(ValueError):
            lookup.lookup(self.journal, query)

    def test_validation_and_duplicate_terms(self):
        for extra in [dict(offset=-1), dict(offset=False), dict(limit=0), dict(terms=[]),
                      dict(accent_insensitive='yes')]:
            with self.assertRaises(ValueError):
                lookup.lookup(self.journal, {**dict(terms=['North']), **extra})
        result = lookup.lookup(self.journal, dict(terms=['Rare', 'rare']))
        self.assertEqual(len(result['hits']), 2)
        self.assertIsNone(result['next_offset'])
