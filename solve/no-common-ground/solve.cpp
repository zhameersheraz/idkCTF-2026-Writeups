#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef long long ll;
typedef unsigned long long ull;

#if defined(__GNUC__)
#define PF(x) __builtin_prefetch(&nd[x])
#else
#define PF(x) ((void)0)
#endif
typedef struct { int l, r, c, pad; ll s; ull h; } Node;
typedef struct { ll v[16]; } Blk;
static Node *nd;
static Blk *bp;
static int ncnt = 1, ncap = 0, bcnt = 1, bcap = 0;
static ll *keys;
static int K, NB;

static void ensure(void) {
    if (ncnt >= ncap) {
        ncap = ncap ? ncap * 2 : (1 << 19);
        nd = (Node *)realloc(nd, (size_t)ncap * sizeof(Node));
    }
}
static int newblk(void) {
    if (bcnt >= bcap) {
        bcap = bcap ? bcap * 2 : (1 << 17);
        bp = (Blk *)realloc(bp, (size_t)bcap * sizeof(Blk));
    }
    return bcnt++;
}
static ull mix(ull x) {
    x += 0x9E3779B97F4A7C15ULL;
    x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL;
    x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL;
    return x ^ (x >> 31);
}
static ull leafh(int idx, ll val) {
    return mix(mix((ull)idx * 0x9E3779B97F4A7C15ULL + 1ULL) ^
               (ull)val) | 1ULL;
}
static ull nodeh(ull a, ull b) {
    return mix((a * 0x9E3779B97F4A7C15ULL) ^
               (b * 0xC2B2AE3D27D4EB4FULL + 0x165667B19E3779F9ULL)) | 1ULL;
}
static int newnode(int l, int r) {
    int id;
    ensure();
    id = ncnt++;
    nd[id].l = l; nd[id].r = r; nd[id].pad = 0;
    nd[id].c = nd[l].c + nd[r].c;
    nd[id].s = nd[l].s + nd[r].s;
    nd[id].h = nodeh(nd[l].h, nd[r].h);
    return id;
}
static int newleafnode(int blk, int mask, int c, ll s, ull h) {
    int id;
    ensure();
    id = ncnt++;
    nd[id].l = blk; nd[id].r = 0; nd[id].pad = mask;
    nd[id].c = c; nd[id].s = s; nd[id].h = h;
    return id;
}
static int popc(unsigned x) {
    int c = 0;
    while (x) { x &= x - 1; c++; }
    return c;
}
static int setk(int t, int lo, int hi, int idx, ll val) {
    int mid, a, b;
    if (lo == hi) {
        int slot = idx & 15, nb = newblk(), mask = 0, c = 0;
        ll s = 0;
        ull h = 0;
        if (t) {
            int k;
            mask = nd[t].pad; c = nd[t].c; s = nd[t].s; h = nd[t].h;
            for (k = 0; k < 16; k++) bp[nb].v[k] = bp[nd[t].l].v[k];
            if ((mask >> slot) & 1) {
                ll ov = bp[nb].v[slot];
                h -= leafh(idx, ov); s -= ov; c--;
            }
        }
        bp[nb].v[slot] = val;
        mask |= 1 << slot; c++; s += val; h += leafh(idx, val);
        return newleafnode(nb, mask, c, s, h);
    }
    mid = (lo + hi) >> 1;
    a = nd[t].l; b = nd[t].r;
    if ((idx >> 4) <= mid) a = setk(a, lo, mid, idx, val);
    else b = setk(b, mid + 1, hi, idx, val);
    return newnode(a, b);
}
static int delk(int t, int lo, int hi, int idx) {
    int mid, a, b;
    if (lo == hi) {
        int slot = idx & 15, mask = nd[t].pad & ~(1 << slot), nb, k;
        ll ov = bp[nd[t].l].v[slot], s = nd[t].s - ov;
        ull h = nd[t].h - leafh(idx, ov);
        int c = nd[t].c - 1;
        if (!mask) return 0;
        nb = newblk();
        for (k = 0; k < 16; k++) bp[nb].v[k] = bp[nd[t].l].v[k];
        return newleafnode(nb, mask, c, s, h);
    }
    mid = (lo + hi) >> 1;
    a = nd[t].l; b = nd[t].r;
    if ((idx >> 4) <= mid) a = delk(a, lo, mid, idx);
    else b = delk(b, mid + 1, hi, idx);
    if (nd[a].c + nd[b].c == 0) return 0;
    return newnode(a, b);
}
static int findleaf(int t, int lo, int hi, int idx) {
    int blk = idx >> 4;
    while (t && lo < hi) {
        int mid = (lo + hi) >> 1;
        if (blk <= mid) { t = nd[t].l; hi = mid; }
        else { t = nd[t].r; lo = mid + 1; }
    }
    if (t && ((nd[t].pad >> (idx & 15)) & 1)) return t;
    return 0;
}
static ll qsum(int t, int lo, int hi, int a, int b) {
    int mid;
    if (!t || a > hi * 16 + 15 || b < lo * 16) return 0;
    if (a <= lo * 16 && hi * 16 + 15 <= b) return nd[t].s;
    if (lo == hi) {
        ll r = 0; int k;
        int from = a > lo * 16 ? a : lo * 16;
        int to = b < lo * 16 + 15 ? b : lo * 16 + 15;
        for (k = from; k <= to; k++)
            if ((nd[t].pad >> (k & 15)) & 1) r += bp[nd[t].l].v[k & 15];
        return r;
    }
    mid = (lo + hi) >> 1;
    return qsum(nd[t].l, lo, mid, a, b) +
           qsum(nd[t].r, mid + 1, hi, a, b);
}
static int qcnt(int t, int lo, int hi, int a, int b) {
    int mid;
    if (!t || a > hi * 16 + 15 || b < lo * 16) return 0;
    if (a <= lo * 16 && hi * 16 + 15 <= b) return nd[t].c;
    if (lo == hi) {
        int r = 0, k;
        int from = a > lo * 16 ? a : lo * 16;
        int to = b < lo * 16 + 15 ? b : lo * 16 + 15;
        for (k = from; k <= to; k++)
            if ((nd[t].pad >> (k & 15)) & 1) r++;
        return r;
    }
    mid = (lo + hi) >> 1;
    return qcnt(nd[t].l, lo, mid, a, b) +
           qcnt(nd[t].r, mid + 1, hi, a, b);
}
static int diffc(int a, int b, int lo, int hi) {
    int mid;
    if (nd[a].h == nd[b].h) return 0;
    if (!a) return nd[b].c;
    if (!b) return nd[a].c;
    if (lo == hi) {
        int ma = nd[a].pad, mb = nd[b].pad, k;
        int cnt = popc((unsigned)(ma ^ mb)), com = ma & mb;
        const ll *va = bp[nd[a].l].v, *vb = bp[nd[b].l].v;
        for (k = 0; k < 16; k++)
            if (((com >> k) & 1) && va[k] != vb[k]) cnt++;
        return cnt;
    }
    mid = (lo + hi) >> 1;
    PF(nd[a].l); PF(nd[a].r); PF(nd[b].l); PF(nd[b].r);
    return diffc(nd[a].l, nd[b].l, lo, mid) +
           diffc(nd[a].r, nd[b].r, mid + 1, hi);
}
static int nconf;
static ll firstkey;
static int m3(int b, int o, int t, int lo, int hi) {
    ull hb = nd[b].h, ho = nd[o].h, ht = nd[t].h;
    int mid, L, R;
    if (ho == ht) return o;
    if (ho == hb) return t;
    if (ht == hb) return o;
    if (lo == hi) {
        int mb = nd[b].pad, mo = nd[o].pad, mt = nd[t].pad, k;
        int rm = 0, bconf = 0, same = 1;
        ll rv[16];
        const ll *vb = mb ? bp[nd[b].l].v : 0;
        const ll *vo = mo ? bp[nd[o].l].v : 0;
        const ll *vt = mt ? bp[nd[t].l].v : 0;
        for (k = 0; k < 16; k++) {
            int pb = (mb >> k) & 1, po = (mo >> k) & 1;
            int pt = (mt >> k) & 1;
            int eot = (po == pt) && (!po || vo[k] == vt[k]);
            int eob = (po == pb) && (!po || vo[k] == vb[k]);
            int etb = (pt == pb) && (!pt || vt[k] == vb[k]);
            int pr; ll val;
            if (eot) { pr = po; val = po ? vo[k] : 0; }
            else if (eob) { pr = pt; val = pt ? vt[k] : 0; }
            else if (etb) { pr = po; val = po ? vo[k] : 0; }
            else {
                if (!nconf) firstkey = keys[lo * 16 + k];
                nconf++; bconf = 1; pr = po; val = po ? vo[k] : 0;
            }
            rv[k] = val;
            if (pr) rm |= 1 << k;
            if (pr != po || (pr && val != vo[k])) same = 0;
        }
        if (bconf || same) return o;
        if (!rm) return 0;
        {
            int nb = newblk(), c = popc((unsigned)rm);
            ll s = 0;
            ull h = 0;
            for (k = 0; k < 16; k++) {
                bp[nb].v[k] = rv[k];
                if ((rm >> k) & 1) {
                    s += rv[k]; h += leafh(lo * 16 + k, rv[k]);
                }
            }
            return newleafnode(nb, rm, c, s, h);
        }
    }
    mid = (lo + hi) >> 1;
    PF(nd[b].l); PF(nd[b].r); PF(nd[o].l);
    PF(nd[o].r); PF(nd[t].l); PF(nd[t].r);
    L = m3(nd[b].l, nd[o].l, nd[t].l, lo, mid);
    R = m3(nd[b].r, nd[o].r, nd[t].r, mid + 1, hi);
    if (L == nd[o].l && R == nd[o].r) return o;
    if (nd[L].c + nd[R].c == 0) return 0;
    return newnode(L, R);
}
static int lower_b(ll key) {
    int lo = 0, hi = K;
    while (lo < hi) {
        int m = (lo + hi) >> 1;
        if (keys[m] < key) lo = m + 1; else hi = m;
    }
    return lo;
}
static int upper_b(ll key) {
    int lo = 0, hi = K;
    while (lo < hi) {
        int m = (lo + hi) >> 1;
        if (keys[m] <= key) lo = m + 1; else hi = m;
    }
    return lo;
}
static int cmpll(const void *a, const void *b) {
    ll x = *(const ll *)a, y = *(const ll *)b;
    return x < y ? -1 : (x > y);
}
enum { C_SET, C_DEL, C_FORK, C_SWITCH, C_HEAD, C_GET, C_SUM, C_KTH,
       C_RANK, C_HGET, C_HSUM, C_HKTH, C_HRANK, C_DIFF, C_MERGE, C_PICK };
