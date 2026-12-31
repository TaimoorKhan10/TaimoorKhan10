"""A small causal attention model for single-query associative recall, in NumPy."""
import numpy as np

SLOTS = 8
N = 16  # disjoint vocabularies for keys (0..15) and values (16..31)
WIDTH = 32
LENGTH = 2 * SLOTS + 1
DISTANCE = np.subtract.outer(np.arange(LENGTH), np.arange(LENGTH))
MASK = np.where(DISTANCE >= 0, 0., -np.inf).astype('f')
SCALE = np.float32(WIDTH ** -0.5)


def init(seed):
    rng = np.random.default_rng(seed)
    def matrix(a, b, sd):
        return rng.normal(0, sd, (a, b)).astype('f')
    return {'E': matrix(2*N, WIDTH, 0.3),
            'W1': matrix(WIDTH, 3*WIDTH, SCALE),
            'W2': matrix(WIDTH, 3*WIDTH, SCALE),
            'U': matrix(WIDTH, N, SCALE),
            'b1': np.zeros(LENGTH, 'f'), 'b2': np.zeros(LENGTH, 'f')}


def softmax(x):
    a = np.exp(x - x.max(axis=-1, keepdims=True))
    return a / a.sum(axis=-1, keepdims=True)


def transpose(x):
    return x.swapaxes(-1, -2)


def outer(x, y):
    return x.reshape(-1, x.shape[-1]).T @ y.reshape(-1, y.shape[-1])


def attend(x, w, bias, last=False):
    q, k, v = np.split(x @ w, 3, axis=-1)
    rows = slice(-1, None) if last else slice(None)
    q = q[:, rows]
    d = DISTANCE[rows]
    a = softmax((q @ transpose(k)) * SCALE + MASK[rows] + bias[d])
    return a @ v, (x, w, q, k, v, a, d)


def backward(grad, cache):
    x, w, q, k, v, a, d = cache
    da = grad @ transpose(v)
    ds = a * (da - (da*a).sum(axis=-1, keepdims=True))
    db = np.bincount(d.clip(0).ravel(), ds.sum(axis=0).ravel(), minlength=LENGTH)
    dq = np.zeros_like(x)
    dq[:, -q.shape[1]:] = (ds @ k) * SCALE
    dk = (transpose(ds) @ q) * SCALE
    dv = transpose(a) @ grad
    combined = np.concatenate([dq, dk, dv], axis=-1)
    return combined @ w.T, outer(x, combined), db.astype(w.dtype)


def forward(p, tokens):
    x = p['E'][tokens]
    h, first = attend(x, p['W1'], p['b1'])
    y, second = attend(x + h, p['W2'], p['b2'], last=True)
    return y[:, 0] @ p['U'], (first, second, y[:, 0])


def loss_grad(p, tokens, targets):
    logits, (first, second, y) = forward(p, tokens)
    rows = np.arange(len(tokens))
    z = logits - logits.max(axis=1, keepdims=True)
    loss = np.mean(np.log(np.exp(z).sum(axis=1)) - z[rows, targets])
    dl = softmax(z)
    dl[rows, targets] -= 1
    dl /= len(rows)
    dh, dw2, db2 = backward((dl @ p['U'].T)[:, None], second)
    dx, dw1, db1 = backward(dh, first)
    de = np.zeros_like(p['E'])
    np.add.at(de, tokens, dx + dh)
    return loss, {'E': de, 'W1': dw1, 'W2': dw2, 'b1': db1,
                  'b2': db2, 'U': y.T @ dl}


def adam(p, grad, state, step, lr=0.006):
    for key, g in grad.items():
        if key not in state:
            state[key] = (np.zeros_like(g), np.zeros_like(g))
        m, v = state[key]
        m *= 0.9
        m += 0.1*g
        v *= 0.999
        v += 0.001*g*g
        p[key] -= lr * (m/(1-0.9**step)) / (np.sqrt(v/(1-0.999**step)) + 1e-8)


MODES = ('unique', 'position', 'update', 'repeat')


def sample(rng, batch, mode):
    # All modes consume identical random draws. Each row has a fresh dictionary.
    if mode not in MODES:
        raise ValueError(mode)
    rows = np.arange(batch)
    draws = rng.random((batch, 2, N)).argsort(axis=-1)
    keys, values = draws[:, :, :SLOTS].transpose(1, 0, 2)
    chosen = rng.random((batch,SLOTS)).argsort(axis=1)
    first, last = np.sort(chosen[:, :2],axis=1).T
    single = chosen[:, 0]
    mixed = rng.random(batch) < 0.25
    query = np.where(mixed, last, single) if mode != 'unique' else single
    # In repeat mode, replace up to two more preceding records with
    # the original write. The query, answer and last-write slot stay fixed.
    extra = rng.integers(0, 3, batch)
    if mode in ('update', 'repeat'):
        keys[rows[mixed], first[mixed]] = keys[rows[mixed], last[mixed]]
    if mode == 'repeat':
        eligible = (chosen < last[:, None]) & (chosen != first[:, None])
        use = mixed[:, None] & eligible & (eligible.cumsum(1) <= extra[:, None])
        r, c = np.where(use)
        keys[r, chosen[r,c]] = keys[r, last[r]]
        values[r, chosen[r,c]] = values[r, first[r]]
    x = np.empty((batch, LENGTH), dtype=int)
    x[:, :-1:2], x[:, 1::2] = keys, values + N
    x[:, -1] = keys[rows, query]
    return x, values[rows, query]


def train(seed, mode, steps=1200):
    rng = np.random.default_rng(1000 + seed)
    p, state = init(seed), {}
    history = []
    for step in range(1, steps+1):
        tokens, targets = sample(rng, 64, mode)
        loss, grad = loss_grad(p, tokens, targets)
        adam(p, grad, state, step)
        if step % 100 == 0:
            history.append(float(loss))
    return p, history
