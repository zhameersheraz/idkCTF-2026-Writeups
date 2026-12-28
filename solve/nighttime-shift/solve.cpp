#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXV 800
#define MAXE 260000
#define K 1024LL
#define INF 0x3f3f3f3f3f3f3f3fLL
int to[MAXE], nx[MAXE], cap[MAXE], hd[MAXV], ec = 0;
long long cost[MAXE];
static void add(int u, int v, int c, long long w) {
    to[ec] = v; cap[ec] = c; cost[ec] = w; nx[ec] = hd[u]; hd[u] = ec++;
    to[ec] = u; cap[ec] = 0; cost[ec] = -w; nx[ec] = hd[v]; hd[v] = ec++;
}
long long dist[MAXV], pot[MAXV];
int pe[MAXV], hp[MAXV * 4], hn = 0;
long long hk[MAXV * 4];
static void push(long long k, int v) {
    int i = ++hn;
    while (i > 1 && hk[i >> 1] > k) {
        hk[i] = hk[i >> 1]; hp[i] = hp[i >> 1]; i >>= 1;
    }
    hk[i] = k; hp[i] = v;
}
static void pop(long long *k, int *v) {
    int i = 1, c;
    long long lk;
    int lv;
    *k = hk[1]; *v = hp[1];
    lk = hk[hn]; lv = hp[hn]; hn--;
    while ((c = i * 2) <= hn) {
        if (c < hn && hk[c + 1] < hk[c]) c++;
        if (hk[c] >= lk) break;
        hk[i] = hk[c]; hp[i] = hp[c]; i = c;
    }
    hk[i] = lk; hp[i] = lv;
}
int main(void) {
    int n, T, i, t, V, S, SK, SNK;
    int capv[205];
    long long total = 0;
    if (scanf("%d %d", &n, &T) != 2) return 0;
    for (t = 1; t <= T; t++) scanf("%d", &capv[t]);
    S = 0; SK = n + T + 1; SNK = n + T + 2; V = n + T + 3;
    memset(hd, -1, sizeof(hd));
    for (i = 1; i <= n; i++) {
        long long r, d, p, mv, sk;
        scanf("%lld %lld %lld %lld %lld", &r, &d, &p, &mv, &sk);
        add(S, i, 1, 0);
        for (t = (int)r; t <= (int)d; t++) {
            long long df = t > p ? t - p : p - t;
            add(i, n + t, 1, df * mv * K);
        }
        add(i, SK, 1, sk * K + 1);
    }
    for (t = 1; t <= T; t++) if (capv[t] > 0) add(n + t, SNK, capv[t], 0);
    add(SK, SNK, n, 0);
    memset(pot, 0, sizeof(pot));
    for (;;) {
        int v;
        for (v = 0; v < V; v++) { dist[v] = INF; pe[v] = -1; }
        dist[S] = 0; hn = 0; push(0, S);
        while (hn) {
            long long d; int u, e;
            pop(&d, &u);
            if (d > dist[u]) continue;
            for (e = hd[u]; e != -1; e = nx[e]) {
                if (cap[e] > 0) {
                    long long nd = d + cost[e] + pot[u] - pot[to[e]];
                    if (nd < dist[to[e]]) {
                        dist[to[e]] = nd; pe[to[e]] = e; push(nd, to[e]);
                    }
                }
            }
        }
        if (dist[SNK] >= INF) break;
        for (v = 0; v < V; v++) if (dist[v] < INF) pot[v] += dist[v];
        {
            int f = 1 << 30, x = SNK;
            while (x != S) {
                int e = pe[x]; if (cap[e] < f) f = cap[e];
                x = to[e ^ 1];
            }
            x = SNK;
            while (x != S) {
                int e = pe[x]; cap[e] -= f; cap[e ^ 1] += f;
                x = to[e ^ 1];
            }
            total += (long long)f * (pot[SNK] - pot[S]);
        }
    }
    {
        long long skipped = total % K, pen = total / K;
        printf("%lld %lld\n", pen, (long long)n - skipped);
    }
    return 0;
}