typedef struct { int t; ll x, y, z; char name[24]; } Cmd;

#define BH 4096
int bslot[BH];
char bname[1100][24];
int bhead[1100], nb = 0;
static unsigned bhash(const char *s) {
    unsigned h = 2166136261u;
    while (*s) { h ^= (unsigned char)*s++; h *= 16777619u; }
    return h;
}
static int bfind(const char *s) {
    unsigned h = bhash(s) & (BH - 1);
    while (bslot[h]) {
        if (strcmp(bname[bslot[h] - 1], s) == 0) return bslot[h] - 1;
        h = (h + 1) & (BH - 1);
    }
    return -1;
}
static int badd(const char *s, int head) {
    unsigned h = bhash(s) & (BH - 1);
    while (bslot[h]) h = (h + 1) & (BH - 1);
    strcpy(bname[nb], s); bhead[nb] = head;
    bslot[h] = nb + 1;
    return nb++;
}
int main(void) {
    int q, i, nv, cur, N;
    Cmd *cmd;
    int *root, *p1, *p2;
    unsigned char *kind, *fl;
    int *tl;
    char w[64];
    ll *kb;
    int kn = 0;
    if (scanf("%d", &q) != 1) return 0;
    cmd = (Cmd *)calloc(q + 1, sizeof(Cmd));
    kb = (ll *)malloc((size_t)(q + 2) * sizeof(ll));
    for (i = 0; i < q; i++) {
        Cmd *c = &cmd[i];
        scanf("%63s", w);
        if (!strcmp(w, "SET")) { c->t = C_SET;
            scanf("%lld %lld", &c->x, &c->y); kb[kn++] = c->x; }
        else if (!strcmp(w, "DEL")) { c->t = C_DEL;
            scanf("%lld", &c->x); kb[kn++] = c->x; }
        else if (!strcmp(w, "FORK")) { c->t = C_FORK;
            scanf("%23s", c->name); }
        else if (!strcmp(w, "SWITCH")) { c->t = C_SWITCH;
            scanf("%23s", c->name); }
        else if (!strcmp(w, "HEAD")) c->t = C_HEAD;
        else if (!strcmp(w, "GET")) { c->t = C_GET;
            scanf("%lld", &c->x); }
        else if (!strcmp(w, "SUM")) { c->t = C_SUM;
            scanf("%lld %lld", &c->x, &c->y); }
        else if (!strcmp(w, "KTH")) { c->t = C_KTH;
            scanf("%lld", &c->x); }
        else if (!strcmp(w, "RANK")) { c->t = C_RANK;
            scanf("%lld", &c->x); }
        else if (!strcmp(w, "HGET")) { c->t = C_HGET;
            scanf("%lld %lld", &c->x, &c->y); }
        else if (!strcmp(w, "HSUM")) { c->t = C_HSUM;
            scanf("%lld %lld %lld", &c->x, &c->y, &c->z); }
        else if (!strcmp(w, "HKTH")) { c->t = C_HKTH;
            scanf("%lld %lld", &c->x, &c->y); }
        else if (!strcmp(w, "HRANK")) { c->t = C_HRANK;
            scanf("%lld %lld", &c->x, &c->y); }
        else if (!strcmp(w, "DIFF")) { c->t = C_DIFF;
            scanf("%23s", c->name); }
        else if (!strcmp(w, "MERGE")) { c->t = C_MERGE;
            scanf("%23s", c->name); }
        else { c->t = C_PICK; scanf("%lld", &c->x); }
    }
    kb[kn++] = 4000000000LL;
    qsort(kb, kn, sizeof(ll), cmpll);
    keys = kb; K = 0;
    for (i = 0; i < kn; i++)
        if (i == 0 || kb[i] != kb[i - 1]) keys[K++] = kb[i];
    N = (K + 15) >> 4;
    root = (int *)calloc(q + 2, sizeof(int));
    p1 = (int *)malloc((q + 2) * sizeof(int));
    p2 = (int *)malloc((q + 2) * sizeof(int));
    kind = (unsigned char *)calloc(q + 2, 1);
    fl = (unsigned char *)calloc(q + 2, 1);
    tl = (int *)malloc((q + 2) * sizeof(int));
    ensure();
    nd[0].l = nd[0].r = nd[0].c = 0; nd[0].s = 0; nd[0].h = 0;
    p1[0] = p2[0] = -1;
    nv = 1;
    cur = badd("main", 0);
    for (i = 0; i < q; i++) {
        Cmd *c = &cmd[i];
        int hv = bhead[cur];
        switch (c->t) {
        case C_SET: {
            int idx = lower_b(c->x);
            root[nv] = setk(root[hv], 0, N - 1, idx, c->y);
            p1[nv] = hv; p2[nv] = -1; kind[nv] = 1;
            bhead[cur] = nv;
            printf("%d\n", nv++);
            break;
        }
        case C_DEL: {
            int idx = lower_b(c->x);
            int lf = findleaf(root[hv], 0, N - 1, idx);
            root[nv] = lf ? delk(root[hv], 0, N - 1, idx) : root[hv];
            p1[nv] = hv; p2[nv] = -1; kind[nv] = 1;
            bhead[cur] = nv;
            printf("%d\n", nv++);
            break;
        }
        case C_FORK: badd(c->name, hv); puts("OK"); break;
        case C_SWITCH: cur = bfind(c->name); puts("OK"); break;
        case C_HEAD: printf("%d\n", hv); break;
        case C_GET: case C_HGET: {
            int rt = c->t == C_GET ? root[hv] : root[c->x];
            ll key = c->t == C_GET ? c->x : c->y;
            int idx = lower_b(key), lf = 0;
            if (idx < K && keys[idx] == key)
                lf = findleaf(rt, 0, N - 1, idx);
            if (lf) printf("%lld\n", bp[nd[lf].l].v[idx & 15]);
            else puts("NULL");
            break;
        }
        case C_SUM: case C_HSUM: {
            int rt; ll l, r; int a, b;
            if (c->t == C_SUM) { rt = root[hv]; l = c->x; r = c->y; }
            else { rt = root[c->x]; l = c->y; r = c->z; }
            a = lower_b(l); b = upper_b(r) - 1;
            printf("%lld\n", a > b ? 0LL : qsum(rt, 0, N - 1, a, b));
            break;
        }
        case C_KTH: case C_HKTH: {
            int rt = c->t == C_KTH ? root[hv] : root[c->x];
            ll k = c->t == C_KTH ? c->x : c->y;
            if (k > nd[rt].c) puts("NULL");
            else {
                int t = rt, lo = 0, hi = N - 1;
                while (lo < hi) {
                    int mid = (lo + hi) >> 1;
                    if ((ll)nd[nd[t].l].c >= k) {
                        t = nd[t].l; hi = mid;
                    } else {
                        k -= nd[nd[t].l].c; t = nd[t].r; lo = mid + 1;
                    }
                }
                {
                    int sl, seen = 0;
                    for (sl = 0; sl < 16; sl++) {
                        if ((nd[t].pad >> sl) & 1) {
                            seen++;
                            if (seen == (int)k) {
                                printf("%lld %lld\n", keys[lo * 16 + sl],
                                       bp[nd[t].l].v[sl]);
                                break;
                            }
                        }
                    }
                }
            }
            break;
        }
        case C_RANK: case C_HRANK: {
            int rt = c->t == C_RANK ? root[hv] : root[c->x];
            ll key = c->t == C_RANK ? c->x : c->y;
            int idx = lower_b(key);
            printf("%d\n", idx == 0 ? 0
                                     : qcnt(rt, 0, N - 1, 0, idx - 1));
            break;
        }
        case C_DIFF: {
            int b = bfind(c->name);
            printf("%d\n", diffc(root[hv], root[bhead[b]], 0, N - 1));
            break;
        }
        case C_MERGE: {
            int b = bfind(c->name), sv = bhead[b], base;
            int tc = 0, id, save, sb;
            if (sv == hv) base = hv;
            else {
                int hi = hv > sv ? hv : sv;
                base = 0;
                fl[hv] = 1; tl[tc++] = hv;
                fl[sv] |= 2; tl[tc++] = sv;
                for (id = hi; id >= 0; id--) {
                    int f = fl[id], p;
                    if (!f) continue;
                    if (f == 3) { base = id; break; }
                    p = p1[id];
                    if (p >= 0) {
                        if (!fl[p]) tl[tc++] = p;
                        fl[p] |= f;
                    }
                    p = p2[id];
                    if (p >= 0) {
                        if (!fl[p]) tl[tc++] = p;
                        fl[p] |= f;
                    }
                }
                for (id = 0; id < tc; id++) fl[tl[id]] = 0;
            }
            save = ncnt; sb = bcnt; nconf = 0;
            {
                int res = m3(root[base], root[hv], root[sv], 0, N - 1);
                if (nconf) {
                    ncnt = save; bcnt = sb;
                    printf("CONFLICT %d %lld\n", nconf, firstkey);
                } else {
                    root[nv] = res; p1[nv] = hv; p2[nv] = sv;
                    kind[nv] = 0;
                    bhead[cur] = nv;
                    printf("MERGED %d\n", nv++);
                }
            }
            break;
        }
        default: {
            int v = (int)c->x, save = ncnt, sb = bcnt, res;
            nconf = 0;
            res = m3(root[p1[v]], root[hv], root[v], 0, N - 1);
            if (nconf) {
                ncnt = save; bcnt = sb;
                printf("CONFLICT %d %lld\n", nconf, firstkey);
            } else {
                root[nv] = res; p1[nv] = hv; p2[nv] = -1; kind[nv] = 0;
                bhead[cur] = nv;
                printf("PICKED %d\n", nv++);
            }
            break;
        }
        }
    }
    return 0;
}
