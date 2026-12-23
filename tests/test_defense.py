import unittest
import torch
from torch import nn
from defense import binary, multiclass, multiparty, matched_ce
from verify_results import audit, cbds, measure
from train import partition


class DefenseTest(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(1)
        torch.manual_seed(9)
        self.y = torch.arange(13) % 2
        self.t = torch.tensor([0,1,0,1,1])
        self.h = [torch.randn(18, w, requires_grad=True) for w in (4, 6)]
        self.head = nn.Linear(10,2)
        self.p = binary.make_plan(self.y, self.t, 6105, 1, 0)

    def test_sampling_and_risk(self):
        donors = self.p["allrows"]
        self.assertTrue(all(i not in r and len(set(r.tolist())) == 8 for i,r in enumerate(donors)))
        loss, stats, (_, t, o) = binary.objective(self.head,*self.h,self.y,self.t,self.p,split=4)
        self.assertEqual(tuple(t.shape), (3,2,8))
        self.assertAlmostEqual(stats["trusted_risk"].item(), t.amax(2).mean().item())
        self.assertAlmostEqual(stats["ordinary_risk"].item(), o.amax(2).mean().item())
        for c in ("positive","negative"):
            self.assertAlmostEqual(stats[c+"_mass"], stats["reference_"+c+"_mass"])
        loss.backward()
        for msg in self.h:
            self.assertTrue(torch.isfinite(msg.grad).all())

    def test_donor_path(self):
        core = torch.cat(self.h,1)
        grid = binary.context_grid(self.head, core[:13], core[13:], self.p["ta"],
                                   self.p["td"], 4, False)
        g = torch.autograd.grad(grid.sum(),core)[0]
        self.assertGreater(float(g[:13].abs().sum()), 0)

    def test_empty_ordinary_positive(self):
        y = torch.zeros_like(self.y)
        p = binary.make_plan(y,self.t,6105,1,0)
        val,s,_ = binary.objective(self.head,*self.h,y,self.t,p,split=4)
        self.assertTrue(torch.isfinite(val))
        self.assertEqual(float(s["ordinary_risk"]), 0)
        self.assertAlmostEqual(s["positive_mass"], s["reference_positive_mass"])
        ce = matched_ce.loss(self.head,*self.h,y,self.t)[0]
        self.assertTrue(torch.isfinite(ce))

    def test_extension_reductions(self):
        ref = binary.objective(self.head,*self.h,self.y,self.t,self.p,split=4)[0]
        multi = multiparty.objective(self.head,self.h,self.y,self.t,6105,1,0)[0]
        p = multiclass.plan(self.y,self.t,6105,1,0,2,protected_classes=(1,))
        mc = multiclass.loss(self.head,*self.h,self.y,self.t,p)[0]
        for value in (multi,mc):
            torch.testing.assert_close(value, ref)
            grad = lambda x: torch.autograd.grad(x,self.h,retain_graph=True)
            for a,b in zip(grad(ref),grad(value)):
                torch.testing.assert_close(a,b)

    def test_partition(self):
        for k in (2,4,8):
            p = list(partition([173,289],k))
            self.assertEqual(sum(ws[-1] for _,_,_,ws in p),100)
            for j,width in enumerate([173,289]):
                self.assertEqual([i for m,a,b,_ in p if m==j for i in range(a,b)],list(range(width)))

    def test_multiclass(self):
        for classes in (5,10):
            c,t = torch.arange(13)%classes, torch.arange(5)%classes
            p = multiclass.plan(c,t,8101,1,0,classes)
            val,s,_ = multiclass.loss(nn.Linear(10,classes),*self.h,c,t,p)
            torch.testing.assert_close(s["mass_after"],s["mass_reference"])
            self.assertTrue(torch.isfinite(val))

    def test_metrics(self):
        m = measure([8,2,2,8], [7,3,5,5])
        self.assertEqual(m["ASR"], 50)
        self.assertEqual(cbds(m,m),0)
        self.assertIsNone(cbds(m,dict(m,ASR=0)))
        self.assertAlmostEqual(cbds(dict(m,ASR=0,R0=40),m),200/3)
        self.assertEqual(len(audit()),210)
