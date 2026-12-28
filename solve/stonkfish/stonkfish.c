#include <ctype.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define SEARCH_DEPTH 6
#define QSEARCH_MAX_PLY 8
#define INF_SCORE 1000000
#define MATE_SCORE 100000
#define MAX_MOVES 256
#define MAX_HIST 4096

typedef struct {
    uint64_t hi;
    uint64_t lo;
} u128_t;

static inline uint32_t rotr32(uint32_t x, int n) {
    return (x >> n) | (x << (32 - n));
}

static void sha256(const uint8_t *data, size_t len, uint8_t out[32]) {
    static const uint32_t K[64] = {
        0x428a2f98U, 0x71374491U, 0xb5c0fbcfU, 0xe9b5dba5U,
        0x3956c25bU, 0x59f111f1U, 0x923f82a4U, 0xab1c5ed5U,
        0xd807aa98U, 0x12835b01U, 0x243185beU, 0x550c7dc3U,
        0x72be5d74U, 0x80deb1feU, 0x9bdc06a7U, 0xc19bf174U,
        0xe49b69c1U, 0xefbe4786U, 0x0fc19dc6U, 0x240ca1ccU,
        0x2de92c6fU, 0x4a7484aaU, 0x5cb0a9dcU, 0x76f988daU,
        0x983e5152U, 0xa831c66dU, 0xb00327c8U, 0xbf597fc7U,
        0xc6e00bf3U, 0xd5a79147U, 0x06ca6351U, 0x14292967U,
        0x27b70a85U, 0x2e1b2138U, 0x4d2c6dfcU, 0x53380d13U,
        0x650a7354U, 0x766a0abbU, 0x81c2c92eU, 0x92722c85U,
        0xa2bfe8a1U, 0xa81a664bU, 0xc24b8b70U, 0xc76c51a3U,
        0xd192e819U, 0xd6990624U, 0xf40e3585U, 0x106aa070U,
        0x19a4c116U, 0x1e376c08U, 0x2748774cU, 0x34b0bcb5U,
        0x391c0cb3U, 0x4ed8aa4aU, 0x5b9cca4fU, 0x682e6ff3U,
        0x748f82eeU, 0x78a5636fU, 0x84c87814U, 0x8cc70208U,
        0x90befffaU, 0xa4506cebU, 0xbef9a3f7U, 0xc67178f2U
    };
    uint32_t H[8] = {
        0x6a09e667U, 0xbb67ae85U, 0x3c6ef372U, 0xa54ff53aU,
        0x510e527fU, 0x9b05688cU, 0x1f83d9abU, 0x5be0cd19U
    };

    size_t padded_len = ((len + 9 + 63) / 64) * 64;
    uint8_t *buf = (uint8_t *)calloc(1, padded_len);
    if (!buf) abort();
    if (len > 0) memcpy(buf, data, len);
    buf[len] = 0x80;
    uint64_t bit_len = (uint64_t)len * 8ULL;
    for (int i = 0; i < 8; i++) {
        buf[padded_len - 1 - i] = (uint8_t)((bit_len >> (i * 8)) & 0xFFU);
    }

    for (size_t off = 0; off < padded_len; off += 64) {
        uint32_t w[64];
        for (int i = 0; i < 16; i++) {
            w[i] = ((uint32_t)buf[off + 4 * i] << 24) |
                   ((uint32_t)buf[off + 4 * i + 1] << 16) |
                   ((uint32_t)buf[off + 4 * i + 2] << 8) |
                   ((uint32_t)buf[off + 4 * i + 3]);
        }
        for (int i = 16; i < 64; i++) {
            uint32_t s0 = rotr32(w[i - 15], 7) ^ rotr32(w[i - 15], 18) ^ (w[i - 15] >> 3);
            uint32_t s1 = rotr32(w[i - 2], 17) ^ rotr32(w[i - 2], 19) ^ (w[i - 2] >> 10);
            w[i] = w[i - 16] + s0 + w[i - 7] + s1;
        }
        uint32_t a = H[0], b = H[1], c = H[2], d = H[3];
        uint32_t e = H[4], f = H[5], g = H[6], h = H[7];
        for (int i = 0; i < 64; i++) {
            uint32_t S1 = rotr32(e, 6) ^ rotr32(e, 11) ^ rotr32(e, 25);
            uint32_t ch = (e & f) ^ ((~e) & g);
            uint32_t temp1 = h + S1 + ch + K[i] + w[i];
            uint32_t S0 = rotr32(a, 2) ^ rotr32(a, 13) ^ rotr32(a, 22);
            uint32_t maj = (a & b) ^ (a & c) ^ (b & c);
            uint32_t temp2 = S0 + maj;
            h = g; g = f; f = e; e = d + temp1;
            d = c; c = b; b = a; a = temp1 + temp2;
        }
        H[0] += a; H[1] += b; H[2] += c; H[3] += d;
        H[4] += e; H[5] += f; H[6] += g; H[7] += h;
    }
    free(buf);

    for (int i = 0; i < 8; i++) {
        out[4 * i]     = (uint8_t)(H[i] >> 24);
        out[4 * i + 1] = (uint8_t)(H[i] >> 16);
        out[4 * i + 2] = (uint8_t)(H[i] >> 8);
        out[4 * i + 3] = (uint8_t)(H[i]);
    }
}

static u128_t parse_hex_u128(const char *hex) {
    u128_t res = {0, 0};
    if (!hex) return res;
    if (hex[0] == '0' && (hex[1] == 'x' || hex[1] == 'X')) hex += 2;
    for (; *hex; hex++) {
        char c = *hex;
        uint64_t val = 0;
        if (c >= '0' && c <= '9') val = (uint64_t)(c - '0');
        else if (c >= 'a' && c <= 'f') val = (uint64_t)(c - 'a' + 10);
        else if (c >= 'A' && c <= 'F') val = (uint64_t)(c - 'A' + 10);
        else continue;
        res.hi = (res.hi << 4) | (res.lo >> 60);
        res.lo = (res.lo << 4) | val;
    }
    return res;
}

static u128_t hash_opponent(const char *opponent) {
    uint8_t digest[32];
    sha256((const uint8_t *)opponent, strlen(opponent), digest);
    u128_t h = {0, 0};
    for (int i = 0; i < 8; i++) {
        h.hi = (h.hi << 8) | digest[i];
        h.lo = (h.lo << 8) | digest[8 + i];
    }
    if (h.hi == 0 && h.lo == 0) h.lo = 1;
    return h;
}


