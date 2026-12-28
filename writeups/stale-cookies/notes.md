# Stale Cookies - working notes (idktheCTF 2026, web, 100, 256 solves, author Halo)

## 1. What we got

- Challenge dialog: `Stale Cookies`, 100 points, 256 solves, author **Halo**, category **web**.
- URL: `https://idkthectf-stale-cookies.chals.io/`
- No handout files, black-box web challenge.
- Dialog screenshot: `work/stale-cookies/art/challenge-dialog.png`
  (original also in `writeups/stale-cookies/assets/raw/challenge-dialog.png`).

## 2. Field / artifact map

| Field | Artifact |
|---|---|
| Category | web (dialog category, screenshot) |
| Target | `https://idkthectf-stale-cookies.chals.io/` (only host in scope) |
| Points / solves / author | 100 / 256 / Halo |
| Handout | none |

## 3. Rules checklist

- [x] One account, one team, no credential sharing.
- [x] Player runs every request and submits every flag once.
- [x] Scope: only `idkthectf-stale-cookies.chals.io` (the host the challenge gives).
- [x] No scanning/fuzzing/brute-forcing the platform or the instance; manual, low-rate probing only.
- [x] No writeup published while the event is live.

## 4. Recon so far

### 4.1 GET / (anonymous, 2026-12-27 05:08 local)

- `Server: Werkzeug/3.1.9 Python/3.12.16` -> Flask app, Python 3.12.
- 200 OK, 50,322 bytes HTML.
- `Set-Cookie: session=<385-digit decimal integer>; Path=/; SameSite=Lax` (no HttpOnly, no
  Secure, no Expires/Max-Age). Headers saved in `out/01-root-headers.txt`.
- The player ran curl from `/media/sf_downloads` instead of the workspace, so the `tee` failed
  and the HTML body was not saved; the full body is in the transcript and the key facts are
  below. (Workspace on Kali: `/media/sf_downloads/idktheCTF`.)
- Page: **Cookie Jar - Small-batch cookies** (a bakery shop, 9 cookie flavours, prices
  $3.25-$4.50, "Add to bag" buttons, bag counter in the top bar).
- Nav: `Sign in` -> `/login`; footer: `Staff kitchen` -> `/admin`.
- Assets: `/static/style.css`, `/static/app.js`.
- No flag, no hint text, no user data visible in the anonymous HTML.

### 4.2 The session cookie is a constructed integer

Value (385 decimal digits):

```
3678634775818427537204321054769393106883549627692341266405123993276498125029337489979444062427780587654056114045617401696636170344514906148026818823289797970045848166961380328578602752608388984437702271753549631366249277306043043942704309528849943567126609517066391938264412868884491130410001079775686692660395373276912282358457756273088693375412451930105357250402336442750048631292073
```

Offline analysis (`scr/analyze_cookie*.py`):

- 385 digits, 1278 bits, 160 bytes when converted big-endian. Bytes look random
  (`2d3db21e5d4df219...`), not ASCII.
- It is NOT a random integer: it factors as
  `3^3 * 7 * 241 * 8329 * 13140487 * 577338737 * 2115168569 * P`, where
  `P` is a 1166-bit **composite** cofactor (Miller-Rabin witness 2; not a perfect power,
  no factor <= 10^6, no close factors by Fermat). The smooth part is
  `S = 6087778631313767602783714395862731` (113 bits). Verified `P * S == n`.
- Probability of that smoothness at random is ~1e-24, so the server builds the cookie value
  from primes on purpose. How/why is still unknown.

### 4.3 app.js, /login, /admin (2026-12-27 05:16 local)

- `/static/app.js`: only the bag counter. `localStorage` key `cj-bag`, toast messages, no
  `fetch`, no API, no session logic. Bag is purely client-side.
- `/login` (GET, 200): form `method="post" action="/login"` with `username` (maxlength 32)
  and `password`, no CSRF token, no register link. Text: "Save your bag and reorder your
  favourites faster." and "Staff sign in with their kitchen account."
- `/admin` with the anonymous session cookie: **403 FORBIDDEN**, page "Staff only - You're
  signed in as **guest**, which isn't a staff account. The kitchen dashboard is for bakers on
  the rota." No new `Set-Cookie`, so the server accepted the 385-digit cookie and decoded it
  to the identity `guest`.
- So the cookie is a real session token (server-side session or self-contained encoding), and
  the goal is a `staff` session to see the kitchen dashboard.

### 4.4 Fresh anonymous cookies are IDENTICAL (2026-12-27 05:19 local)

