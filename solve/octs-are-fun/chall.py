import hashlib
import secrets

FLAG = b"idk{redacted}"




def q_mul(x, y, p):
    a1, b1, c1, d1 = x
    a2, b2, c2, d2 = y
    return [
        (a1 * a2 - b1 * b2 - c1 * c2 - d1 * d2) % p,
        (a1 * b2 + b1 * a2 + c1 * d2 - d1 * c2) % p,
        (a1 * c2 - b1 * d2 + c1 * a2 + d1 * b2) % p,
        (a1 * d2 + b1 * c2 - c1 * b2 + d1 * a2) % p,
    ]


def q_conj(x, p):
    return [x[0] % p] + [-t % p for t in x[1:]]




def o_mul(x, y, p):
    a, b = x[:4], x[4:]
    c, d = y[:4], y[4:]
    left = [(s - t) % p for s, t in zip(q_mul(a, c, p), q_mul(q_conj(d, p), b, p))]
    right = [(s + t) % p for s, t in zip(q_mul(d, a, p), q_mul(b, q_conj(c, p), p))]
    return left + right


def o_pow(x, e, p):
    
    result = [1, 0, 0, 0, 0, 0, 0, 0]
    while e:
        if e & 1:
            result = o_mul(result, x, p)
        x = o_mul(x, x, p)
        e >>= 1
    return result


def o_norm(x, p):
    return sum(t * t for t in x) % p




def keystream(shared, length):
    seed = hashlib.sha256(",".join(map(str, shared)).encode()).digest()
    return hashlib.shake_256(seed).digest(length)


def handshake(p, g):
    a = secrets.randbelow(p - 2) + 2
    b = secrets.randbelow(p - 2) + 2

    A = o_pow(g, a, p)
    B = o_pow(g, b, p)

    shared = o_pow(B, a, p)
    assert shared == o_pow(A, b, p)

    ct = bytes(m ^ k for m, k in zip(FLAG, keystream(shared, len(FLAG))))

    print(f"p = {p}")
    print(f"g = {g}")
    print(f"A = {A}")
    print(f"B = {B}")
    print(f"ct = '{ct.hex()}'")
