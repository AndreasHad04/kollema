"""train.py WINDOWS OUT.safetensors [--steps 3000]: trains the decoder of atlas-mini-h (Qualzz, MIT) on a folder of windows from windows.py, with its loss and its augmentation. The backbone stays as it is published.

    python windows.py labels my_windows --each 2                       windows, 2 of every papyrus
    python train.py my_windows my_net.safetensors --steps 400          a short training
    NET=my_net.safetensors python exam.py small_net.py --windows 16 --name my_net    the exam for it

The small nets of EXAM.md, small_net.safetensors among them, learned for 3,000 steps from the windows of small_net_windows.csv. Needs a CUDA card and what small_net.py needs: model.py and train.py of atlas-mini-h and the dinovol folder of villa on PYTHONPATH"""
import argparse
import importlib.util
import math
import sys
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import torch
from safetensors.torch import save_file
from torch.nn import functional as F

import model as M                                                         # model.py of atlas-mini-h

atlas = importlib.util.spec_from_file_location('atlas_train', Path(M.__file__).with_name('train.py'))   # the train.py of atlas-mini-h has the name of this file
R = importlib.util.module_from_spec(atlas)
atlas.loader.exec_module(R)


def batches(files, size, seed, threads):
    """windows read and turned in threads of this process, every epoch in a new order"""
    D, per = R.Windows(files), len(files) // size
    order = {}

    def load(k):
        e, i = divmod(k, per)
        o = order.setdefault(e, np.random.default_rng([seed, e]).permutation(len(files)))
        return [torch.from_numpy(np.stack([v.numpy() for v in vs])).pin_memory() for vs in zip(*(D[j] for j in o[i * size:(i + 1) * size]))]
    with ThreadPoolExecutor(threads) as x:
        q, k = deque(x.submit(load, j) for j in range(2 * threads)), 2 * threads
        while True:
            yield q.popleft().result()
            q.append(x.submit(load, k))
            k += 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('windows', type=Path), ap.add_argument('out', type=Path), ap.add_argument('--steps', type=int, default=3000), ap.add_argument('--batch', type=int, default=4), ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--threads', type=int, default=5), ap.add_argument('--plain', action='store_true', help='without torch.compile')
    a = ap.parse_args()
    torch.manual_seed(a.seed)
    files = sorted(p for p in a.windows.rglob('*.npz') if 'part' not in p.name and 'validation' not in p.parts)
    net = M.AtlasMiniH().cuda()
    net.set_trainable_blocks(0)
    par = dict(net.decoder.named_parameters())
    mean = {k: v.detach().clone() for k, v in par.items()}                # the running mean of the weights is what gets saved
    opt = torch.optim.AdamW(par.values(), lr=1.5e-3, weight_decay=1e-4)
    plan = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1., (s + 1) / 300) * (.02 + .98 * .5 * (1 + math.cos(math.pi * min(1., s / a.steps)))))
    if not a.plain:
        net.backbone.forward_features = torch.compile(net.backbone.forward_features)
        net.decoder.compile()
    weight, stream, t, seen = torch.tensor([0., 1., 10., .05]).cuda(), batches(files, a.batch, a.seed, a.threads), time.time(), []
    print(len(files), 'windows', a.steps, 'steps', flush=True)
    net.train()
    for step in range(1, a.steps + 1):
        ct, target, code, normal = (v.cuda(non_blocking=True) for v in next(stream))
        with torch.autocast('cuda', dtype=torch.bfloat16):
            band, n = net(ct)
        w, k = weight[code.long()], (normal ** 2).sum(1) > .25
        loss = (F.binary_cross_entropy_with_logits(band[:, 0], target.float() / 255, reduction='none') * w).sum() / w.sum().clamp(min=1.)
        if k.any():
            loss = loss + .25 * (1 - (n * normal).sum(1).abs().clamp(0, 1)[k]).mean()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(par.values(), 1.)
        opt.step(), plan.step()
        with torch.no_grad():
            for q, v in mean.items():
                v.lerp_(par[q], 1 - min(.999, (1 + step) / (10 + step)))
        seen.append(loss.item())
        if step % 100 == 0:
            print(f'step {step} loss {np.mean(seen[-100:]):.3f} {time.time() - t:.0f} s', flush=True)
    save_file({f'decoder.{k}': v.float().cpu().contiguous() for k, v in mean.items()}, str(a.out))
    print(a.out, 'written')
    sys.stdout.flush()
    stream.close()


if __name__ == '__main__':
    main()