- Three new `GET /` requests with no cookie sent returned the **same** `session` value as
  the very first request (byte-identical, 385 digits). The anonymous token is a fixed global
  constant, not a per-visitor random session id.
- Consequence: the token is deterministic (or generated once at server start). It is not a
  random session key, and there is no per-session randomness to exploit.
- Saved in `out/03-fresh-1.txt` .. `03-fresh-3.txt`.

### 4.5 Login probe (2026-12-27 05:23 local)

- `POST /login` with `username=staff&password=wrong` and the guest cookie:
  **401 Unauthorized**, login page re-rendered with error
  `That password doesn't match the staff account.`, username echoed as `value="staff"`,
  no `Set-Cookie` (session unchanged).
- So `staff` is a real account name and the password is the only missing piece (or the
  login can be bypassed).
- Offline while waiting: OEIS has no sequence for the prime factors; hash-to-prime guesses
  for `guest`/`staff`/`cookie` etc. gave only 1-byte-prefix noise; no algebraic special form
  for n or P; P is definitely composite (fails Miller-Rabin for all bases 2..37), not a
  perfect power, no factor <= 10^6, no close Fermat factors.

### 4.6 Altered cookies all stay guest; `guest` login gives 200 (2026-12-27 05:34 local)

- `probe_admin.py` results: `/admin` with no cookie, `1`, `staff`, `admin`, JSON `{"user":"staff"}`,
  base64 `{"user":"staff"}`, `guest*2`, `guest*5`, `guest*11`, `guest*13`, `guest//3`, `guest//7`
  ALL return **403 "signed in as guest"**. So unknown/missing/legacy/edited tokens all fall back
  to guest; no legacy format, no error, no small-prime claim flip.
- But `POST /login` with `username=guest&password=x` returned **200 with no error text** (urllib
  follows redirects, so this may be a followed redirect), very different from `username=staff`
  (401 with the error). Needs a raw no-redirect look: does a non-staff username log in without a
  password check, and does the login return a session token?

### 4.7 Login accepts any username except `staff`; issues a 385-digit token (2026-12-27 05:38 local)

`probe_login.py` results (all password `x`):

| username | response | token / identity |
|---|---|---|
| `guest` | 302 -> `/`, Set-Cookie | same token as anonymous guest; `/admin` 403 as guest |
| `alice` | 302 -> `/`, Set-Cookie | new token `7396592044...` (385 digits); `/admin` 403 as **alice** |
| `staff ` (trailing space) | 401, "That password doesn't match the staff account." | no cookie |
| `Staff` | 401, same error | no cookie |
| `staff\x00` | 302 -> `/`, Set-Cookie | new token `8113923980...`; `/admin` 403 as staff (null byte, not exact `staff`) |
| `staff' --` | 302 -> `/`, Set-Cookie | new token `1308974590...`; `/admin` 403 as `staff' --` |

So the login only checks the password when the username normalizes to `staff` (case-insensitive
and trimmed: `Staff` and `staff ` both hit the check). Any other string is logged in directly
and gets its own 385-digit session token, and `/admin` prints that username and returns 403
unless it is exactly `staff`.

Offline on the four tokens (`scr/analyze_tokens2.py`):

| token | small factors | remaining cofactor |
|---|---|---|
| guest (anon = login) | `3^3 * 7 * 241 * 8329 * 13140487 * 577338737 * 2115168569` | 1166-bit composite P |
| alice | `2 * 4993` | 1266-bit composite |
| staff\x00 | `5^2` | 1274-bit composite |
| staff' -- | `5 * 29 * 43^2` | 1258-bit composite |

Pairwise gcd: 1 everywhere except `staff\x00` vs `staff' --` share the factor 5. All tokens are
exactly 385 digits. Guest anon token == guest login token.

### 4.8 Token is deterministic per username; `f(username)` (2026-12-27 05:44 local)

`probe_login2.py`: repeat logins for `alice` and `bob` return **identical** tokens, so the
session token is a deterministic function `f(username)` (not random per login).

New tokens (`out/07-token-*.txt`):

| username | small factors | cofactor | bits |
|---|---|---|---|
| guest | `3^3*7*241*8329*13140487*577338737*2115168569` | 1166-bit composite P | 1278 |
| alice | `2*4993` | 1266-bit composite | 1279 |
| bob | `2*5*7*19` | 1263-bit composite | 1273 (384 digits) |
| a | `2^2*937` | 1267-bit composite | 1279 |
| s | `1399*1120289` | 1247-bit composite | 1278 |
| t | `43*43891` | 1258-bit composite | 1278 |
| f | `89*2543*33529` | 1246-bit composite | 1278 |
| staf | `2*59*67*2819` | 1254-bit composite | 1279 |
| stafff | `2*229` | 1269-bit composite | 1278 |
| staff\x00 | `5^2` | 1274-bit composite | 1279 |
| staff' -- | `5*29*43^2` | 1258-bit composite | 1277 |

