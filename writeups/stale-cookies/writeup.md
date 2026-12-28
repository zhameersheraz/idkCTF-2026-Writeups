# Stale Cookies

**Category:** Web
**Author or team:** zham (0xZen)
**Tools:** Python 3, curl

## Challenge

Stale Cookies is a web challenge with no handout: the dialog only gives a URL, `https://idkthectf-stale-cookies.chals.io/`.

Web, 100 points, 256 solves, by Halo.

![the Stale Cookies challenge dialog](assets/01-challenge.png)  
*The whole challenge is the URL: no description, no files.*

## What I tried

Explored the shop and the cookie format. The cookie is an affine map of base64 JSON; robots.txt leaks /flag and the admin page is cached.

## Solution

### The Cookie Jar site

The host runs Flask (`Server: Werkzeug/3.1.9 Python/3.12.16`) and serves a small bakery shop called Cookie Jar: nine cookie flavours, a client-side bag counter in `localStorage`, a `Sign in` form at `/login`, and a footer link `Staff kitchen` at `/admin`.

![the Cookie Jar shop home page](assets/06-site-home.png)  
*The live site at `idkthectf-stale-cookies.chals.io`: the Cookie Jar shop, with the `Sign in` link that leads to `/login`.*

![the /login form](assets/07-site-login.png)  
*`/login`: a plain username and password form with no CSRF token, and the hint "Staff sign in with their kitchen account."*

![the /admin page as guest](assets/08-site-admin-guest.png)  
*`/admin` with the anonymous guest cookie: 403 "Staff only", "You're signed in as guest, which isn't a staff account."*

The first request already hands out the thing the title is about:

```
Set-Cookie: session=3678634775818427...0468631292073; Path=/; SameSite=Lax
```

That is a 385-digit decimal integer, and it is the same value for every anonymous visitor: three fresh requests without a cookie returned the identical token. `/admin` with it answers `403 Staff only`, "You're signed in as **guest**, which isn't a staff account."

`/static/app.js` only draws the bag counter and never talks to the server, so the session cookie is the whole game.

### The cookie is a fixed product of primes

The guest token is not random. It factors as

```
3^3 * 7 * 241 * 8329 * 13140487 * 577338737 * 2115168569 * P
```

where `P` is a 1166-bit composite cofactor (it fails Miller-Rabin for bases 2 to 37, is not a perfect power, has no factor below 10^6 and no close Fermat factors; ECM up to B1 = 2^21 found nothing).

I spent a while assuming the primes encoded the session. They do not, or at least not in any way I could recover: per-character prime tables fail because two tokens that share a prefix share almost nothing (`gcd(f("staf"), f("stafff")) = 2`), the factors are not hash-to-primes of the nine cookie names, not OEIS, not divisors of a Mersenne or repunit number, and the number is not an RSA-style ciphertext either. This whole branch was a dead end: the real cookie format turned out to be much simpler.

### Login accepts any username except `staff`

`POST /login` with `username=staff&password=wrong` returns `401` and "That password doesn't match the staff account." The staff account is the only guarded one. Any other username logs in with any password: `302` to `/`, plus a new `Set-Cookie: session=...`, and `/admin` then greets that username and still returns `403` unless it is exactly `staff`.

The tokens are deterministic per username: logging in twice as `alice` or `bob` returns the same value. They are 385-digit numbers again, but with random-looking small factors (`2*4993`, `2*5*7*19`, `2^2*937`, ...) and a large composite cofactor, and they do not compose per character.

I tried the usual edges before looking further: changing the cookie to `1`, `staff`, `admin`, JSON or base64, multiplying or dividing the guest token by small primes; Unicode and whitespace usernames (`Staff`, `staff `, `staff\x00`, `staff\u200b`, `ſtaff`, fullwidth, Cyrillic `stаff`, combining marks); extra form fields (`role=staff`, `is_staff=1`); empty, missing, list, duplicate and JSON passwords; duplicate `username` parameters. Every one either hit the 401 password check or logged in as the raw string and stayed `403`.

### `robots.txt` points at `/flag`

`/robots.txt` lists two disallowed paths, `/admin` and `/flag`. Requesting `/flag` with the guest cookie returns JSON: not the flag, but the recipe that builds the cookie, plus the three constants it needs.

![robots.txt and the /flag recipe](assets/02-robots-flag.png)  
*`/robots.txt` names `/flag`; `/flag` answers with the cookie recipe and the `xor_key`, `multiplier` and `modulus` (the three long integers are shortened in this render).*

The recipe it hands out is one line of arithmetic:

