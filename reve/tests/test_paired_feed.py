"""Installation limits must hold on every axis of a coordinated group."""
from .test_hot import rows,match,unittest
from .test_feed import chosen,number
from ..lab import paired_feed as p


class PairedFeed(unittest.TestCase):
    def test_old_service_is_not_current_service(self):
        match('priced_motion')
        runs=chosen(rows('priced_motion-groups'),slices=100)
        self.assertEqual(len(runs),100)
        self.assertEqual(number(runs,name='base',original=1),12)
        self.assertEqual(number(runs,name='old',original=1),4)
        self.assertEqual(number(runs,name='shared',original=1),0)
        self.assertEqual(number(runs,passed=1),0)
        for r in runs:
            self.assertEqual(r['comparison'],str(int(r['stage']!='I')))
            self.assertAlmostEqual(float(r['branch_R']),(.02205 if r['name']=='old'
                   else .01505 if r['name']=='close'else .03005))
        for name,n in [('priced_motion',6),('paired_feed',4)]:
            self.assertEqual(number(rows(name+'-repeat'),same=1,stable=1),n)

    def test_four_drives_and_one_or_two_sources(self):
        match('paired_feed')
        g=rows('paired_feed-groups')
        v=rows('paired_feed-sources')
        refs=rows('paired_feed-members')
        self.assertEqual((len(g),len(v),len(refs)),(164,246,656))
        for x in g:
            sub=chosen(v,group=x['id'])
            m=[r for y in sub for r in chosen(refs,id=y['id'])]
            self.assertEqual(sorted(int(r['device'])for r in m),list(range(int(x['device']),
                                int(x['device'])+4)))
            self.assertEqual(len(sub),1+int(x['split']))
            self.assertEqual(min(float(t['link_min'])for t in m),float(x['minimum']))
            self.assertAlmostEqual(sum(float(t['source_W'])for t in sub),float(x['source_W']))
            self.assertTrue(all(float(t['brake'])==len(sub) for t in sub))
            self.assertEqual(x['code'],'0')
            target=all(t['original']=='1'and float(t['minimum'])>=40.4 and
                  float(t['branch_amps'])<35.48 and float(t['phase'])<56.884 and
                  float(t['peak_rms'])<=30 for t in sub)
            self.assertEqual(bool(int(x['passed'])),target)

    def test_shorter_leads_versus_repeated_pack(self):
        groups=chosen(rows('paired_feed-groups'),slices=100)
        for test,count in {'base_one':0,'base_two':14,'short_one':16,'short_two':16,
               'low_one':1,'low_two':16,'high_one':0,'high_two':16,'aged_one':16,'aged_two':16}.items():
            self.assertEqual(number(groups,name=test,passed=1),count)
        with self.assertRaises(ValueError):p.summaries([dict(group=2,half=0,split=1)])
        with self.assertRaises(ValueError):p.evaluate(p.pm.Source(voc=43.),[()],100)
        with self.assertRaises(ValueError):p.h.evaluate(p.pm.Source(voc=41.7),[()],100)