- All cofactors after removing primes <= 3e6 are composite.
- Pairwise gcds are 1 except small-prime coincidences (2, 5, 7, 43); no shared per-character
  structure: gcd(staf, stafff)=2, gcd(stafff, staff\x00)=1, gcd(alice, a)=2.
- So `f` is not a per-character prime product; tokens look like deterministic ~1280-bit
  pseudorandom values (160 bytes; one of 11 tokens is 384 digits as expected for uniform
  160-byte values). The guest token is the odd one out (smooth product of primes).
- Tried and failed to identify f: SHAKE-128/256(160 bytes, both endians, salted variants),
  product of 5xSHA256 / 8xSHA1 / 10xMD5 with counters and separators, SHAKE/SHA512 chunk
  products, Python `random.Random(username)` getrandbits/randbytes/randint, textbook RSA
  common-factor tests with small e (3..17) and simple message encodings, perfect powers.
- Tried and failed on the guest token: factors are not hash-to-primes of the 9 cookie names
  or slugs (md5/sha1/sha2/blake2, mod 2^k or hex prefix), not OEIS, not Mersenne/repunit
  divisors, no special algebraic form for n or P.

### 4.9 Unicode/whitespace/extra-field probe: all dead (2026-12-27 05:58 local)

- `probe_unicode.py`: leading space, tab, newline, CR, NBSP, em space, ideographic space all
  hit the 401 staff password check. `staff\u200b`, `staff\ufeff`, `ſtaff`, fullwidth
  `ｓｔａｆｆ`, Cyrillic `stаff`, `staff́` all log in (302) but `/admin` shows the raw
  username and returns 403.
- Extra POST fields (`role=staff`, `is_staff=1`, `is_admin=1`, `staff=1`, `admin=1`,
  `account_type=staff`, `user_type=staff`) are ignored: token stays exactly f("alice").
- `staff\x00` token decodes to username `'staff\x00'` (NUL kept, not truncated).
- New tokens (08-*) look like all others: random small factors, ~1280 bits, composite cofactor.
- Note: `probe_login.py` read only the first `Set-Cookie` header. Need to dump the full raw
  login response headers (possible second cookie, e.g. a "stale"/"remember" cookie).

### 4.10 Raw login headers: only one cookie (2026-12-27 06:01 local)

- `curl -sS -i --data 'username=alice&password=x' .../login`: `302 FOUND`, `Location: /`,
  exactly one `Set-Cookie: session=f(alice); Path=/; SameSite=Lax`, no other headers/cookies.
- So H14 (hidden second cookie) is dead. Saved in `out/09-login-headers.txt`.

### 4.11 f("guest") == anonymous guest token; g/u/e tokens; staff edge cases (2026-12-27 06:07 local)

`probe_login3.py`:

- Cookieless `POST /login username=guest` returns **the exact same token** as the anonymous
  `GET /` guest cookie. So either f("guest") is the guest token, or the login special-cases
  "guest" (most likely: the guest session token is f("guest") / a fixed constant).
- New single-char tokens (out/10-token-*.txt):

  | user | small factors | cofactor |
  |---|---|---|
  | g | `5*17*71*571` | 1254-bit composite |
  | u | `2^5*3^2` | 1270-bit composite |
  | e | `3^3*73*149*31601*85303` | 1230-bit composite |

  (earlier: a = `2^2*937`, s = `1399*1120289`, t = `43*43891`, f = `89*2543*33529`)

- gcd(f("guest"), f("u")) = 9 = 3^2, gcd(f("guest"), f("e")) = 27 = 3^3,
  gcd(f("u"), f("e")) = 9. f("u") is even (2^5) but f("guest") is odd, so f("u") does NOT
  divide f("guest"): not a per-character product. The shared 3-powers may be chance
  (or a hint of a positional/rolling construction).
- Staff login edge cases: empty password, missing password, `password[]=x` -> 401
  "Enter a password."; duplicate password -> 401 wrong-password; JSON body -> 401.
- Token function guesses continued to fail (hash chains, concat, per-char hashes,
  seeded RNG prime patterns).

## 5. Hypotheses

