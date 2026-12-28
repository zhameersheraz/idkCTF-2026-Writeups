#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define HS (1 << 19)

int n, q;
char *op;
int *qa, *qb, *eu, *ev, *est, *eend, ne = 0;
char *keys[HS];
int vals[HS];

static unsigned hsh(const char *s) {
    unsigned h = 2166136261u;
    while (*s) { h ^= (unsigned char)*s++; h *= 16777619u; }
    return h;
}

static void put(const char *s, int v) {
    unsigned h = hsh(s) & (HS - 1);
    size_t len = strlen(s) + 1;
    char *c;
    while (keys[h]) h = (h + 1) & (HS - 1);
    c = (char *)malloc(len);
    memcpy(c, s, len);
    keys[h] = c;
    vals[h] = v;
}

static int get(const char *s) {
    unsigned h = hsh(s) & (HS - 1);
    while (keys[h]) {
        if (strcmp(keys[h], s) == 0) return vals[h];
        h = (h + 1) & (HS - 1);
    }
    return -1;
}

int *start, *fillp, *ent;
int mode = 0;

static void ins(int node, int l, int r, int a, int b, int e) {
    int m;
    if (a > r || b < l) return;
    if (a <= l && r <= b) {
        if (mode == 0) start[node + 1]++;
        else ent[fillp[node]++] = e;
        return;
    }
    m = (l + r) >> 1;
    ins(node * 2, l, m, a, b, e);
    ins(node * 2 + 1, m + 1, r, a, b, e);
}

int *par, *sz, *stk, sp = 0, comps;

static int find(int x) {
    while (par[x] != x) x = par[x];
    return x;
}

static void dfs(int node, int l, int r) {
    int save = sp, k;
    for (k = start[node]; k < start[node + 1]; k++) {
        int e = ent[k];
        int a = find(eu[e]), b = find(ev[e]);
        if (a != b) {
            if (sz[a] < sz[b]) { int t = a; a = b; b = t; }
            par[b] = a;
            sz[a] += sz[b];
            comps--;
            stk[sp++] = b;
        }
    }
    if (l == r) {
        if (op[l] == '?') puts(find(qa[l]) == find(qb[l]) ? "YES" : "NO");
        else if (op[l] == 'S') printf("%d\n", sz[find(qa[l])]);
        else if (op[l] == 'C') printf("%d\n", comps);
    } else {
        int m = (l + r) >> 1;
        dfs(node * 2, l, m);
        dfs(node * 2 + 1, m + 1, r);
    }
    while (sp > save) {
        int b = stk[--sp];
        int a = par[b];
        sz[a] -= sz[b];
        par[b] = b;
        comps++;
    }
}

int main(void) {
    char tok[1024], c[16];
    int i, e, nodes;
    if (scanf("%d %d", &n, &q) != 2) return 0;
    op = (char *)calloc(q + 1, 1);
    qa = (int *)calloc(q + 1, sizeof(int));
    qb = (int *)calloc(q + 1, sizeof(int));
    eu = (int *)calloc(q + 1, sizeof(int));
    ev = (int *)calloc(q + 1, sizeof(int));
    est = (int *)calloc(q + 1, sizeof(int));
    eend = (int *)calloc(q + 1, sizeof(int));
    for (i = 0; i < q; i++) {
        if (scanf("%15s", c) != 1) break;
        op[i] = c[0];
        if (c[0] == '+') {
            int u, v;
            if (scanf("%1023s %d %d", tok, &u, &v) != 3) break;
            eu[ne] = u; ev[ne] = v; est[ne] = i; eend[ne] = -1;
            put(tok, ne); ne++;
        } else if (c[0] == '-') {
            if (scanf("%1023s", tok) != 1) break;
            e = get(tok);
            if (e >= 0) eend[e] = i - 1;
        } else if (c[0] == '?') {
            if (scanf("%d %d", &qa[i], &qb[i]) != 2) break;
        } else if (c[0] == 'S') {
            if (scanf("%d", &qa[i]) != 1) break;
        }
    }
    nodes = 4 * q + 4;
    start = (int *)calloc(nodes + 2, sizeof(int));
    fillp = (int *)calloc(nodes + 2, sizeof(int));
    mode = 0;
    for (e = 0; e < ne; e++) {
        int b = eend[e] < 0 ? q - 1 : eend[e];
        if (est[e] <= b) ins(1, 0, q - 1, est[e], b, e);
    }
    for (i = 1; i <= nodes + 1; i++) start[i] += start[i - 1];
    ent = (int *)malloc((size_t)(start[nodes + 1] + 1) * sizeof(int));
    for (i = 0; i <= nodes; i++) fillp[i] = start[i];
    mode = 1;
    for (e = 0; e < ne; e++) {
        int b = eend[e] < 0 ? q - 1 : eend[e];
        if (est[e] <= b) ins(1, 0, q - 1, est[e], b, e);
    }
    par = (int *)malloc((n + 1) * sizeof(int));
    sz = (int *)malloc((n + 1) * sizeof(int));
    stk = (int *)malloc((n + 1) * sizeof(int));
    for (i = 1; i <= n; i++) { par[i] = i; sz[i] = 1; }
    comps = n;
    dfs(1, 0, q - 1);
    return 0;
}