static u128_t gf2_mul(u128_t a, u128_t b) {
    u128_t res = {0, 0};
    for (int i = 0; i < 128; i++) {
        if (b.lo & 1ULL) {
            res.hi ^= a.hi;
            res.lo ^= a.lo;
        }
        b.lo = (b.lo >> 1) | (b.hi << 63);
        b.hi >>= 1;
        uint64_t msb = a.hi >> 63;
        a.hi = (a.hi << 1) | (a.lo >> 63);
        a.lo <<= 1;
        if (msb) a.lo ^= 0x87ULL;
    }
    return res;
}


static int lfsr_step(u128_t *st) {
    int out = (int)(st->hi >> 63);
    st->hi = (st->hi << 1) | (st->lo >> 63);
    st->lo <<= 1;
    if (out) st->lo ^= 0x87ULL;
    return out;
}


static int prng_next_bit(u128_t *st) {
    int b1 = lfsr_step(st);
    int b2 = lfsr_step(st);
    return b1 & b2;
}


enum {
    EMPTY = 0,
    WP = 1, WN = 2, WB = 3, WR = 4, WQ = 5, WK = 6,
    BP = 7, BN = 8, BB = 9, BR = 10, BQ = 11, BK = 12
};

enum { WHITE = 0, BLACK = 1 };

enum {
    FLAG_CAPTURE = 1,
    FLAG_EP      = 2,
    FLAG_CASTLE  = 4,
    FLAG_PROMO   = 8
};

typedef struct {
    uint8_t from;
    uint8_t to;
    uint8_t promo;
    uint8_t flags;
    int score;
    char uci[6];
} Move;

typedef struct {
    int captured;
    int castle;
    int ep;
    int halfmove;
    uint64_t hash;
} Undo;

typedef struct {
    int board[64];
    int side;
    int castle;
    int ep;
    int halfmove;
    int fullmove;
    int king_sq[2];
    uint64_t hash;
    uint64_t hash_hist[MAX_HIST];
    int hist_len;
} Position;

static uint64_t zob_piece[13][64];
static uint64_t zob_castle[16];
static uint64_t zob_ep[64];
static uint64_t zob_side;