| # | Hypothesis | Status | What would kill it |
|---|---|---|---|
| H1 | Cookie is plaintext/base64/JSON carrying role (`admin`, `user`) | dead: cookie is an opaque 1278-bit integer | n/a |
| H2 | Weakly signed token (Flask signed cookie, JWT, weak HMAC) | unlikely: not a Flask `eyJ...` session, not a JWT | token edits rejected / no signature oracle |
| H3 | Stale = old token still accepted (expired cookie, old key, no rotation) | open | server rejects old/tampered tokens |
| H4 | Cookie value itself leaks flag/admin secret | open (decode the integer / its factors) | decoded data has nothing useful |
| H5 | Cookie is a custom token built from primes (product of primes = claims/session data) | main lead: fixed guest token, constructed factorization | fresh cookies show no prime structure |
| H6 | Token is per-session random primes with reuse (shared factor / stale prime) | dead: every anonymous request gets the same token | n/a |
| H7 | Token is a fixed guest session; a staff token exists (login) and may share factors or be derivable | open | login shows a different scheme |
| H8 | Server decodes token by divisibility against claim primes; adding a small claim prime flips identity | dead: guest*2/5/11/13 and guest//3, guest//7 all stay guest | n/a |
| H9 | Unknown/legacy cookie values are accepted or fall through to staff | dead: every altered cookie gives 403 guest | n/a |
| H10 | Login only guards username `staff`; any other username logs in | confirmed; but `/admin` still needs the exact username `staff` | n/a |
| H11 | Token = f(username) deterministic; staff token = f("staff") derivable | open: f is deterministic but not per-character; f("staff") unknown | no relation found between tokens |
| H12 | Unicode/whitespace username bypasses the staff password check and is stored as `staff` | dead: all variants either 401 or stored raw -> 403 | n/a |
| H13 | Extra POST fields (role=staff, is_staff=1, ...) are copied into the session | dead: token identical to f("alice") | n/a |
| H14 | Login sets a second ("stale"/remember) cookie | dead: raw headers show a single Set-Cookie | n/a |
| H15 | Staff password check skipped for empty/missing/duplicate/list password | dead: all 401 ("Enter a password." / wrong-password) | n/a |
| H16 | f("guest") == anonymous guest token | confirmed: cookieless guest login returns the same token | n/a |
| H17 | Hidden endpoints/paths (`/rota`, `/kitchen`, `/staff`, `/dashboard`, `/logout`, `/account`, `/robots.txt`, CSS comments) leak the staff token or a hint | open, test with probe_paths.py | all 404 or irrelevant |
| H18 | Duplicate `username` params (HPP) make the password check and the stored username disagree | open, test with probe_paths.py | 401 or stored raw |

## 6. Evidence log (player commands, in order)

| # | Time | Command | Result |
|---|---|---|---|
| 1 | 2026-12-27 05:08 | `curl -sS -i https://idkthectf-stale-cookies.chals.io/` | 200, Werkzeug, 385-digit decimal session cookie, Cookie Jar shop page, links `/login`, `/admin`, `/static/app.js` (tee failed: wrong cwd) |
| 2 | 2026-12-27 05:16 | `curl -sS -i -b "session=..." .../static/app.js`, `/login`, `/admin` | app.js = localStorage bag only; login = plain POST form, no CSRF; `/admin` = 403 "signed in as guest" with the cookie accepted |
| 3 | 2026-12-27 05:19 | `for i in 1 2 3; curl -sS -D - -o /dev/null .../` | all three `Set-Cookie` values identical to the first cookie: guest token is a fixed constant |
| 4 | 2026-12-27 05:23 | `curl -sS -b "session=..." --data 'username=staff&password=wrong' .../login` | 401, "That password doesn't match the staff account.", no Set-Cookie |
| 5 | 2026-12-27 05:34 | `python3 work/stale-cookies/scr/probe_admin.py` | all 12 altered cookies -> 403 guest; login username=guest&password=x -> 200 no error text |
| 6 | 2026-12-27 05:37 | `python3 work/stale-cookies/scr/probe_login.py` | non-staff usernames log in with any password (302 + new 385-digit token); staff/Staff/"staff " hit the 401 password check; staff\x00 and staff' -- log in but /admin 403 |
| 7 | 2026-12-27 05:44 | `python3 work/stale-cookies/scr/probe_login2.py` | alice and bob tokens identical on repeat login -> f(username) deterministic; single-char tokens a,s,t,f,staf,stafff obtained |
| 8 | 2026-12-27 05:58 | `python3 work/stale-cookies/scr/probe_unicode.py` | all Unicode/whitespace/extra-field variants dead (401 or raw username -> 403); staff\x00 identity is 'staff\x00' |
| 9 | 2026-12-27 06:01 | `curl -sS -i --data 'username=alice&password=x' .../login` | 302, Location /, single Set-Cookie (f(alice)), no second cookie |
| 10 | 2026-12-27 06:07 | `python3 work/stale-cookies/scr/probe_login3.py` | cookieless guest login == guest token; g/u/e tokens; staff empty/missing/list/dup/JSON password all 401 |
| 11 | | `python3 work/stale-cookies/scr/probe_paths.py` (paths + CSS comments + duplicate-username HPP) | pending |

