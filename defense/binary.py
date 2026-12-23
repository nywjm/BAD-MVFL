"""Binary security risk objective using server-visible received messages only.

The default keeps label-mass correction and ordinary donor gradients.
Isolation remains an explicit ablation, not a required claimed contribution.
No attacker identity, raw client feature, Dev/Test label, or risk routing is used.
"""
import numpy as np
import torch
import torch.nn.functional as F


def make_plan(cy, fy, seed, epoch, batch):
    """Exactly retain the previously frozen, label-visible context sampling."""
    n = len(cy)
    anchors = np.flatnonzero(fy.detach().cpu().numpy() == 1)
    ordinary = np.flatnonzero(cy.detach().cpu().numpy() == 1)
    assert n >= 9 and len(anchors), 'Eight distinct donors and a trusted positive are required'
    r = np.random.RandomState(seed + 64000 + epoch * 1000 + batch)
    donors = np.stack([r.choice(n, 8, replace=False) for _ in anchors])
    r = np.random.RandomState(seed + 67000 + epoch * 1000 + batch)
    rows = np.stack([r.choice(np.delete(np.arange(n), i), 8, replace=False) for i in range(n)])
    return {k: torch.as_tensor(v, device=cy.device) for k, v in
            dict(ta=anchors, td=donors, ca=ordinary, cd=rows[ordinary], allrows=rows).items()}


def context_grid(head, core, anchor_source, anchors, donors, split, donor_isolation):
    a, b = anchor_source[anchors], core[donors]
    if donor_isolation:
        b = b.detach()
    n, k = donors.shape
    width = a.shape[1]
    assert 0 < split < width and k == 8 and n > 0
    keep1 = torch.cat((b[:, :, :split], a[:, None, split:].expand(n, k, width-split)), 2)
    keep0 = torch.cat((a[:, None, :split].expand(n, k, split), b[:, :, split:]), 2)
    mixed = torch.stack((keep1, keep0), 1).reshape(n*2*k, width)
    q = head(mixed)
    return F.cross_entropy(q, torch.ones(len(q), dtype=torch.long, device=q.device),
                           reduction='none').reshape(n, 2, k)


def objective(head, h0, h1, cy, fy, plan, *, class_corrected=True,
              donor_isolation=False, split=40):
    """Mean of two directional worst-context risks plus conserved supervision.

    Defaults are one fixed candidate on BOTH tasks, not per-task best switches.
    The reduction order is retained from the paired security runs.
    """
    n = len(cy)
    both = torch.cat((h0, h1), 1)
    assert len(both) == n + len(fy) and 0 < split < both.shape[1]
    assert bool(torch.all((cy == 0) | (cy == 1)))
    assert bool(torch.all((fy == 0) | (fy == 1))) and len(plan['ta']) > 0
    core, trusted = both[:n], both[n:]
    q = head(both)
    lc = F.cross_entropy(q[:n], cy, reduction='none')
    lf = F.cross_entropy(q[n:], fy, reduction='none')
    negative = .25*(lc*(cy == 0)).mean() + .5*(lf*(fy == 0)).mean()
    positive = .25*(lc*(cy == 1)).mean() + .5*(lf*(fy == 1)).mean()
    tg = context_grid(head, core, trusted, plan['ta'], plan['td'], split, donor_isolation)
    trusted_risk = tg.amax(2).mean()
    if len(plan['ca']):
        og = context_grid(head, core, core, plan['ca'], plan['cd'], split, donor_isolation)
        ordinary_risk = og.amax(2).mean(1).mean()
    else:
        og = q.new_empty((0, 2, 8))
        ordinary_risk = q.sum()*0
    b1 = .25*len(plan['ca'])/n + .5*len(plan['ta'])/len(fy)
    b0 = .75-b1
    r = .125*(1 + int(len(plan['ca']) > 0))
    if class_corrected:
        multiplier = 1+r/b1
        norm = .75*multiplier
        utility = negative/.75 + positive/norm
    else:
        multiplier, norm = 1., .75+r
        utility = (negative+positive)/norm
    value = utility + (.125*trusted_risk + .125*ordinary_risk)/norm
    stats = dict(negative_mass=multiplier*b0/norm, positive_mass=(b1+r)/norm,
                 reference_negative_mass=b0/.75, reference_positive_mass=b1/.75,
                 trusted_risk=trusted_risk, ordinary_risk=ordinary_risk,
                 class_corrected=bool(class_corrected), donor_isolation=bool(donor_isolation))
    return value, stats, (q, tg, og)