```
cookie = ((int.from_bytes(base64(session_json), 'big') ^ xor_key) * multiplier) % modulus
```

So the 385-digit "prime product" is just an obfuscated client-side JSON session: base64, XOR with a fixed key, then one affine step modulo `modulus`.

![the /flag JSON in the browser](assets/09-site-flag-recipe.png)  
*`/flag` in the browser: the decoy `flag` line and the `recipe` with the three constants underneath (the long integers run past the right edge).*

### Decoding the cookie and forging `staff`

`multiplier` is invertible modulo `modulus`, so the recipe inverts in three lines: multiply by the modular inverse, XOR with `xor_key`, base64-decode. Running that on the guest cookie gives `{"user": "guest", "admin": false}`, and the `alice` cookie gives `{"user": "alice", "admin": false}`. The session format is `json.dumps({"user": <name>, "admin": <bool>})`.

The forged session is therefore `{"user": "staff", "admin": true}`. `solve/stale-cookies/solve.py` re-encodes it with the same recipe, round-trips it through the decoder to confirm, and prints the cookie.

![decoding the guest cookie and forging the staff cookie](assets/03-solver.png)  
*The solver checks that the guest cookie decodes to `guest`/`admin: false`, then prints the forged `staff` cookie and its round-trip decode.*

### The first forged page is stale

Sending the forged cookie to `/admin` works: `200 OK`, "Hi, staff", the Kitchen dashboard. But the "Kitchen code" on the page is a placeholder, `idk{REDACTED_this_page_is_from_the_cache}`, and the response headers give it away:

```
X-Cache: HIT
Age: 31786404
X-Cache-Key: /admin?
```

The page footer comment explains it: `NaiveCache v0.1: pages are cached by URL. Snapshot taken before the flag was published.` The page itself says it was generated on 24 Dec 2025, 00:45 UTC, roughly a year before the CTF. That is the "stale" in the title: the cache serves an old snapshot that predates the real flag.

![the forged cookie hits a cached, redacted page](assets/04-cached-admin.png)  
*With the forged staff cookie `/admin` returns 200, but `X-Cache: HIT` with `Age: 31786404` serves a year-old snapshot whose Kitchen code is redacted.*

![the cached Kitchen dashboard in the browser](assets/10-site-admin-cached.png)  
*The cached page in the browser: "Hi, staff" from the forged cookie, but "Page generated 24 Dec 2025, 00:45 UTC" and the Kitchen code reads `idk{REDACTED_this_page_is_from_the_cache}`.*

### Cache busting

The cache key includes the query string (`X-Cache-Key: /admin?` for the bare path). Asking for `/admin?fresh=1` uses a different key and returns a newer snapshot, generated 26 Dec 2026, 01:07 UTC, with `X-Cache: HIT`, `Age: 76397` and the comment `rendered fresh`. This one has the real flag in the Kitchen code box.

![the fresh admin page with the real flag](assets/05-fresh-flag.png)  
*`/admin?fresh=1` misses the year-old entry, lands on a newer snapshot, and shows the real Kitchen code.*

![the fresh Kitchen dashboard in the browser](assets/11-site-admin-fresh.png)  
*`/admin?fresh=1` in the browser: "Page generated 26 Dec 2026, 01:07 UTC" and the real Kitchen code `idk{c00k1e_m0nst3r_4t3_th3_st4l3_c4ch3}`.*

### Solver and verification

The Kitchen code on the fresh dashboard is the flag:

I wrote `solve/stale-cookies/solve.py` to repeat the solve (attached): it reads the recipe constants from `/flag`'s response, inverts the affine map and XOR to decode the guest cookie, forges `{"user": "staff", "admin": true}`, and prints the cookie to send as `session`. My working notes are in `notes.md`.

## Why it worked

- The 385-digit "prime product" cookie was a decoy: it was really base64 JSON under an XOR and an affine map mod `modulus`. The `admin` flag is client-side and trusted, so the staff password never mattered.
- The challenge name is the whole second half: `/admin` is cached by URL and the cached snapshot predates the flag. The cache key includes the query string, so any cache-busting parameter reaches a fresh render.
- The `/flag` endpoint was listed in `/robots.txt`; it returned the recipe rather than the flag, which is what made the cookie format invertible.
- Dead ends worth remembering: the guest token's small prime factors and its composite cofactor look like a number-theory puzzle but are just the output of the affine map; per-character token models die on a single `gcd`, and the login has no normalization gap.

## Flag

```
idk{c00k1e_m0nst3r_4t3_th3_st4l3_c4ch3}
```
