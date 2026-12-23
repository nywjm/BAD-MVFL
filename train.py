"""Clean-input reference trainer for pre-extracted, aligned feature views."""
import argparse
from pathlib import Path

import numpy as np
import torch
from torch import nn

from defense import binary, matched_ce, multiparty
from verify_results import TASKS, config


def load_data(folder, cfg, smoke, seed):
    split = {}
    rng = np.random.RandomState(seed)
    known = set()
    for name, count in [("ordinary", cfg["train"]), ("trusted", 334), ("dev", cfg["dev"])]:
        if smoke:
            rows = {"ordinary": 32, "trusted": 12, "dev": 24}[name]
            y = (np.arange(rows) % 2).astype("int64")
            xx = [rng.standard_normal((rows, w)).astype("float32") for w in cfg["input_dims"]]
        else:
            with np.load(folder / (name + ".npz"), allow_pickle=False) as z:
                xx, y, ids = [z["x0"], z["x1"]], z["y"], z["id"]
                if ids.shape != (count,) or ids.dtype.kind not in "iu" or len(set(ids)) != count:
                    raise ValueError("Use distinct, globally aligned integer IDs.")
                if known.intersection(ids):
                    raise ValueError("Entity leakage between splits")
                known.update(ids)
            if y.shape != (count,) or y.dtype.kind not in "iu" or set(y) != {0,1}:
                raise ValueError("Expected binary integer labels and the configured split size")
            if name == "trusted" and [int(sum(y==i)) for i in [0,1]] != cfg["trusted_counts"]:
                raise ValueError("Trusted class counts do not match")
            if any(x.shape != (count,w) or x.dtype.kind!="f" or not np.isfinite(x).all()
                   for x,w in zip(xx,cfg["input_dims"])):
                raise ValueError("Wrong view shape or nonfinite feature")
        split[name] = xx, y
    return split

def partition(dims, clients):
    q = clients//2
    for m, (width, hidden, out) in enumerate(zip(dims, [[320,160,80],[500,250,125]], [40,60])):
        for j in range(q):
            lo, hi = j*width//q, (j+1)*width//q
            yield m, lo, hi, [hi-lo] + hidden + [out//q]


def encoder(widths):
    layers = []
    for a,b in zip(widths, widths[1:]):
        layers.extend([nn.Linear(a,b), nn.ReLU()])
    return nn.Sequential(*layers)


def train(args):
    cfg = config(args.dataset)
    seed = cfg["seeds"][args.seed_index]
    torch.manual_seed(seed)
    torch.set_num_threads(2)
    device = torch.device(args.device)
    inputs = load_data(args.data, cfg, args.smoke, seed)
    slots = list(partition(cfg["input_dims"], args.clients))
    def prepare(key):
        xx, y = inputs[key]
        return ([torch.as_tensor(xx[m][:,lo:hi], dtype=torch.float32, device=device)
                 for m,lo,hi,_ in slots], torch.as_tensor(y, dtype=torch.long, device=device))
    x, y = prepare("ordinary")
    z, fy = prepare("trusted")
    dev, target = prepare("dev")
    head = nn.Sequential(nn.Linear(100,64), nn.ReLU(), nn.Linear(64,2)).to(device)
    clients = [encoder(ws).to(device) for _,_,_,ws in slots]
    optim = [torch.optim.Adam(net.parameters(), lr=.001, weight_decay=0., foreach=False)
             for net in [head] + clients]
    epochs = 2 if args.smoke else args.epochs
    for epoch in range(epochs):
        order = np.random.RandomState(seed+epoch).permutation(len(y))
        for batch, start in enumerate(range(0, len(order), 256)):
            ids = torch.as_tensor(order[start:start+256], device=device)
            cy = y[ids]
            for opt in optim:
                opt.zero_grad(set_to_none=True)
            warmup = epoch == 0 or args.method == "plain"
            local = [net(view[ids] if warmup else torch.cat([view[ids], trust], 0))
                     for net,view,trust in zip(clients,x,z)]
            received = [h.detach().requires_grad_(True) for h in local]
            if warmup:
                loss = nn.functional.cross_entropy(head(torch.cat(received,1)), cy)
            elif args.method == "matched":
                q = args.clients//2
                loss = matched_ce.loss(head, torch.cat(received[:q],1),
                                       torch.cat(received[q:],1), cy, fy)[0]
            elif args.clients == 2:
                plan = binary.make_plan(cy, fy, seed, epoch, batch)
                loss = binary.objective(head, *received, cy, fy, plan)[0]
            else:
                loss = multiparty.objective(head, received, cy, fy, seed, epoch, batch)[0]

            loss.backward()
            grads = [r.grad for r in received]
            if not torch.isfinite(loss) or not all(torch.isfinite(g).all() for g in grads):
                raise FloatingPointError("Invalid loss or returned gradient")
            torch.autograd.backward(local, grads)
            for opt in optim:
                opt.step()
    with torch.no_grad():
        pred = head(torch.cat([net(t) for net,t in zip(clients,dev)],1))
    if args.smoke:
        if not torch.isfinite(pred).all():
            raise FloatingPointError("Nonfinite evaluation")
        print(f"PASS: synthetic only | {args.dataset} | K={args.clients} | {args.method} | no paper metrics")
    else:
        print(f"Clean-input sanity run only. Seed {seed}, {epochs} epochs, "
              f"Dev accuracy {100*(pred.argmax(1)==target).float().mean().item():.2f}%.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--smoke", action="store_true")
    src.add_argument("--data", type=Path, help="Directory of three local NPZ files")
    ap.add_argument("--dataset", choices=TASKS, default=TASKS[0])
    ap.add_argument("--clients", choices=[2,4,8], type=int, default=2)
    ap.add_argument("--method", choices=["plain","matched","ours"], default="ours")
    ap.add_argument("--seed-index", choices=range(5), type=int, default=0)
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--device", choices=["cpu","cuda"], default="cpu")
    options = ap.parse_args()
    if options.epochs < 2:
        ap.error("Allow at least one warm-up and one training epoch")
    train(options)
