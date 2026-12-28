# Copycat - osint, 100 - working ledger

## 2026-12-28 - intake

- Event: idktheCTF 2026 (26-28 Dec 2026), played as zham (0xZen).
- Challenge: **Copycat**, 100 points, author **ForeverFlames**, 48 solves at capture. Category: `osint`.
- No handout. Dialog text (verbatim):

      Satoshi Nakamoto is a recluse. Last spring he climbed Mt. Fuji, made a deal with
      something he shouldn't have, and went silent. These were his last three public
      posts, word for word: "The highest point in Japan is breathtaking!" "Please leave
      me. Let me live my final days." "Factum est. Nunc me in pace relinquite."

      Now three accounts on a small Bitcoin forum say they are him. One of them is just
      a fan with a good ear. He says he lives in Osaka. He doesn't. Your task: find the
      city he really lives in.

      https://blockhearth-forum.idktheflag-satoshi-returns.workers.dev

      Flag format: idk{city} (lowercase, no spaces, e.g. idk{newyork})

- Dialog screenshot: `writeups/copycat/assets/raw/dialog-raw.png`.
- Mode: GUIDED. The forum pages were read and screenshotted for the write-up; nothing was submitted.

## The forum

- `https://blockhearth-forum.idktheflag-satoshi-returns.workers.dev` = **Blockhearth**, "Bitcoin talk,
  kept warm since 2012". 3 boards, 9 members, 79 posts in the archive, registration closed.
- Boards: General Discussion (4 topics, 41 posts), Nodes, Wallets & Mining (2 topics, 18 posts),
  Off-topic (1 topic, 20 posts).
- Threads (all 7):
  - General: "I paid". Then prove it. (7 posts, utxo_ghost), Is Satoshi back? (22 posts, kettle_miner),
    Old usernames you miss (5 posts, oldcoin_dave), Introduce yourself (2026 edition) (7 posts, hearthkeeper)
  - Tech: Cold wallet in a humid apartment (9 posts, halvingpilled), Testnet4 faucets are all dry?
    (9 posts, block_17)
  - Off-topic: Living in Japan on sats? (20 posts, oldcoin_dave)
- Every post is served as base64 in `<span data-b="...">` and decoded by a page script (`atob` +
  TextDecoder). The `<time datetime="...">` attribute holds the exact UTC time; the page header says
  "Hover a date for the exact time (UTC)". A `robots.txt` exists (only Cloudflare content signals),
  `sitemap.xml` and the usual extra routes are 404.
- Members page: hearthkeeper (Moderator, 7711), oldcoin_dave (Legendary, 5125, Melbourne),
  kettle_miner (Senior Member, 2315, Leeds, UK), halvingpilled (Full Member, 406, Portland, OR),
  utxo_ghost (Full Member, 899), block_17 (Member, 238, Gdansk), and three Newbies:
  - **S.Nakamuda** - 19 posts, joined 2026-10-30, location **Osaka, JP**
  - **nakamuda** - 17 posts, joined 2026-11-01, no location
  - **satoshi_nakamuda** - 19 posts, joined 2026-11-02, location **Japan**, signature "Pacta sunt servanda."

## The removed post (Wayback)

- In "Is Satoshi back?", post `p1112` by satoshi_nakamuda (posted 2026-12-20 16:06:06 UTC) is now
  "[post removed by its author]", last edit 2026-12-23 02:41:09 UTC by satoshi_nakamuda.
- Wayback CDX for the domain has 11 captures on 23-24 Dec 2026. The thread capture
  `20261223021807` is 23 minutes before the edit. Its `id_` payload is zstd; decode and the post is:

      Satoshi. You told them you only want to be left alone. You will be, once it is paid.
      Until then I read every thread you read. You wrote my name down at the top of the
      mountain. Do not make me sign it here.
      Ozrevael

- So satoshi_nakamuda = **Ozrevael**, "something he shouldn't have" from the dialog, not Satoshi.

## The three accounts

- **satoshi_nakamuda** (Ozrevael): "Pacta sunt servanda." on every post; "A deal is a deal. He knows
  the terms.", "Only one of them made a promise to me. He knows which one.", "He has not paid. I would
  know.", "It is not paid. Die Natali, mane. Non diutius exspectabo.", "Vidi.", "Coins are easy to come
  by. Ask me.", "You do not need a faucet. You need to keep your word.", "Paper burns. So do other
  things.", "Every hour here is the same hour.", "The lake is never still at night. Something is always
  moving under it." Posts at all hours of the UTC day.
