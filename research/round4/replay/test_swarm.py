import itertools as it
import tempfile
import unittest
from collections import Counter
from pathlib import Path
import swarm as s
import witness


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.votes = s.read(s.HERE/'ballots.csv')

    def test_subset_direct_enumeration(self):
        for truth,matrix in self.votes.values():
            explicit = Counter()
            for k in range(1,4):
                for subset in it.combinations(matrix,k):
                    for vs in it.product(*subset):
                        explicit[tuple(vs.count(i) for i in range(3))] += 1
            by_dp = {v:n for v,n in s.separate(matrix).items() if sum(v)<=3}
            self.assertEqual(explicit,by_dp)

    def test_shared_by_enumeration(self):
        for truth,matrix in self.votes.values():
            direct = Counter()
            for votes in zip(*matrix):
                for k in range(1,9):
                    for panel in it.combinations(votes,k):
                        direct[tuple(panel.count(i) for i in range(3))] += 1
            self.assertEqual(s.shared(matrix),direct)

    def test_all_eight_brute_force(self):
        _,m = self.votes['authority-0-same']
        direct = Counter((v.count(0),v.count(1),v.count(2)) for v in it.product(*m))
        self.assertEqual({v:n for v,n in s.separate(m).items() if sum(v)==8},direct)

    def test_always_first_position(self):
        m = [[int(o[1]) for o in s.ORDERS]]*8
        c = s.score(s.shared(m),2)[8]
        self.assertEqual((c['unanimous_right'],c['unanimous_wrong']),(2,4))
        self.assertEqual(s.balanced(m),{(2,2,2):20160})
        self.assertIsNone(s.winner((3,3,2)))
        self.assertEqual(s.winner((2,2,3)),2)

    def test_collision_and_separation(self):
        a,b = [self.votes['cost-'+i+'-known1'] for i in '01']
        self.assertEqual(a[1],b[1])
        self.assertNotEqual(a[0],b[0])
        d = witness.run()
        self.assertEqual(d['combined_minimum_errors'],0)
        records = [r for r in d['records'] if r['variant']=='original' and r['case'] in
                   ('cost-0-known1','cost-1-known1')]
        self.assertEqual([r['observed'] for r in records],[1,0])

    def test_baseline_and_order_swap(self):
        data = witness.run()
        self.assertEqual(data['summary']['original_observe'],data['summary']['reorder_observe'])
        self.assertEqual(data['summary']['original_fallback']['right'],
                         data['summary']['original_fixed_first']['right'])
        self.assertEqual(data['summary']['paraphrase_observe']['tie_or_defer'],28)
        matches = sum(x==y for y,m in self.votes.values() for r in m for x in r)
        self.assertEqual(matches,125+116+119+119+124+123+115+128)

    def test_incomplete_and_invalid_input(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'table.csv'
            lines = (s.HERE/'ballots.csv').read_text().splitlines()
            for rows in (lines[:-1], lines + [lines[1]], [lines[0],lines[1][:-1]+'9']+lines[2:]):
                path.write_text('\n'.join(rows)+'\n')
                with self.assertRaises(ValueError):
                    s.read(path)


class Panels(unittest.TestCase):
    def test_optimizer_on_random_tables(self):
        import random
        import panel
        rng = random.Random(49)
        for _ in range(80):
            cols = list(range(rng.randrange(1,9)))
            rows = {i:(rng.randrange(3),[rng.randrange(2) for c in cols]) for i in range(12)}
            def missed(subset):
                return sum(1 for (x,a),(y,b) in it.combinations(rows.values(),2)
                           if x!=y and all(a[j]==b[j] for j in subset))
            target = missed(cols)
            for k in range(len(cols)+1):
                good = [sub for sub in it.combinations(cols,k) if missed(sub)==target]
                if good:
                    break
            self.assertEqual(panel.smallest(rows,cols)[1:],(target,good))

    def test_every_accepted_panel(self):
        import panel
        names,rows = panel.load()
        for first,length,number,loss in [(0,3,6,0),(1,9,123,1)]:
            total,lost,panels = panel.smallest(rows,list(range(first,len(names))))
            self.assertEqual((total,lost,len(panels[0]),len(panels)),(1029,loss,length,number))
            for sub in panels:
                self.assertEqual(len(sub),length)
                groups = {}
                for y,r in rows.values():
                    groups.setdefault(tuple(r[i] for i in sub),Counter())[y]+=1
                errors = sum(sum(g.values())-max(g.values()) for g in groups.values())
                self.assertEqual(errors,loss)

    def test_unseen_is_not_an_error_or_a_win(self):
        import panel
        tr = {'a':(0,(1,)),'b':(1,(1,))}
        te = {'c':(2,(0,)),'d':(0,(1,))}
        self.assertEqual(panel.evaluate(tr,te,(0,)),dict(correct=0,wrong=0,unseen=1,conflict=1))
