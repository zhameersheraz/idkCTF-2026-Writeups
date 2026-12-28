#include <stdio.h>
#include <string.h>

#define M 10005

long long fs[M * 2], fe[M * 2];
int fn = 0;
char ids[M][32];
long long as_[M], asz[M];
int act[M], an = 0;

static int find(const char *id) {
    for (int i = 0; i < an; i++)
        if (act[i] && strcmp(ids[i], id) == 0) return i;
    return -1;
}

int main(void) {
    long long cap;
    int q;
    if (scanf("%lld %d", &cap, &q) != 2) return 0;
    fs[0] = 0;
    fe[0] = cap;
    fn = 1;
    while (q--) {
        char op[4], id[64];
        scanf("%s", op);
        if (op[0] == 'A') {
            long long size, al;
            scanf("%s %lld %lld", id, &size, &al);
            if (find(id) >= 0) { printf("-1\n"); continue; }
            int done = 0;
            for (int i = 0; i < fn; i++) {
                long long x = (fs[i] + al - 1) / al * al;
                if (x + size <= fe[i]) {
                    long long s = fs[i], e = fe[i];
                    int cnt = 0;
                    long long ns[2], ne[2];
                    if (x > s) { ns[cnt] = s; ne[cnt] = x; cnt++; }
                    if (x + size < e) { ns[cnt] = x + size; ne[cnt] = e; cnt++; }
                    int delta = cnt - 1;
                    if (delta > 0) {
                        for (int j = fn - 1; j > i; j--) {
                            fs[j + 1] = fs[j];
                            fe[j + 1] = fe[j];
                        }
                    } else if (delta < 0) {
                        for (int j = i + 1; j < fn; j++) {
                            fs[j - 1] = fs[j];
                            fe[j - 1] = fe[j];
                        }
                    }
                    fn += delta;
                    for (int j = 0; j < cnt; j++) {
                        fs[i + j] = ns[j];
                        fe[i + j] = ne[j];
                    }
                    strcpy(ids[an], id);
                    as_[an] = x;
                    asz[an] = size;
                    act[an] = 1;
                    an++;
                    printf("%lld\n", x);
                    done = 1;
                    break;
                }
            }
            if (!done) printf("-1\n");
        } else if (op[0] == 'F') {
            scanf("%s", id);
            int k = find(id);
            if (k < 0) { printf("-1\n"); continue; }
            act[k] = 0;
            long long s = as_[k], e = as_[k] + asz[k];
            int pos = 0;
            while (pos < fn && fs[pos] < s) pos++;
            for (int j = fn; j > pos; j--) {
                fs[j] = fs[j - 1];
                fe[j] = fe[j - 1];
            }
            fs[pos] = s;
            fe[pos] = e;
            fn++;
            if (pos + 1 < fn && fe[pos] == fs[pos + 1]) {
                fe[pos] = fe[pos + 1];
                for (int j = pos + 1; j + 1 < fn; j++) {
                    fs[j] = fs[j + 1];
                    fe[j] = fe[j + 1];
                }
                fn--;
            }
            if (pos > 0 && fe[pos - 1] == fs[pos]) {
                fe[pos - 1] = fe[pos];
                for (int j = pos; j + 1 < fn; j++) {
                    fs[j] = fs[j + 1];
                    fe[j] = fe[j + 1];
                }
                fn--;
            }
            printf("OK\n");
        } else {
            long long fb = 0, lg = 0;
            int ac = 0;
            for (int i = 0; i < fn; i++) {
                long long l = fe[i] - fs[i];
                fb += l;
                if (l > lg) lg = l;
            }
            for (int i = 0; i < an; i++) if (act[i]) ac++;
            printf("%lld %lld %d %d\n", fb, lg, fn, ac);
        }
    }
    return 0;
}