- **nakamuda** (real Satoshi): "I have lived near Fujiyoshida since the summer.", "The lake was very
  still this morning. You could see the whole mountain in it." (Lake Kawaguchi), "The convenience
  store under the mountain has tourists outside it every day.", Kamakura bronze statue, "Odawara has
  good fish. Go early.", "I had another name somewhere else. I do not use it anymore.", "I only use
  the test network now. Real coins are what got me into this.", "The other two can say what they
  like. I know what I did.", "I will not prove anything to you. I only want to be left alone.",
  "I am here. I did not think anyone would still be looking.", "Latine scribo quia sic scribo.
  Nolite me vexare.", "Valete.", "Debitum solutum est, ante diem IX Kalendas Ianuarias, mane."
  (Roman date = 24 Dec; posted 2026-12-23 22:12:47 UTC = 2026-12-24 07:12 JST).
- **S.Nakamuda** (the fan / copycat): location Osaka, JP; "I live in Osaka now. The food is cheap if
  you know where to go.", "Lunch in Namba today. Ramen again.", "Osaka Castle at night is worth
  seeing.", "I have been in Japan since the mountain.", "Yes. I am Satoshi. I have nothing to prove.",
  "The man who climbed the highest point in Japan is me. Nobody else.", "Factum est. I said it before
  and I say it again.", "Licentia me solum." (wrong case), "Debitum meum solvi.", "A steel plate is
  better than paper. Paper burns." (recycles nakamuda + satoshi_nakamuda), "I used one name for
  everything. Then I stopped."

## Catching the copycat

- Time-of-day words vs `<time datetime>` (Tokyo UTC+9, US Eastern EST UTC-5 after 2026-11-01):
  - p1078 2026-12-01 17:20:10 UTC "Lunch in Namba today." -> Tokyo 02:20, Eastern 12:20
  - p1090 2026-12-08 13:52:10 UTC "Walked past the old star-shaped fort this morning." -> Tokyo 22:52, Eastern 08:52
  - p1097 2026-12-11 17:35:03 UTC "Crab cakes for lunch." -> Tokyo 02:35, Eastern 12:35
  - p1100 2026-12-12 23:09:12 UTC "Osaka Castle at night is worth seeing." -> Tokyo 08:09, Eastern 18:09
  - p1114 2026-12-22 14:44:10 UTC "I paid it this morning, after breakfast." -> Tokyo 23:44, Eastern 09:44
  - Tokyo 0/5, US Eastern 5/5. All 19 posts: 08:41-22:30 Eastern (normal day), 00:03-23:44 Tokyo.
- Landmarks:
  - "Walked past the old star-shaped fort this morning. They were raising the big flag." utxo_ghost
    guessed "goryokaku? thought you were in osaka", S.Nakamuda said "I was visiting." Fort McHenry,
    Baltimore, MD: pentagonal bastion fort on Locust Point; garrison flag 30 by 42 ft (Star-Spangled
    Banner); NPS flag change daily, morning 10:00 a.m. raises the large garrison flag over the star fort.
  - "Crab cakes for lunch. Better than the ramen." Chesapeake Bay / Maryland, "Baltimore crab cakes".
- City: **Baltimore** -> `idk{baltimore}`.

## X posts

- @SatoshiNakamuda (display name "Satoshi", joined Sep 2024, 2 followers, 0 following).
- 1837296034776584268: "The highest point in Japan is breathtaking!", created 2024-09-21 01:01:24 UTC
  (snowflake; embed card shows 9:01 AM Sep 21 in UTC+8). 2 likes.
- 2060413273833447892: "@soulfullybinded Factum est. Nunc me in pace relinquite.", created
  2026-05-29 17:29:39 UTC (embed card 1:29 AM May 30 UTC+8); reply to @soulfullybinded's image post
  2060412489980887407 (2026-05-29 17:26:32 UTC). The parent's image is ASCII art and the account bio
  mentions "a tape that shouldn't exist" (a separate trail, likely the author's other challenge).
- The dialog's second post ("Please leave me. Let me live my final days.") was not in the public search
  index; the two X posts plus the dialog quote are what we have.

## Answer

`idk{baltimore}` - player to submit once. Solver `solve/copycat/solve.py` reads `solve/copycat/forum/`.
