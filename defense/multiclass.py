"""Two-party multiclass contextual-risk objective.

Inputs are received messages, active-party labels, sampled donor indices and the
server's own head. No target class, poison identity, raw feature, Test or Dev API.
Default: protect EVERY class. protected_classes=(1,) is only a verification path
for exact reduction to the binary objective, not a new experiment.
"""
import numpy as np
import torch
import torch.nn.functional as F


def plan(cy, fy, seed, epoch, batch, n_classes, m_ctx=8, protected_classes=None):
    protected = tuple(range(n_classes)) if protected_classes is None else tuple(protected_classes)
    assert protected and len(set(protected)) == len(protected)
    assert all(0 <= c < n_classes for c in protected)
    B = len(cy)
    assert B > m_ctx >= 1 and len(fy)
    y = cy.detach().cpu().numpy()
    labels = fy.detach().cpu().numpy()
    assert np.all((y >= 0) & (y < n_classes))
    assert np.all((labels >= 0) & (labels < n_classes))
    ta = np.flatnonzero(np.isin(labels, protected))
    ca = np.flatnonzero(np.isin(y, protected))
    rng = np.random.RandomState(seed + 64000 + epoch * 1000 + batch)
    td = np.stack([rng.choice(B, m_ctx, replace=False) for _ in ta]) if len(ta) else np.empty((0, m_ctx), dtype=np.int64)
    rng = np.random.RandomState(seed + 67000 + epoch * 1000 + batch)
    allrows = np.stack([rng.choice(np.delete(np.arange(B), i), m_ctx, replace=False) for i in range(B)])
    return {k: torch.as_tensor(v, device=cy.device, dtype=torch.long) for k, v in
            {'ta': ta, 'td': td, 'ca': ca, 'cd': allrows[ca], 'allrows': allrows}.items()}


def context_grid(head, core, fit, anchor_y, anchors, donors, split):
    """Grid: anchor x two retained-party directions x sampled contexts.

    All donors remain differentiable. No donor quarantine, class matching or
    attacker-aware routing is added. Context labels are the anchor's class.
    """
    n, m = donors.shape
    if n == 0:
        return core.new_empty((0, 2, m))
    a, d = fit[anchors], core[donors]
    assert 0 < split < a.shape[1]
    x0 = torch.cat((d[:, :, :split], a[:, None, split:].expand(n, m, a.shape[1] - split)), 2)
    x1 = torch.cat((a[:, None, :split].expand(n, m, split), d[:, :, split:]), 2)
    mixed = torch.stack((x0, x1), 1).reshape(n * 2 * m, a.shape[1])
    logits = head(mixed)
    targets = anchor_y[anchors, None, None].expand(n, 2, m).reshape(-1)
    return F.cross_entropy(logits, targets, reduction='none').reshape(n, 2, m)


def supervision_mass(cy, fy, p, n_classes, lambda_T=.125, lambda_o=.125):
    assert lambda_T >= 0 and lambda_o >= 0
    bc = torch.bincount(cy, minlength=n_classes).to(torch.float64) / len(cy) * .25
    bt = torch.bincount(fy, minlength=n_classes).to(torch.float64) / len(fy) * .5
    base = bc + bt
    risk = torch.zeros_like(base)
    for labels, indices, coefficient in ((cy, p['ca'], lambda_o), (fy, p['ta'], lambda_T)):
        if len(indices):
            risk += torch.bincount(labels[indices], minlength=n_classes).to(torch.float64) / len(indices) * coefficient
    active = base > 0
    assert bool((risk[~active] == 0).all())
    ratio = torch.zeros_like(base)
    ratio[active] = risk[active] / base[active]
    common = 1. + ratio[active].max()
    multiplier = common - ratio
    normalizer = .75 * common
    after = (multiplier * base + risk) / normalizer
    reference = base / .75
    assert bool((multiplier[active] >= 1. - 1e-12).all())
    assert torch.allclose(after, reference, rtol=1e-12, atol=1e-12)
    return {'base': base, 'risk': risk, 'multiplier': multiplier,
            'normalizer': normalizer, 'mass_after': after, 'mass_reference': reference}


def loss(head, h0, h1, cy, fy, p, lambda_T=.125, lambda_o=.125):
    B = len(cy)
    assert len(h0) == len(h1) == B + len(fy)
    both = torch.cat((h0, h1), 1)
    logits = head(both)
    K = logits.shape[1]
    core_ce = F.cross_entropy(logits[:B], cy, reduction='none')
    fit_ce = F.cross_entropy(logits[B:], fy, reduction='none')
    masses = supervision_mass(cy, fy, p, K, lambda_T, lambda_o)
    multipliers = masses['multiplier'].to(logits.dtype)
    Z = masses['normalizer'].to(logits.dtype)
    utility = (.25 * (core_ce * multipliers[cy]).mean()
               + .5 * (fit_ce * multipliers[fy]).mean()) / Z
    zero = logits.sum() * 0.
    if lambda_T and len(p['ta']):
        tg = context_grid(head, both[:B], both[B:], fy, p['ta'], p['td'], h0.shape[1])
        rt = tg.amax(2).mean()
    else:
        tg, rt = logits.new_empty((0, 2, p['td'].shape[1])), zero
    if lambda_o and len(p['ca']):
        og = context_grid(head, both[:B], both[:B], cy, p['ca'], p['cd'], h0.shape[1])
        ro = og.amax(2).mean()
    else:
        og, ro = logits.new_empty((0, 2, p['cd'].shape[1])), zero
    value = utility + (lambda_T * rt + lambda_o * ro) / Z
    return value, {'loss': value, 'core_CE': core_ce.mean(), 'trusted_CE': fit_ce.mean(),
                   'trusted_risk': rt, 'ordinary_risk': ro, 'utility': utility,
                   'correct': (logits[:B].argmax(1) == cy).sum(), **masses}, (logits, tg, og)


def conflict_audit(labels, donor_rows):
    """Train-domain plan audit, NEVER an input to fitting or donor selection.

    Reciprocal directed anchor/donor edges with different class labels imply
    identical mixed vectors can be requested with contradictory anchor targets.
    This reports sample-pair provenance only; it does not prove CDA failure.
    """
    labels = np.asarray(labels)
    donor_rows = np.asarray(donor_rows)
    edges = {(i, int(j)) for i, row in enumerate(donor_rows) for j in row}
    reciprocal = {(min(i, j), max(i, j)) for i, j in edges if (j, i) in edges}
    conflict = sum(labels[i] != labels[j] for i, j in reciprocal)
    return {'directed_donor_edges': len(edges), 'reciprocal_pairs': len(reciprocal),
            'cross_class_reciprocal_pairs': int(conflict),
            'contradictory_mixed_vectors': int(2 * conflict),
            'interpretation': 'finite-plan conflicting targets; not a proof of normal-input performance loss'}