## 7. Scratch / solver files

- `work/stale-cookies/out/` raw responses (`01-root-headers.txt`, `session.txt`, `02-*.txt`)
- `work/stale-cookies/scr/analyze_cookie*.py` offline analysis of the cookie integer
- `solve/stale-cookies/` final solver (after solve)

### 4.12 robots.txt leaks `/flag` and `/logout`; HPP dead (2026-12-27 06:15 local)

- `/robots.txt` (200):
  ```
  User-agent: *
  Disallow: /admin
  Disallow: /flag
  ```
- `/rota`, `/kitchen`, `/staff`, `/dashboard`, `/account` -> 404.
- `/logout` -> **302 Location / with a Set-Cookie** (need to see what value/attributes it sets).
- `style.css` has only section comments, nothing hidden.
- Duplicate username params: `guest-then-staff` -> guest token; `staff-then-guest` and
  `staff-then-staff` -> 401 wrong password. HPP dead.
- NEXT: GET `/flag` (with the guest cookie) and dump the `/logout` Set-Cookie.

### 4.13 SOLVED: /flag leaks the cookie recipe; forged staff cookie (2026-12-27 06:17 local)

- `GET /flag` (with the guest cookie) -> 200 JSON:
  `flag` = "nope. but since you asked nicely, here's how we bake our cookies"
  `recipe` = `cookie = ((int.from_bytes(base64(session_json), 'big') ^ xor_key) * multiplier) % modulus`
  plus the three big integers (`out/12-flag.txt`).
- Inverted the recipe (`solve/stale-cookies/solve.py --check`):
  - guest cookie -> `{"user": "guest", "admin": false}`
  - alice cookie -> `{"user": "alice", "admin": false}`
  - a cookie -> `{"user": "a", "admin": false}`
  So the session JSON is `json.dumps({"user": <name>, "admin": <bool>})` and `/admin` wants
  `{"user": "staff", "admin": true}` (no staff password needed at all; the cookie is client-side
  and only obfuscated by XOR + affine mod).
- Forged cookie for `{"user": "staff", "admin": true}` saved in `out/13-staff-cookie.txt`;
  round-trip decode confirms `{'user': 'staff', 'admin': True}`.
- `/logout` just re-sets the guest cookie.
- NEXT: send the forged cookie to `/admin` (and `/flag`) to read the real flag.

### 4.14 SOLVED (2026-12-27 06:20 local)

- Forged staff cookie (`{"user": "staff", "admin": true}`) -> `/admin` 200 "Hi, staff",
  but `X-Cache: HIT`, `Age: 31786404`, `X-Cache-Key: /admin?` served the year-old snapshot
  with `idk{REDACTED_this_page_is_from_the_cache}` and the comment
  "NaiveCache v0.1: pages are cached by URL. Snapshot taken before the flag was published."
- `/admin?fresh=1` -> different cache key, `X-Cache: HIT`, `Age: 76397`, page generated
  26 Dec 2026 01:07 UTC, comment `rendered fresh`, real flag:
  `idk{c00k1e_m0nst3r_4t3_th3_st4l3_c4ch3}`.
- Writeup: `writeups/stale-cookies/Stale-Cookies.md`; solver: `solve/stale-cookies/solve.py`.
- Evidence: `out/12-flag.txt`, `out/13-admin-staff.txt`, `out/14-admin-fresh.txt`;
  renders in `writeups/stale-cookies/assets/02..05`.

### 4.15 Writeup evidence pass (2026-12-27 06:30-06:37 local)

- Terminal renders 02..05 annotated with yellow boxes and right-margin labels
  (`scr/annotate_term.py`; plain originals in `assets/raw/`).
- Live-site screenshots captured with Playwright (`scr/site_shots.mjs`; raw originals in
  `raw/site-0*.png`) and annotated (`scr/annotate_site.py`): 06-site-home.png (player's
  browser sample), 07-site-login.png, 08-site-admin-guest.png, 09-site-flag-recipe.png,
  10-site-admin-cached.png, 11-site-admin-fresh.png.
- Writeup now embeds 11 images; `writeup_check.py` reports only the 5 generic section names
  that every repo writeup shares (house format is the numbered-section style).
