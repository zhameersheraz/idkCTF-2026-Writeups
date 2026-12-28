#include <stdio.h>

#define N 200005

int Lc[N], Rc[N], sz[N], rv[N];
unsigned pr[N];
long long val[N], sm[N];
unsigned rng = 2463534242u;

unsigned nxt(void) {
    rng ^= rng << 13;
    rng ^= rng >> 17;
    rng ^= rng << 5;
    return rng;
}

static void upd(int t) {
    sz[t] = sz[Lc[t]] + sz[Rc[t]] + 1;
    sm[t] = sm[Lc[t]] + sm[Rc[t]] + val[t];
}

static void app(int t) {
    if (t) {
        int x = Lc[t];
        Lc[t] = Rc[t];
        Rc[t] = x;
        rv[t] ^= 1;
    }
}

static void push(int t) {
    if (rv[t]) {
        app(Lc[t]);
        app(Rc[t]);
        rv[t] = 0;
    }
}

static void split(int t, int k, int *a, int *b) {
    if (!t) {
        *a = *b = 0;
        return;
    }
    push(t);
    if (sz[Lc[t]] >= k) {
        *b = t;
        split(Lc[t], k, a, &Lc[t]);
    } else {
        *a = t;
        split(Rc[t], k - sz[Lc[t]] - 1, &Rc[t], b);
    }
    upd(t);
}

static int merge(int a, int b) {
    if (!a) return b;
    if (!b) return a;
    if (pr[a] > pr[b]) {
        push(a);
        Rc[a] = merge(Rc[a], b);
        upd(a);
        return a;
    }
    push(b);
    Lc[b] = merge(a, Lc[b]);
    upd(b);
    return b;
}

static int gc(void) {
    return getchar_unlocked();
}

static long long rd(void) {
    int c = gc();
    while (c != '-' && (c < '0' || c > '9')) c = gc();
    int neg = 0;
    if (c == '-') {
        neg = 1;
        c = gc();
    }
    long long x = 0;
    while (c >= '0' && c <= '9') {
        x = x * 10 + (c - '0');
        c = gc();
    }
    return neg ? -x : x;
}

int main(void) {
    int n = (int)rd(), q = (int)rd();
    int root = 0;
    for (int i = 1; i <= n; i++) {
        val[i] = rd();
        pr[i] = nxt();
        sz[i] = 1;
        sm[i] = val[i];
        root = merge(root, i);
    }
    while (q--) {
        int c = gc();
        while (c < 'A' || c > 'Z') c = gc();
        int a, b, d, e;
        if (c == 'R') {
            int l = (int)rd(), r = (int)rd();
            split(root, l - 1, &a, &b);
            split(b, r - l + 1, &b, &d);
            app(b);
            root = merge(merge(a, b), d);
        } else if (c == 'C') {
            int l = (int)rd(), r = (int)rd();
            long long k = rd();
            int len = r - l + 1;
            int kk = (int)(k % len);
            split(root, l - 1, &a, &b);
            split(b, len, &b, &d);
            if (kk) {
                split(b, len - kk, &b, &e);
                b = merge(e, b);
            }
            root = merge(merge(a, b), d);
        } else if (c == 'M') {
            int l = (int)rd(), r = (int)rd(), p = (int)rd();
            split(root, l - 1, &a, &b);
            split(b, r - l + 1, &b, &d);
            int rest = merge(a, d);
            split(rest, p - 1, &a, &e);
            root = merge(merge(a, b), e);
        } else if (c == 'S') {
            int l = (int)rd(), r = (int)rd();
            split(root, l - 1, &a, &b);
            split(b, r - l + 1, &b, &d);
            printf("%lld\n", sm[b]);
            root = merge(merge(a, b), d);
        } else {
            int i = (int)rd();
            split(root, i - 1, &a, &b);
            split(b, 1, &b, &d);
            printf("%lld\n", val[b]);
            root = merge(merge(a, b), d);
        }
    }
    return 0;
}