static uint64_t splitmix64(uint64_t *x) {
    uint64_t z = (*x += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

static void init_zobrist(void) {
    uint64_t s = 0x123456789abcdef0ULL;
    for (int p = 0; p < 13; p++) {
        for (int sq = 0; sq < 64; sq++) {
            zob_piece[p][sq] = splitmix64(&s);
        }
    }
    for (int c = 0; c < 16; c++) zob_castle[c] = splitmix64(&s);
    for (int sq = 0; sq < 64; sq++) zob_ep[sq] = splitmix64(&s);
    zob_side = splitmix64(&s);
}

static inline int piece_color(int p) {
    if (p == EMPTY) return -1;
    return (p <= WK) ? WHITE : BLACK;
}

static inline int piece_type(int p) {
    if (p == EMPTY) return 0;
    return (p <= WK) ? p : (p - 6);
}

static inline int make_piece(int color, int type) {
    return (color == WHITE) ? type : (type + 6);
}

static uint64_t compute_hash(const Position *pos) {
    uint64_t h = 0;
    for (int sq = 0; sq < 64; sq++) {
        if (pos->board[sq] != EMPTY) {
            h ^= zob_piece[pos->board[sq]][sq];
        }
    }
    h ^= zob_castle[pos->castle & 15];
    if (pos->ep >= 0) h ^= zob_ep[pos->ep];
    if (pos->side == BLACK) h ^= zob_side;
    return h;
}

static void format_uci(Move *m) {
    m->uci[0] = (char)('a' + (m->from & 7));
    m->uci[1] = (char)('1' + (m->from >> 3));
    m->uci[2] = (char)('a' + (m->to & 7));
    m->uci[3] = (char)('1' + (m->to >> 3));
    if (m->promo) {
        const char pchars[] = "  nbrq";
        m->uci[4] = pchars[piece_type(m->promo)];
        m->uci[5] = '\0';
    } else {
        m->uci[4] = '\0';
    }
}

static void set_fen(Position *pos, const char *fen) {
    memset(pos, 0, sizeof(*pos));
    pos->ep = -1;
    pos->fullmove = 1;

    const char *p = fen;
    int rank = 7, file = 0;
    while (*p && *p != ' ') {
        char c = *p++;
        if (c == '/') {
            rank--;
            file = 0;
        } else if (c >= '1' && c <= '8') {
            file += (c - '0');
        } else {
            int pc = EMPTY;
            switch (c) {
                case 'P': pc = WP; break; case 'N': pc = WN; break;
                case 'B': pc = WB; break; case 'R': pc = WR; break;
                case 'Q': pc = WQ; break; case 'K': pc = WK; break;
                case 'p': pc = BP; break; case 'n': pc = BN; break;
                case 'b': pc = BB; break; case 'r': pc = BR; break;
                case 'q': pc = BQ; break; case 'k': pc = BK; break;
                default: break;
            }
            if (pc != EMPTY && rank >= 0 && rank < 8 && file >= 0 && file < 8) {
                int sq = (rank << 3) | file;
                pos->board[sq] = pc;
                if (pc == WK) pos->king_sq[WHITE] = sq;
                if (pc == BK) pos->king_sq[BLACK] = sq;
            }
            file++;
        }
    }
    while (*p == ' ') p++;
    pos->side = (*p == 'b') ? BLACK : WHITE;
    while (*p && *p != ' ') p++;
    while (*p == ' ') p++;
    while (*p && *p != ' ') {
        char c = *p++;
        if (c == 'K') pos->castle |= 1;
        else if (c == 'Q') pos->castle |= 2;
        else if (c == 'k') pos->castle |= 4;
        else if (c == 'q') pos->castle |= 8;
    }
    while (*p == ' ') p++;
    if (*p && *p != '-') {
        int f = p[0] - 'a';
        int r = p[1] - '1';
        if (f >= 0 && f < 8 && r >= 0 && r < 8) pos->ep = (r << 3) | f;
    }
    while (*p && *p != ' ') p++;
    while (*p == ' ') p++;
    if (isdigit((unsigned char)*p)) {
        pos->halfmove = atoi(p);
        while (*p && *p != ' ') p++;
        while (*p == ' ') p++;
        if (isdigit((unsigned char)*p)) pos->fullmove = atoi(p);
    }

    pos->hash = compute_hash(pos);
    pos->hist_len = 1;
    pos->hash_hist[0] = pos->hash;
}


static int is_square_attacked(const Position *pos, int sq, int by_side) {
    int f = sq & 7;
    int r = sq >> 3;


    int pawn = make_piece(by_side, WP);
    if (by_side == WHITE) {
        if (r > 0) {
            if (f > 0 && pos->board[sq - 9] == pawn) return 1;
            if (f < 7 && pos->board[sq - 7] == pawn) return 1;
        }
    } else {
        if (r < 7) {
            if (f > 0 && pos->board[sq + 7] == pawn) return 1;
            if (f < 7 && pos->board[sq + 9] == pawn) return 1;
        }
    }


    static const int k_df[8] = {-2, -2, -1, -1, 1, 1, 2, 2};
    static const int k_dr[8] = {-1, 1, -2, 2, -2, 2, -1, 1};
    int knight = make_piece(by_side, WN);
    for (int i = 0; i < 8; i++) {
        int nf = f + k_df[i], nr = r + k_dr[i];
        if (nf >= 0 && nf < 8 && nr >= 0 && nr < 8) {
            if (pos->board[(nr << 3) | nf] == knight) return 1;
        }
    }


    static const int d8_f[8] = {-1, 0, 1, -1, 1, -1, 0, 1};
    static const int d8_r[8] = {-1, -1, -1, 0, 0, 1, 1, 1};
    int king = make_piece(by_side, WK);
    for (int i = 0; i < 8; i++) {
        int nf = f + d8_f[i], nr = r + d8_r[i];
        if (nf >= 0 && nf < 8 && nr >= 0 && nr < 8) {
            if (pos->board[(nr << 3) | nf] == king) return 1;
        }
    }


    static const int ort_f[4] = {-1, 1, 0, 0};
    static const int ort_r[4] = {0, 0, -1, 1};
    int rook = make_piece(by_side, WR);
    int queen = make_piece(by_side, WQ);
    for (int d = 0; d < 4; d++) {
        int nf = f + ort_f[d], nr = r + ort_r[d];
        while (nf >= 0 && nf < 8 && nr >= 0 && nr < 8) {
            int pc = pos->board[(nr << 3) | nf];
            if (pc != EMPTY) {
                if (pc == rook || pc == queen) return 1;
                break;
            }
            nf += ort_f[d];
            nr += ort_r[d];
        }
    }


    static const int dia_f[4] = {-1, 1, -1, 1};
    static const int dia_r[4] = {-1, -1, 1, 1};
    int bishop = make_piece(by_side, WB);
    for (int d = 0; d < 4; d++) {
        int nf = f + dia_f[d], nr = r + dia_r[d];
        while (nf >= 0 && nf < 8 && nr >= 0 && nr < 8) {
            int pc = pos->board[(nr << 3) | nf];
            if (pc != EMPTY) {
                if (pc == bishop || pc == queen) return 1;
                break;
            }
            nf += dia_f[d];
            nr += dia_r[d];
        }
    }

    return 0;
}

static inline int in_check(const Position *pos, int side) {
    return is_square_attacked(pos, pos->king_sq[side], side ^ 1);
}

static void make_move(Position *pos, const Move *m, Undo *u) {
    u->captured = pos->board[m->to];
    u->castle = pos->castle;
    u->ep = pos->ep;
    u->halfmove = pos->halfmove;
    u->hash = pos->hash;

    int us = pos->side;
    int them = us ^ 1;
    int pc = pos->board[m->from];
    int pt = piece_type(pc);

    uint64_t h = pos->hash;
    h ^= zob_castle[pos->castle & 15];
    if (pos->ep >= 0) h ^= zob_ep[pos->ep];


    h ^= zob_piece[pc][m->from];
    pos->board[m->from] = EMPTY;


    if (m->flags & FLAG_EP) {
        int cap_sq = (us == WHITE) ? (m->to - 8) : (m->to + 8);
        u->captured = pos->board[cap_sq];
        h ^= zob_piece[u->captured][cap_sq];
        pos->board[cap_sq] = EMPTY;
    } else if (u->captured != EMPTY) {
        h ^= zob_piece[u->captured][m->to];
    }


    int placed = m->promo ? make_piece(us, piece_type(m->promo)) : pc;
    pos->board[m->to] = placed;
    h ^= zob_piece[placed][m->to];

    if (pt == WK) {
        pos->king_sq[us] = m->to;
    }


    if (m->flags & FLAG_CASTLE) {
        int r_from, r_to;
        if (m->to == 6)      { r_from = 7;  r_to = 5;  }
        else if (m->to == 2) { r_from = 0;  r_to = 3;  }
        else if (m->to == 62){ r_from = 63; r_to = 61; }
        else                 { r_from = 56; r_to = 59; }
        int rook = pos->board[r_from];
        h ^= zob_piece[rook][r_from];
        h ^= zob_piece[rook][r_to];
        pos->board[r_from] = EMPTY;
        pos->board[r_to] = rook;
    }


    static const int castle_mask[64] = {
        13, 15, 15, 15, 12, 15, 15, 14,
        15, 15, 15, 15, 15, 15, 15, 15,
        15, 15, 15, 15, 15, 15, 15, 15,
        15, 15, 15, 15, 15, 15, 15, 15,
        15, 15, 15, 15, 15, 15, 15, 15,
        15, 15, 15, 15, 15, 15, 15, 15,
        15, 15, 15, 15, 15, 15, 15, 15,
         7, 15, 15, 15,  3, 15, 15, 11
    };
    pos->castle &= castle_mask[m->from] & castle_mask[m->to];
    h ^= zob_castle[pos->castle & 15];


    pos->ep = -1;
    if (pt == WP && abs((int)m->to - (int)m->from) == 16) {
        pos->ep = (m->from + m->to) >> 1;
        h ^= zob_ep[pos->ep];
    }


    if (pt == WP || (m->flags & (FLAG_CAPTURE | FLAG_EP))) {
        pos->halfmove = 0;
    } else {
        pos->halfmove++;
    }
    if (us == BLACK) pos->fullmove++;

    pos->side = them;
    h ^= zob_side;
    pos->hash = h;

    if (pos->hist_len < MAX_HIST) {
        pos->hash_hist[pos->hist_len++] = h;
    }
}

static void unmake_move(Position *pos, const Move *m, const Undo *u) {
    if (pos->hist_len > 0) pos->hist_len--;

    pos->side ^= 1;
    int us = pos->side;
    if (us == BLACK) pos->fullmove--;

    pos->castle = u->castle;
    pos->ep = u->ep;
    pos->halfmove = u->halfmove;
    pos->hash = u->hash;

    int moved = pos->board[m->to];
    if (m->promo) {
        moved = make_piece(us, WP);
    }
    pos->board[m->from] = moved;
    if (piece_type(moved) == WK) {
        pos->king_sq[us] = m->from;
    }

    if (m->flags & FLAG_EP) {
        pos->board[m->to] = EMPTY;
        int cap_sq = (us == WHITE) ? (m->to - 8) : (m->to + 8);
        pos->board[cap_sq] = u->captured;
    } else {
        pos->board[m->to] = u->captured;
    }

    if (m->flags & FLAG_CASTLE) {
        int r_from, r_to;
        if (m->to == 6)      { r_from = 7;  r_to = 5;  }
        else if (m->to == 2) { r_from = 0;  r_to = 3;  }
        else if (m->to == 62){ r_from = 63; r_to = 61; }
        else                 { r_from = 56; r_to = 59; }
        pos->board[r_from] = pos->board[r_to];
        pos->board[r_to] = EMPTY;
    }
}


static void add_move(Position *pos, Move *list, int *cnt, int from, int to, int promo, int flags) {
    Move m;
    m.from = (uint8_t)from;
    m.to = (uint8_t)to;
    m.promo = (uint8_t)promo;
    m.flags = (uint8_t)flags;
    m.score = 0;
    Undo u;
    int us = pos->side;
    make_move(pos, &m, &u);
    int illegal = in_check(pos, us);
    unmake_move(pos, &m, &u);
    if (!illegal) {
        list[(*cnt)++] = m;
    }
}

static int generate_legal_moves(Position *pos, Move *list, int captures_only) {
    int cnt = 0;
    int us = pos->side;
    int them = us ^ 1;

    static const int k_df[8] = {-2, -2, -1, -1, 1, 1, 2, 2};
    static const int k_dr[8] = {-1, 1, -2, 2, -2, 2, -1, 1};
    static const int d8_f[8] = {-1, 0, 1, -1, 1, -1, 0, 1};
    static const int d8_r[8] = {-1, -1, -1, 0, 0, 1, 1, 1};
    static const int ort_f[4] = {-1, 1, 0, 0};
    static const int ort_r[4] = {0, 0, -1, 1};
    static const int dia_f[4] = {-1, 1, -1, 1};
    static const int dia_r[4] = {-1, -1, 1, 1};

    for (int sq = 0; sq < 64; sq++) {
        int pc = pos->board[sq];
        if (pc == EMPTY || piece_color(pc) != us) continue;
        int pt = piece_type(pc);
        int f = sq & 7;
        int r = sq >> 3;

        if (pt == WP) {
            int dir = (us == WHITE) ? 1 : -1;
            int start_rank = (us == WHITE) ? 1 : 6;
            int promo_rank = (us == WHITE) ? 6 : 1;


            int nr = r + dir;
            if (nr >= 0 && nr < 8) {
                int to = (nr << 3) | f;
                if (pos->board[to] == EMPTY) {
                    if (r == promo_rank) {
                        add_move(pos, list, &cnt, sq, to, WQ, FLAG_PROMO);
                        if (!captures_only) {
                            add_move(pos, list, &cnt, sq, to, WR, FLAG_PROMO);
                            add_move(pos, list, &cnt, sq, to, WB, FLAG_PROMO);
                            add_move(pos, list, &cnt, sq, to, WN, FLAG_PROMO);
                        }
                    } else if (!captures_only) {
                        add_move(pos, list, &cnt, sq, to, 0, 0);
                        if (r == start_rank) {
                            int to2 = ((r + 2 * dir) << 3) | f;
                            if (pos->board[to2] == EMPTY) {
                                add_move(pos, list, &cnt, sq, to2, 0, 0);
                            }
                        }
                    }
                }
            }


            for (int df = -1; df <= 1; df += 2) {
                int nf = f + df;
                if (nf < 0 || nf >= 8 || nr < 0 || nr >= 8) continue;
                int to = (nr << 3) | nf;
                int target = pos->board[to];
                if (target != EMPTY && piece_color(target) == them) {
                    if (r == promo_rank) {
                        add_move(pos, list, &cnt, sq, to, WQ, FLAG_CAPTURE | FLAG_PROMO);
                        if (!captures_only) {
                            add_move(pos, list, &cnt, sq, to, WR, FLAG_CAPTURE | FLAG_PROMO);
                            add_move(pos, list, &cnt, sq, to, WB, FLAG_CAPTURE | FLAG_PROMO);
                            add_move(pos, list, &cnt, sq, to, WN, FLAG_CAPTURE | FLAG_PROMO);
                        }
                    } else {
                        add_move(pos, list, &cnt, sq, to, 0, FLAG_CAPTURE);
                    }
                } else if (to == pos->ep) {
                    add_move(pos, list, &cnt, sq, to, 0, FLAG_CAPTURE | FLAG_EP);
                }
            }
        } else if (pt == WN) {
            for (int i = 0; i < 8; i++) {
                int nf = f + k_df[i], nr = r + k_dr[i];
                if (nf < 0 || nf >= 8 || nr < 0 || nr >= 8) continue;
                int to = (nr << 3) | nf;
                int target = pos->board[to];
                if (target == EMPTY) {
                    if (!captures_only) add_move(pos, list, &cnt, sq, to, 0, 0);
                } else if (piece_color(target) == them) {
                    add_move(pos, list, &cnt, sq, to, 0, FLAG_CAPTURE);
                }
            }
        } else if (pt == WK) {
            for (int i = 0; i < 8; i++) {
                int nf = f + d8_f[i], nr = r + d8_r[i];
                if (nf < 0 || nf >= 8 || nr < 0 || nr >= 8) continue;
                int to = (nr << 3) | nf;
                int target = pos->board[to];
                if (target == EMPTY) {
                    if (!captures_only) add_move(pos, list, &cnt, sq, to, 0, 0);
                } else if (piece_color(target) == them) {
                    add_move(pos, list, &cnt, sq, to, 0, FLAG_CAPTURE);
                }
            }
            if (!captures_only && !in_check(pos, us)) {
                if (us == WHITE) {
                    if ((pos->castle & 1) && pos->board[5] == EMPTY && pos->board[6] == EMPTY &&
                        !is_square_attacked(pos, 5, BLACK) && !is_square_attacked(pos, 6, BLACK)) {
                        add_move(pos, list, &cnt, 4, 6, 0, FLAG_CASTLE);
                    }
                    if ((pos->castle & 2) && pos->board[3] == EMPTY && pos->board[2] == EMPTY &&
                        pos->board[1] == EMPTY && !is_square_attacked(pos, 3, BLACK) &&
                        !is_square_attacked(pos, 2, BLACK)) {
                        add_move(pos, list, &cnt, 4, 2, 0, FLAG_CASTLE);
                    }
                } else {
                    if ((pos->castle & 4) && pos->board[61] == EMPTY && pos->board[62] == EMPTY &&
                        !is_square_attacked(pos, 61, WHITE) && !is_square_attacked(pos, 62, WHITE)) {
                        add_move(pos, list, &cnt, 60, 62, 0, FLAG_CASTLE);
                    }
                    if ((pos->castle & 8) && pos->board[59] == EMPTY && pos->board[58] == EMPTY &&
                        pos->board[57] == EMPTY && !is_square_attacked(pos, 59, WHITE) &&
                        !is_square_attacked(pos, 58, WHITE)) {
                        add_move(pos, list, &cnt, 60, 58, 0, FLAG_CASTLE);
                    }
                }
            }
        } else {
            if (pt == WR || pt == WQ) {
                for (int d = 0; d < 4; d++) {
                    int nf = f + ort_f[d], nr = r + ort_r[d];
                    while (nf >= 0 && nf < 8 && nr >= 0 && nr < 8) {
                        int to = (nr << 3) | nf;
                        int target = pos->board[to];
                        if (target == EMPTY) {
                            if (!captures_only) add_move(pos, list, &cnt, sq, to, 0, 0);
                        } else {
                            if (piece_color(target) == them) {
                                add_move(pos, list, &cnt, sq, to, 0, FLAG_CAPTURE);
                            }
                            break;
                        }
                        nf += ort_f[d];
                        nr += ort_r[d];
                    }
                }
            }
            if (pt == WB || pt == WQ) {
                for (int d = 0; d < 4; d++) {
                    int nf = f + dia_f[d], nr = r + dia_r[d];
                    while (nf >= 0 && nf < 8 && nr >= 0 && nr < 8) {
                        int to = (nr << 3) | nf;
                        int target = pos->board[to];
                        if (target == EMPTY) {
                            if (!captures_only) add_move(pos, list, &cnt, sq, to, 0, 0);
                        } else {
                            if (piece_color(target) == them) {
                                add_move(pos, list, &cnt, sq, to, 0, FLAG_CAPTURE);
                            }
                            break;
                        }
                        nf += dia_f[d];
                        nr += dia_r[d];
                    }
                }
            }
        }
    }
    return cnt;
}


static const int piece_val[7] = {0, 100, 320, 330, 500, 900, 20000};


static const int pst_pawn[64] = {
     0,  0,  0,  0,  0,  0,  0,  0,
     5, 10, 10,-20,-20, 10, 10,  5,
     5, -5,-10,  0,  0,-10, -5,  5,
     0,  0,  0, 20, 20,  0,  0,  0,
     5,  5, 10, 25, 25, 10,  5,  5,
    10, 10, 20, 30, 30, 20, 10, 10,
    50, 50, 50, 50, 50, 50, 50, 50,
     0,  0,  0,  0,  0,  0,  0,  0
};

static const int pst_knight[64] = {
    -50,-40,-30,-30,-30,-30,-40,-50,
    -40,-20,  0,  5,  5,  0,-20,-40,
    -30,  5, 10, 15, 15, 10,  5,-30,
    -30,  0, 15, 20, 20, 15,  0,-30,
    -30,  5, 15, 20, 20, 15,  5,-30,
    -30,  0, 10, 15, 15, 10,  0,-30,
    -40,-20,  0,  0,  0,  0,-20,-40,
    -50,-40,-30,-30,-30,-30,-40,-50
};

static const int pst_bishop[64] = {
    -20,-10,-10,-10,-10,-10,-10,-20,
    -10,  5,  0,  0,  0,  0,  5,-10,
    -10, 10, 10, 10, 10, 10, 10,-10,
    -10,  0, 10, 10, 10, 10,  0,-10,
    -10,  5,  5, 10, 10,  5,  5,-10,
    -10,  0,  5, 10, 10,  5,  0,-10,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -20,-10,-10,-10,-10,-10,-10,-20
};

static const int pst_rook[64] = {
     0,  0,  0,  5,  5,  0,  0,  0,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
     5, 10, 10, 10, 10, 10, 10,  5,
     0,  0,  0,  0,  0,  0,  0,  0
};

static const int pst_queen[64] = {
    -20,-10,-10, -5, -5,-10,-10,-20,
    -10,  0,  5,  0,  0,  0,  0,-10,
    -10,  5,  5,  5,  5,  5,  0,-10,
      0,  0,  5,  5,  5,  5,  0, -5,
     -5,  0,  5,  5,  5,  5,  0, -5,
    -10,  0,  5,  5,  5,  5,  0,-10,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -20,-10,-10, -5, -5,-10,-10,-20
};

static const int pst_king[64] = {
     20, 30, 10,  0,  0, 10, 30, 20,
     20, 20,  0,  0,  0,  0, 20, 20,
    -10,-20,-20,-20,-20,-20,-20,-10,
    -20,-30,-30,-40,-40,-30,-30,-20,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30
};

static const int pst_king_eg[64] = {
    -50,-40,-30,-20,-20,-30,-40,-50,
    -30,-20,-10,  0,  0,-10,-20,-30,
    -30,-10, 20, 30, 30, 20,-10,-30,
    -30,-10, 30, 40, 40, 30,-10,-30,
    -30,-10, 30, 40, 40, 30,-10,-30,
    -30,-10, 20, 30, 30, 20,-10,-30,
    -30,-30,  0,  0,  0,  0,-30,-30,
    -50,-30,-30,-30,-30,-30,-30,-50
};

static int evaluate(const Position *pos) {
    int score = 0;
    int mat_only = 0;
    int queens = 0;
    int bishops[2] = {0, 0};
    int pawn_files[2][8] = {{0}};
    int pawn_max_r[2][8];
    int pawn_min_r[2][8];
    for (int f = 0; f < 8; f++) {
        pawn_max_r[0][f] = -1; pawn_min_r[0][f] = 8;
        pawn_max_r[1][f] = -1; pawn_min_r[1][f] = 8;
    }

    for (int sq = 0; sq < 64; sq++) {
        int pc = pos->board[sq];
        if (pc == EMPTY) continue;
        int c = piece_color(pc);
        int pt = piece_type(pc);
        int f = sq & 7;
        int r = sq >> 3;
        if (pt == WQ) queens++;
        if (pt == WB) bishops[c]++;
        if (pt == WP) {
            pawn_files[c][f]++;
            if (r > pawn_max_r[c][f]) pawn_max_r[c][f] = r;
            if (r < pawn_min_r[c][f]) pawn_min_r[c][f] = r;
        }
        if (pt != WK) {
            mat_only += (c == WHITE) ? piece_val[pt] : -piece_val[pt];
        }
    }

    int endgame = (queens == 0);
    for (int sq = 0; sq < 64; sq++) {
        int pc = pos->board[sq];
        if (pc == EMPTY) continue;
        int c = piece_color(pc);
        int pt = piece_type(pc);
        int f = sq & 7;
        int r = sq >> 3;
        int wsq = (c == WHITE) ? sq : (sq ^ 56);
        int pst = 0;
        switch (pt) {
            case WP: pst = pst_pawn[wsq]; break;
            case WN: pst = pst_knight[wsq]; break;
            case WB: pst = pst_bishop[wsq]; break;
            case WR: pst = pst_rook[wsq]; break;
            case WQ: pst = pst_queen[wsq]; break;
            case WK: pst = endgame ? pst_king_eg[wsq] : pst_king[wsq]; break;
            default: break;
        }
        int bonus = 0;
        if (pt == WR) {
            if (pawn_files[c][f] == 0) {
                bonus += (pawn_files[c ^ 1][f] == 0) ? 20 : 10;
            }
            if ((c == WHITE && r == 6) || (c == BLACK && r == 1)) {
                bonus += 25;
            }
        } else if (pt == WP) {
            int adj_own = (f > 0 ? pawn_files[c][f - 1] : 0) + (f < 7 ? pawn_files[c][f + 1] : 0);
            if (adj_own == 0) bonus -= 15;
            int passed = 1;
            int adv = (c == WHITE) ? r : (7 - r);
            for (int df = -1; df <= 1; df++) {
                int nf = f + df;
                if (nf < 0 || nf > 7) continue;
                if (c == WHITE) {
                    if (pawn_max_r[BLACK][nf] > r) { passed = 0; break; }
                } else {
                    if (pawn_min_r[WHITE][nf] < r) { passed = 0; break; }
                }
            }
            if (passed) {
                static const int pass_bonus[8] = {0, 5, 15, 25, 45, 75, 120, 0};
                bonus += pass_bonus[adv];
            }
        }
        int val = piece_val[pt] + pst + bonus;
        score += (c == WHITE) ? val : -val;
    }

    if (bishops[WHITE] >= 2) score += 35;
    if (bishops[BLACK] >= 2) score -= 35;
    for (int f = 0; f < 8; f++) {
        if (pawn_files[WHITE][f] > 1) score -= 15 * (pawn_files[WHITE][f] - 1);
        if (pawn_files[BLACK][f] > 1) score += 15 * (pawn_files[BLACK][f] - 1);
    }


    if (abs(mat_only) >= 300) {
        int win_c = (mat_only > 0) ? WHITE : BLACK;
        int lose_c = win_c ^ 1;
        int wk = pos->king_sq[win_c];
        int lk = pos->king_sq[lose_c];
        int lf = lk & 7, lr = lk >> 3;
        int wf = wk & 7, wr = wk >> 3;
        int center_dist = (lf > 3 ? lf - 4 : 3 - lf) + (lr > 3 ? lr - 4 : 3 - lr);
        int king_dist = abs(wf - lf) + abs(wr - lr);
        int mop = center_dist * 12 + (14 - king_dist) * 6;
        score += (win_c == WHITE) ? mop : -mop;
    }

    return (pos->side == WHITE) ? score : -score;
}


static uint64_t g_nodes = 0;
static int g_root_side = WHITE;
static uint16_t g_killers[64][2];
static int g_history[2][64][64];

static inline uint16_t pack_move_key(const Move *m) {
    return (uint16_t)((m->from << 6) | m->to | (m->promo << 12));
}

static int is_repetition(const Position *pos) {
    int limit = pos->hist_len - 1 - pos->halfmove;
    if (limit < 0) limit = 0;
    for (int i = pos->hist_len - 3; i >= limit; i -= 2) {
        if (pos->hash_hist[i] == pos->hash) return 1;
    }
    return 0;
}

static int move_order_key(const Position *pos, const Move *m, int ply) {
    int s = 0;
    if (m->flags & FLAG_CAPTURE) {
        int vic = (m->flags & FLAG_EP) ? WP : piece_type(pos->board[m->to]);
        int att = piece_type(pos->board[m->from]);
        s += 100000 + piece_val[vic] * 16 - piece_val[att];
    } else if (m->promo) {
        s += 90000 + piece_val[piece_type(m->promo)];
    } else if (ply >= 0 && ply < 64) {
        uint16_t mk = pack_move_key(m);
        if (g_killers[ply][0] == mk) s += 80000;
        else if (g_killers[ply][1] == mk) s += 70000;
        else s += g_history[pos->side][m->from][m->to];
    }
    return s;
}

static void sort_internal_moves(const Position *pos, Move *moves, int n, int ply) {
    for (int i = 0; i < n; i++) {
        moves[i].score = move_order_key(pos, &moves[i], ply);
    }
    for (int i = 1; i < n; i++) {
        Move key = moves[i];
        int j = i - 1;
        while (j >= 0 && moves[j].score < key.score) {
            moves[j + 1] = moves[j];
            j--;
        }
        moves[j + 1] = key;
    }
}

static int draw_contempt_score(const Position *pos) {

    return (pos->side == g_root_side) ? -150 : 150;
}

static int qsearch(Position *pos, int alpha, int beta, int qply, int ply) {
    g_nodes++;
    if (pos->halfmove >= 100 || is_repetition(pos)) return draw_contempt_score(pos);

    int stand_pat = evaluate(pos);
    if (qply >= QSEARCH_MAX_PLY) return stand_pat;
    if (stand_pat >= beta) return beta;
    if (stand_pat > alpha) alpha = stand_pat;

    Move moves[MAX_MOVES];
    int n = generate_legal_moves(pos, moves, 1);
    sort_internal_moves(pos, moves, n, -1);

    for (int i = 0; i < n; i++) {
        Undo u;
        make_move(pos, &moves[i], &u);
        int score = -qsearch(pos, -beta, -alpha, qply + 1, ply + 1);
        unmake_move(pos, &moves[i], &u);

        if (score >= beta) return beta;
        if (score > alpha) alpha = score;
    }
    (void)ply;
    return alpha;
}

static int has_non_pawn_mat(const Position *pos, int side) {
    for (int sq = 0; sq < 64; sq++) {
        int pc = pos->board[sq];
        if (pc != EMPTY && piece_color(pc) == side) {
            int pt = piece_type(pc);
            if (pt >= WN && pt <= WQ) return 1;
        }
    }
    return 0;
}

static int negamax(Position *pos, int depth, int alpha, int beta, int ply, int ext_left) {
    g_nodes++;
    if (pos->halfmove >= 100 || is_repetition(pos)) return draw_contempt_score(pos);

    int checked = in_check(pos, pos->side);
    if (checked && ext_left > 0) {
        depth++;
        ext_left--;
    }

    if (depth <= 0) {
        return qsearch(pos, alpha, beta, 0, ply);
    }


    if (depth >= 4 && !checked && ply >= 3 && beta < MATE_SCORE - 200 && has_non_pawn_mat(pos, pos->side)) {
        int old_ep = pos->ep;
        uint64_t old_hash = pos->hash;
        if (pos->ep >= 0) pos->hash ^= zob_ep[pos->ep];
        pos->ep = -1;
        pos->side ^= 1;
        pos->hash ^= zob_side;
        if (pos->hist_len < MAX_HIST) pos->hash_hist[pos->hist_len++] = pos->hash;
        int null_score = -negamax(pos, depth - 3, -beta, -beta + 1, ply + 1, 0);
        if (pos->hist_len > 0) pos->hist_len--;
        pos->side ^= 1;
        pos->ep = old_ep;
        pos->hash = old_hash;
        if (null_score >= beta) return beta;
    }

    Move moves[MAX_MOVES];
    int n = generate_legal_moves(pos, moves, 0);
    if (n == 0) {
        if (checked) return -MATE_SCORE + ply;
        return draw_contempt_score(pos);
    }

    sort_internal_moves(pos, moves, n, ply);

    int best = -INF_SCORE;
    for (int i = 0; i < n; i++) {
        Undo u;
        make_move(pos, &moves[i], &u);
        int score;
        if (i == 0) {
            score = -negamax(pos, depth - 1, -beta, -alpha, ply + 1, ext_left);
        } else {
            int red = 0;
            if (depth >= 3 && i >= 6 && !checked && !(moves[i].flags & FLAG_CAPTURE) && !moves[i].promo) {
                red = 1;
            }
            score = -negamax(pos, depth - 1 - red, -alpha - 1, -alpha, ply + 1, ext_left);
            if (red && score > alpha) {
                score = -negamax(pos, depth - 1, -alpha - 1, -alpha, ply + 1, ext_left);
            }
            if (score > alpha && score < beta) {
                score = -negamax(pos, depth - 1, -beta, -alpha, ply + 1, ext_left);
            }
        }
        unmake_move(pos, &moves[i], &u);

        if (score > best) best = score;
        if (score > alpha) alpha = score;
        if (alpha >= beta) {
            if (!(moves[i].flags & FLAG_CAPTURE) && !moves[i].promo && ply < 64) {
                uint16_t mk = pack_move_key(&moves[i]);
                if (g_killers[ply][0] != mk) {
                    g_killers[ply][1] = g_killers[ply][0];
                    g_killers[ply][0] = mk;
                }
                if (g_history[pos->side][moves[i].from][moves[i].to] < 50000) {
                    g_history[pos->side][moves[i].from][moves[i].to] += depth * depth;
                }
            }
            break;
        }
    }
    return best;
}

static int cmp_root_moves(const void *a, const void *b) {
    const Move *ma = (const Move *)a;
    const Move *mb = (const Move *)b;
    if (ma->score != mb->score) {
        return (mb->score > ma->score) ? 1 : -1;
    }
    return strcmp(ma->uci, mb->uci);
}


static const char *START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";

static int apply_uci_move(Position *pos, const char *str) {
    Move moves[MAX_MOVES];
    int n = generate_legal_moves(pos, moves, 0);
    for (int i = 0; i < n; i++) {
        format_uci(&moves[i]);
        if (strcmp(moves[i].uci, str) == 0) {
            Undo u;
            make_move(pos, &moves[i], &u);
            return 1;
        }
    }
    return 0;
}

typedef struct {
    u128_t seed;
    char opponent[256];
    u128_t prng_state;
    int prng_steps;
    int multipv;
} EngineState;

static void reset_prng(EngineState *es) {
    u128_t h = hash_opponent(es->opponent);
    es->prng_state = gf2_mul(es->seed, h);
    es->prng_steps = 0;
}

static void handle_position(Position *pos, char *line) {
    char *tok = strtok(line, " \t\r\n");
    tok = strtok(NULL, " \t\r\n");
    if (!tok) return;

    if (strcmp(tok, "startpos") == 0) {
        set_fen(pos, START_FEN);
        tok = strtok(NULL, " \t\r\n");
    } else if (strcmp(tok, "fen") == 0) {
        char fen[256] = {0};
        for (int i = 0; i < 6; i++) {
            tok = strtok(NULL, " \t\r\n");
            if (!tok) break;
            if (strcmp(tok, "moves") == 0) break;
            if (i > 0) strcat(fen, " ");
            strcat(fen, tok);
        }
        set_fen(pos, fen);
        if (tok && strcmp(tok, "moves") != 0) {
            tok = strtok(NULL, " \t\r\n");
        }
    }

    if (tok && strcmp(tok, "moves") == 0) {
        while ((tok = strtok(NULL, " \t\r\n")) != NULL) {
            apply_uci_move(pos, tok);
        }
    }
}

static void handle_go(Position *pos, EngineState *es) {
    Move moves[MAX_MOVES];
    int n = generate_legal_moves(pos, moves, 0);
    if (n == 0) {
        printf("bestmove 0000\n");
        fflush(stdout);
        return;
    }

    for (int i = 0; i < n; i++) {
        format_uci(&moves[i]);
    }

    if (n == 1) {

        printf("info depth 0 score cp 0 nodes 0 string forced\n");
        printf("bestmove %s\n", moves[0].uci);
        fflush(stdout);
        return;
    }

    g_nodes = 0;
    g_root_side = pos->side;
    memset(g_killers, 0, sizeof(g_killers));
    memset(g_history, 0, sizeof(g_history));

    if (es->multipv > 2) {
        for (int i = 0; i < n; i++) {
            Undo u;
            make_move(pos, &moves[i], &u);
            moves[i].score = -negamax(pos, SEARCH_DEPTH - 1, -INF_SCORE, INF_SCORE, 1, 1);
            unmake_move(pos, &moves[i], &u);
        }
        qsort(moves, (size_t)n, sizeof(Move), cmp_root_moves);
    } else {

        sort_internal_moves(pos, moves, n, 0);

        Move top[2];
        for (int i = 0; i < 2; i++) {
            Undo u;
            make_move(pos, &moves[i], &u);
            moves[i].score = -negamax(pos, SEARCH_DEPTH - 1, -INF_SCORE, INF_SCORE, 1, 1);
            unmake_move(pos, &moves[i], &u);
        }
        if (cmp_root_moves(&moves[0], &moves[1]) <= 0) {
            top[0] = moves[0];
            top[1] = moves[1];
        } else {
            top[0] = moves[1];
            top[1] = moves[0];
        }

        for (int i = 2; i < n; i++) {
            int threshold = top[1].score + (strcmp(moves[i].uci, top[1].uci) > 0 ? 1 : 0);
            Undo u;
            make_move(pos, &moves[i], &u);
            int probe = -negamax(pos, SEARCH_DEPTH - 1, -threshold, -(threshold - 1), 1, 1);
            if (probe >= threshold) {
                moves[i].score = -negamax(pos, SEARCH_DEPTH - 1, -INF_SCORE, -(threshold - 1), 1, 1);
            } else {
                moves[i].score = -INF_SCORE;
            }
            unmake_move(pos, &moves[i], &u);

            if (moves[i].score > -INF_SCORE && cmp_root_moves(&moves[i], &top[1]) < 0) {
                if (cmp_root_moves(&moves[i], &top[0]) < 0) {
                    top[1] = top[0];
                    top[0] = moves[i];
                } else {
                    top[1] = moves[i];
                }
            }
        }
        moves[0] = top[0];
        moves[1] = top[1];
    }

    int choice = prng_next_bit(&es->prng_state);
    es->prng_steps++;

    int pv_count = es->multipv;
    if (pv_count < 1) pv_count = 1;
    if (pv_count > n) pv_count = n;
    for (int i = 0; i < pv_count; i++) {
        printf("info depth %d multipv %d score cp %d nodes %llu pv %s\n",
               SEARCH_DEPTH, i + 1, moves[i].score, (unsigned long long)g_nodes, moves[i].uci);
    }
    printf("bestmove %s\n", moves[choice].uci);
    fflush(stdout);
}

static void handle_setoption(EngineState *es, const char *line) {
    const char *name_pos = strstr(line, "name ");
    if (!name_pos) return;
    name_pos += 5;
    const char *val_pos = strstr(name_pos, " value ");
    if (!val_pos) return;

    size_t name_len = (size_t)(val_pos - name_pos);
    char name[64];
    if (name_len >= sizeof(name)) name_len = sizeof(name) - 1;
    memcpy(name, name_pos, name_len);
    name[name_len] = '\0';

    char val[256];
    strncpy(val, val_pos + 7, sizeof(val) - 1);
    val[sizeof(val) - 1] = '\0';
    size_t vlen = strlen(val);
    while (vlen > 0 && (val[vlen - 1] == '\n' || val[vlen - 1] == '\r' || val[vlen - 1] == ' ')) {
        val[--vlen] = '\0';
    }

    if (strcmp(name, "Seed") == 0) {
        es->seed = parse_hex_u128(val);
        reset_prng(es);
    } else if (strcmp(name, "Opponent") == 0) {
        strncpy(es->opponent, val, sizeof(es->opponent) - 1);
        es->opponent[sizeof(es->opponent) - 1] = '\0';
        reset_prng(es);
    } else if (strcmp(name, "MultiPV") == 0) {
        es->multipv = atoi(val);
        if (es->multipv < 1) es->multipv = 1;
    }
}

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IONBF, 0);
    init_zobrist();

    EngineState es;
    memset(&es, 0, sizeof(es));
    strcpy(es.opponent, "Opponent");
    es.multipv = 1;

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--seed") == 0 && i + 1 < argc) {
            es.seed = parse_hex_u128(argv[++i]);
        } else if (strcmp(argv[i], "--opponent") == 0 && i + 1 < argc) {
            strncpy(es.opponent, argv[++i], sizeof(es.opponent) - 1);
            es.opponent[sizeof(es.opponent) - 1] = '\0';
        }
    }
    reset_prng(&es);

    Position pos;
    set_fen(&pos, START_FEN);

    char line[8192];
    while (fgets(line, sizeof(line), stdin)) {
        size_t len = strlen(line);
        while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r')) {
            line[--len] = '\0';
        }
        if (len == 0) continue;

        if (strcmp(line, "uci") == 0) {
            printf("id name Stonkfish\n");
            printf("id author StonkfishCTF\n");
            printf("option name Seed type string default 0\n");
            printf("option name Opponent type string default Opponent\n");
            printf("option name MultiPV type spin default 1 min 1 max 256\n");
            printf("uciok\n");
            fflush(stdout);
        } else if (strcmp(line, "isready") == 0) {
            printf("readyok\n");
            fflush(stdout);
        } else if (strncmp(line, "setoption ", 10) == 0) {
            handle_setoption(&es, line);
        } else if (strcmp(line, "ucinewgame") == 0) {
            set_fen(&pos, START_FEN);
            reset_prng(&es);
        } else if (strncmp(line, "position ", 9) == 0) {
            handle_position(&pos, line);
        } else if (strncmp(line, "go", 2) == 0) {
            handle_go(&pos, &es);
        } else if (strcmp(line, "quit") == 0) {
            break;
        }
    }

    return 0;
}
