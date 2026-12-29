"""Small NumPy forward passes for the two trained PyTorch models."""
from pathlib import Path
from functools import lru_cache
import numpy as np
from banking_events import N


@lru_cache(maxsize=2)
def weights(kind):
    with np.load(Path(__file__).with_name(kind.lower()+'.npz'), allow_pickle=False) as data:
        return dict(data)


def softmax(x):
    a = np.exp(x-x.max(axis=-1, keepdims=True))
    return a/a.sum(axis=-1, keepdims=True)


def predict(events, kind="Transformer"):
    if kind not in ("GRU", "Transformer") or not 3 <= len(events) <= 32:
        raise ValueError("Select a network and 3 to 32 events")
    if any(i < 1 or i > N for i in events):
        raise ValueError("Unknown event")
    w = weights(kind)
    def linear(x, prefix):
        return x @ w[prefix+'.weight'].T + w[prefix+'.bias']
    h = w['events.weight'][list(events)]
    if kind == 'GRU':
        state = np.zeros(32, dtype=np.float32)
        for x in h:
            r, z, n = np.split(x @ w['gru.weight_ih_l0'].T + w['gru.bias_ih_l0'], 3)
            a, b, c = np.split(state @ w['gru.weight_hh_l0'].T + w['gru.bias_hh_l0'], 3)
            reset = 1/(1+np.exp(-r-a))
            update = 1/(1+np.exp(-z-b))
            state = update*state + (1-update)*np.tanh(n+reset*c)
    else:
        steps = np.arange(len(h))
        starts = np.maximum.accumulate(np.where(np.asarray(events) == 1, steps, 0))
        h = h + w['position.weight'][steps - starts]
        def norm(x, prefix):
            x = (x-x.mean(-1, keepdims=True))/np.sqrt(x.var(-1, keepdims=True)+1e-5)
            return x*w[prefix+'.weight']+w[prefix+'.bias']
        for i in range(2):
            prefix = f'blocks.{i}.'
            att = prefix+'self_attn.'
            qkv = h @ w[att+'in_proj_weight'].T + w[att+'in_proj_bias']
            q, k, v = qkv.reshape(len(h), 3, 4, 8).transpose(1, 2, 0, 3)
            mix = softmax(q @ k.transpose(0, 2, 1)/8**.5) @ v
            out = linear(mix.transpose(1, 0, 2).reshape(len(h), 32), att+'out_proj')
            h = norm(h+out, prefix+'norm1')
            ff = linear(np.maximum(linear(h, prefix+'linear1'), 0), prefix+'linear2')
            h = norm(h+ff, prefix+'norm2')
        state = h[-1]
    return softmax(linear(state, 'head'))
