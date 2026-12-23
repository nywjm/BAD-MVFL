"""Offline preprocessing helpers. Input: aligned, locally licensed records; no network."""
import numpy as np


def tr_op_groups(groups, y):
    """Group is an integer component ID; rows must keep the original corpus order."""
    from sklearn.model_selection import GroupShuffleSplit, train_test_split
    y, groups = np.asarray(y), np.asarray(groups)
    idx = np.arange(len(y))
    pool, rest = next(GroupShuffleSplit(n_splits=1, train_size=.7, random_state=5901)
                      .split(idx, groups=groups))
    dev, test = next(GroupShuffleSplit(n_splits=1, train_size=.5, random_state=5902)
                     .split(rest, groups=groups[rest]))
    rng = np.random.RandomState(5903)
    reps = np.array([rng.choice(pool[groups[pool] == g]) for g in sorted(set(groups[pool]))])
    _, trusted = train_test_split(reps, test_size=round(.05*len(pool)),
                                  stratify=y[reps], random_state=5903)
    ordinary = pool[~np.isin(groups[pool], groups[trusted])]
    left, right = train_test_split(trusted, test_size=(len(trusted)+1)//2,
                                   stratify=y[trusted], random_state=5904)
    return dict(ordinary=np.sort(ordinary), trusted=np.r_[np.sort(left), np.sort(right)],
                dev=np.sort(rest[dev]), test=np.sort(rest[test]))


def kronodroid_groups(groups, y):
    """Group-safe train/dev/test folds, class-balanced trusted subset from train only."""
    from sklearn.model_selection import StratifiedGroupKFold
    y, groups = np.asarray(y), np.asarray(groups)
    fold = np.full(len(y), -1)
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=7101)
    for f, (_, held) in enumerate(cv.split(np.arange(len(y)), y, groups)):
        fold[held] = f
    train = np.flatnonzero(fold >= 2)
    rng = np.random.RandomState(7102)
    left, right = [], []
    for c, n in [(0,84),(1,83)]:
        ids = rng.permutation(train[y[train] == c])
        if len(ids) < 167:
            raise ValueError("Insufficient training support for trusted selection")
        left.extend(ids[:n])
        right.extend(ids[n:167])
    trusted = np.r_[rng.permutation(left),rng.permutation(right)]
    return dict(ordinary=np.setdiff1d(train,trusted),trusted=trusted,
                dev=np.flatnonzero(fold==1),test=np.flatnonzero(fold==0))

def export_features(out, views, y, splits):
    """Given two preprocessed full-row matrices, export only three non-Test splits."""
    from pathlib import Path
    output = Path(out)
    y = np.asarray(y)
    ids = np.concatenate([splits[k] for k in ("ordinary","trusted","dev","test")])
    if len(set(ids)) != len(ids) or min(ids)<0 or max(ids)>=len(y):
        raise ValueError("Split IDs must be in range and disjoint")
    a, b = map(np.asarray, views)
    if any(v.ndim != 2 or len(v) != len(y) for v in [a,b]):
        raise ValueError("Expected two aligned matrices")
    output.mkdir(parents=True, exist_ok=False)
    for key in ("ordinary","trusted","dev"):
        i = np.asarray(splits[key])
        np.savez_compressed(output/(key+".npz"), id=i, y=y[i], x0=a[i], x1=b[i])
