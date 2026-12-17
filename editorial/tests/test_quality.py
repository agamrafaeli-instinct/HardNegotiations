"""Regression checks for source schemas, cross-record canon, and build boundaries."""
import copy
import json
from pathlib import Path
import unittest

import test_project as fixtures

ed, web = fixtures.ed, fixtures.web
ROOT = fixtures.ROOT

class QualityTests(unittest.TestCase):
    def setUp(self): self.data=ed.load()
    def add(self,id='TEST',**changes):
        row=dict(id=id,subject='M01',attribute='profession',value='Test fixture',status='committed',provenance={'kind':'author','source':'test only'},effective_from=None,effective_to=None,supersedes=None,depends_on=[])
        row.update(changes); self.data['decisions'].append(row); return row
    def test_source_schema_rejects_invalid_structures(self):
        mutations=[
            lambda d: d['decisions'][0].update(extra='not allowed'),
            lambda d: d['decisions'][0].pop('provenance'),
            lambda d: d['decisions'][0].update(depends_on=[1]),
            lambda d: d['characters'][0].update(id=[]),
            lambda d: d.update(decisions={}),
            lambda d: d.pop('corrections'),
            lambda d: d.update(requirements={'character':[1],'couple':[]}),
        ]
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                data=copy.deepcopy(self.data); mutation(data)
                self.assertTrue(ed.validate(data))
    def test_schema_checker_rejects_unimplemented_keywords(self):
        self.assertTrue(ed.schema_check.validate_schema_keywords({'type':'string','format':'date'}))
    def test_committed_research_requires_author_approval(self):
        self.add(provenance={'kind':'research','source':'test source'})
        self.assertTrue(any('author provenance' in e for e in ed.validate(self.data)))
    def test_correction_pattern_allows_additional_details(self):
        self.add(subject='C01',attribute='property_refinance_for_husband_startup',value={'amount':650000.0,'currency':'ILS','extra':'test'})
        self.assertTrue(any('HN-001' in e for e in ed.validate(self.data)))
    def test_correction_is_specific(self):
        self.add(subject='C01',attribute='property_refinance_for_husband_startup',value={'amount':65000,'currency':'ILS'})
        self.assertEqual(ed.validate(self.data),[])
    def test_age_constraint(self):
        r=self.add(attribute='age_at_retreat',value=60)
        self.assertTrue(any('D005' in e for e in ed.validate(self.data)))
        r['value']=35
        self.assertEqual(ed.validate(self.data),[])
    def test_age_types_and_birth_dates(self):
        for attr,value in [('age_at_retreat',True),('birth_date','2030-02-30'),('protagonist','yes')]:
            data=copy.deepcopy(self.data); self.add(attribute=attr,value=value)
            with self.subTest(attr=attr): self.assertTrue(ed.validate(self.data))
            self.data=data
    def test_career_sector(self):
        self.add(attribute='career_sector',value='test sector outside canon')
        self.assertTrue(any('D006' in e for e in ed.validate(self.data)))
    def test_feasible_partial_cast_remains_undecided(self):
        for i in range(1,9): self.add(f'TESTM{i}',subject=f'M{i:02}',attribute='protagonist',value=True)
        self.assertEqual(ed.validate(self.data),[])
    def test_impossible_partial_cast_is_flagged(self):
        for i in range(1,9): self.add(f'TESTM{i}',subject=f'M{i:02}',attribute='protagonist',value=True)
        self.add('TESTF1',subject='F01',attribute='protagonist',value=False)
        self.assertTrue(any('D007' in e for e in ed.validate(self.data)))
    def test_temporally_superseded_correction_remains_binding_outside_interval(self):
        c=copy.deepcopy(self.data['corrections'][0]); c.update(id='HN-002',supersedes='HN-001',effective_from='2031-01-01')
        c['forbids']['value']['amount']=999999
        self.data['corrections'].append(c)
        r=self.add(subject='C01',attribute='property_refinance_for_husband_startup',value={'amount':650000,'currency':'ILS'},effective_from='2030-01-01',effective_to='2030-12-31')
        self.assertTrue(any('HN-001' in e for e in ed.validate(self.data)))
        r.update(effective_from='2031-01-01',effective_to=None)
        self.assertEqual(ed.validate(self.data),[])
    def test_generated_database_integrity_and_initial_provenance(self):
        con=ed.database(self.data)
        try:
            self.assertEqual(con.execute('PRAGMA integrity_check').fetchone()[0],'ok')
            self.assertEqual(con.execute('PRAGMA foreign_key_check').fetchall(),[])
            self.assertEqual(con.execute('SELECT COUNT(*) FROM characters').fetchone()[0],16)
            self.assertEqual(con.execute('SELECT COUNT(*) FROM couples').fetchone()[0],8)
            self.assertEqual(con.execute('SELECT COUNT(*) FROM corrections').fetchone()[0],1)
        finally: con.close()
        self.assertEqual(next(d for d in self.data['decisions'] if d['id']=='D003')['status'],'proposed')
        self.assertEqual(next(d for d in self.data['decisions'] if d['attribute']=='couples_context')['value'],'eight Israeli couples')

class BuildBoundaryTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.src=self.root/'src'; self.src.mkdir(); self.out=self.root/'out'
    def tearDown(self): self.tmp.cleanup()
    def test_missing_source_fails(self):
        with self.assertRaises(ValueError): web.build(self.root/'missing',self.out)
    def test_output_symlink_does_not_delete_target(self):
        target=self.root/'preserve'; target.mkdir(); marker=target/'marker'; marker.write_text('unrelated')
        self.out.symlink_to(target,target_is_directory=True)
        with self.assertRaises(ValueError): web.build(self.src,self.out)
        self.assertEqual(marker.read_text(),'unrelated')
    def test_parent_symlink_does_not_delete_target(self):
        target=self.root/'preserve'; target.mkdir(); marker=target/'marker'; marker.write_text('unrelated')
        parent=self.root/'linked'; parent.symlink_to(target,target_is_directory=True)
        with self.assertRaises(ValueError): web.build(self.src,parent/'out')
        self.assertEqual(marker.read_text(),'unrelated')
    def test_link_emphasis_does_not_modify_url(self):
        p=self.src/'test.md'
        rendered=web.inline('[Link](https://example.invalid/*text*)',p,{})
        self.assertEqual(rendered,'<a href="https://example.invalid/*text*">Link</a>')
        self.assertEqual(web.inline('**bold** and *emphasis*',p,{}),'<strong>bold</strong> and <em>emphasis</em>')
    def test_no_stub_chapter_and_no_source_changes(self):
        (self.src/'empty.md').touch()
        with self.assertRaises(ValueError): web.build(self.src,self.out)
        self.assertEqual((self.src/'empty.md').read_text(),'')
    def test_custom_nonempty_output_preserved(self):
        self.out.mkdir(); marker=self.out/'unrelated'; marker.write_text('keep')
        with self.assertRaises(ValueError): web.build(self.src,self.out)
        self.assertEqual(marker.read_text(),'keep')

if __name__=='__main__': unittest.main()
