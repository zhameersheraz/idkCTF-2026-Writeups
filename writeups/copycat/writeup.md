# Copycat - idktheCTF 2026

| Player | Team | Category |
|---|---|---|
| zham | 0xZen | OSINT |

**Flag:** `idk{baltimore}`

---

## 1. What we got

> Satoshi Nakamoto is a recluse. Last spring he climbed Mt. Fuji, made a deal with something he shouldn't have, and went silent. These were his last three public posts, word for word: "The highest point in Japan is breathtaking!" "Please leave me. Let me live my final days." "Factum est. Nunc me in pace relinquite."
>
> Now three accounts on a small Bitcoin forum say they are him. One of them is just a fan with a good ear. He says he lives in Osaka. He doesn't. Your task: find the city he really lives in.
>
> https://blockhearth-forum.idktheflag-satoshi-returns.workers.dev
>
> Flag format: idk{city} (lowercase, no spaces, e.g. idk{newyork})

OSINT, 100 points, 48 solves, author ForeverFlames. No handout: the challenge is the text and the forum link.

![the Copycat challenge dialog](assets/01-challenge.png)

The flag is a city, lower case, no spaces. The description also tells us that the answer is not Osaka: one of the three accounts says he lives there, and that claim is false.

---

## 2. Blockhearth

The link opens Blockhearth, "Bitcoin talk, kept warm since 2012". It is a small forum with three boards (General Discussion, Nodes, Wallets & Mining, Off-topic), 9 members and 79 posts in the archive. Registration is closed and the footer says "one donated VPS, no ads, no tracking".

![the Blockhearth forum home page](assets/02-forum-home.png)

The header has a line worth keeping: "Hover a date for the exact time (UTC)". The posts are not plain text in the HTML either. Each one sits in a `<span data-b="...">` and a small script decodes it with `atob` when the page loads, so a grep of the raw HTML only finds `[enable JavaScript to read posts]`. The full HTML still contains every post, and every `<time datetime="...">` element carries the exact UTC timestamp.

The thread that matters is in General Discussion: "Is Satoshi back?", opened by kettle_miner on 28 November 2026. "Not that one. Nakamuda. The Fuji guy who went quiet in the spring. Three people on here now say they're him. Thoughts?"

![the thread Is Satoshi back? with the three accounts](assets/03-thread-back.png)

Three Newbie accounts answer in a row, all registered between 30 October and 2 November 2026:

- `satoshi_nakamuda`: 2 November 2026, location Japan, signature "Pacta sunt servanda."
- `nakamuda`: 1 November 2026, no location
- `S.Nakamuda`: 30 October 2026, location Osaka, JP

![the members page with the three new accounts](assets/04-members.png)

The description's sentence already fits one of them: S.Nakamuda is the account whose profile says Osaka, JP. The other six members are old regulars (hearthkeeper, oldcoin_dave, kettle_miner, halvingpilled, utxo_ghost and block_17) with thousands or hundreds of posts and join dates between 2012 and 2022.

---

## 3. Satoshi's last three posts

The description quotes three posts "word for word". Searching the first sentence finds an X account, @SatoshiNakamuda (display name Satoshi, joined September 2024, 2 followers, 0 following): "The highest point in Japan is breathtaking!", posted 21 September 2024 01:01 UTC.

![the X post The highest point in Japan is breathtaking](assets/05-x-fuji.png)

The other post from the same account that the search index returns is from 29 May 2026 17:29 UTC, a reply to @soulfullybinded: "Factum est. Nunc me in pace relinquite." ("It is done. Now leave me in peace.") This is the third post quoted in the dialog.

![the X reply Factum est. Nunc me in pace relinquite.](assets/06-x-factum.png)

The second quoted post, "Please leave me. Let me live my final days.", did not turn up in the public search index; the two X posts and the dialog quote are what we have. The parent post of the reply is an image of ASCII characters from an account called @soulfullybinded (display name "pleasereleasemysoul"), whose bio mentions "a tape that shouldn't exist"; that is a separate trail and not needed here. The X handle is worth noting though: it uses the same "Nakamuda" spelling as the forum accounts.

---

## 4. Who is who

The forum is 79 posts long, so the quickest way is to read the three claimants across all seven threads. Three roles come out.

### 4.1 satoshi_nakamuda: the thing from the mountain

The first reading of the thread is that satoshi_nakamuda is Satoshi: it says "I am Satoshi. I was there at the top. I remember it better than he does." But the account signs every post "Pacta sunt servanda" ("agreements are to be kept") and talks like a creditor, not like a recluse: "A deal is a deal. He knows the terms." "Only one of them made a promise to me. He knows which one." "He has not paid. I would know." "It is not paid. Die Natali, mane. Non diutius exspectabo." ("It is not paid. On Christmas Day, in the morning. I will not wait any longer.") It also writes "He cried at the top. Nobody saw it but me.", which is a strange thing for Satoshi to say about himself.

On 20 December 2026 16:06 UTC it posts in "Is Satoshi back?". Three days later the post is edited at 23 December 2026 02:41 UTC and the text is gone: "[post removed by its author]".

![the removed post p1112 on the current page](assets/07-thread-back-removed.png)

A removed post is not a deleted post. The Wayback Machine has a capture of the thread from 23 December 2026 02:18:07 UTC, 23 minutes before the edit, and the archived post is still there:

> Satoshi. You told them you only want to be left alone. You will be, once it is paid. Until then I read every thread you read. You wrote my name down at the top of the mountain. Do not make me sign it here.
>
> Ozrevael

![the Wayback Machine snapshot with the original post signed Ozrevael](assets/08-wayback-removed.png)

So satoshi_nakamuda is Ozrevael, "something he shouldn't have" from the description: the thing Satoshi made the deal with at the top of Mt. Fuji, whose name Satoshi wrote down at the summit. It is not Satoshi.

The payment thread shows the same voice. utxo_ghost asks when the debt was paid ("if it's on chain, the time is on chain too"). satoshi_nakamuda answers "It is not paid. Die Natali, mane." and, after nakamuda's payment post, "Vidi." ("I saw.").

![the I paid thread](assets/09-thread-proof.png)

The account's profile page lists the two posts side by side: "Vidi." on 23 December and the removed post, edited on 23 December.

![profile of satoshi_nakamuda: Vidi. and the removed post](assets/14-profile-satoshi.png)

### 4.2 nakamuda: the real Satoshi

The account with no location says "I have lived near Fujiyoshida since the summer" and "The lake was very still this morning. You could see the whole mountain in it." Fujiyoshida is the city at the north foot of Mt. Fuji, and the lake that mirrors the whole mountain is Lake Kawaguchi. It also mentions the convenience store under the mountain, a day trip to Kamakura ("The big bronze statue is smaller than I imagined") and Odawara.

![profile of nakamuda](assets/13-profile-nakamuda.png)

Its Latin is careful: "Latine scribo quia sic scribo. Nolite me vexare." ("I write in Latin because that is how I write. Do not annoy me."), "Valete.", and the Roman date "ante diem IX Kalendas Ianuarias" (24 December). The payment post is timestamped 23 December 2026 22:12:47 UTC, which is 24 December 07:12 in Tokyo: the date and the "mane" (morning) fit a writer in Japan.

The content fits the real Satoshi: "I came back to read. I do not plan to say much." "I will not prove anything to you. I only want to be left alone." "I had another name somewhere else. I do not use it anymore." "I only use the test network now. Real coins are what got me into this." "The other two can say what they like. I know what I did."

### 4.3 S.Nakamuda: the fan with a good ear

The third account says "I live in Osaka now", "Lunch in Namba today. Ramen again.", "Osaka Castle at night is worth seeing." Its profile location is "Osaka, JP".

![profile of S.Nakamuda](assets/10-profile-s-nakamuda.png)

It also copies Satoshi's voice. "Factum est. I said it before and I say it again." repeats the Latin of Satoshi's last post; "The man who climbed the highest point in Japan is me. Nobody else." repeats "The highest point in Japan is breathtaking!"; and it stitches phrases from the other two accounts ("A steel plate is better than paper. Paper burns." combines nakamuda's "Steel plate for the seed" and satoshi_nakamuda's "Paper burns. So do other things."). The Latin is where the ear shows: "Licentia me solum." is not grammatical (licentia is nominative or ablative; "leave me alone" needs the accusative licentiam). It sounds like "Nunc me in pace relinquite" but it was copied by ear, not by grammar.

![the Living in Japan on sats? thread, I live in Osaka now](assets/11-thread-japan.png)

So S.Nakamuda is the fan, the copycat of the title, and the one the description says lives in Osaka but doesn't. nakamuda is the real Satoshi, and satoshi_nakamuda is Ozrevael.

---

## 5. Catching the copycat

### 5.1 The clock

The forum's own dates are in UTC ("Hover a date for the exact time (UTC)"), and the `<time datetime>` attributes give the exact time of every post. Five of S.Nakamuda's 19 posts contain time-of-day words. Comparing those words with the clock in Tokyo (UTC+9) and on the US East Coast (UTC-5, EST after 1 November 2026):

| Post | UTC | Word | Tokyo | US Eastern | Post text |
|---|---|---|---|---|---|
| p1078 | 1 Dec 17:20 | lunch | 02:20 | 12:20 | Lunch in Namba today. Ramen again. |
| p1090 | 8 Dec 13:52 | morning | 22:52 | 08:52 | Walked past the old star-shaped fort this morning... |
| p1097 | 11 Dec 17:35 | lunch | 02:35 | 12:35 | Crab cakes for lunch. Better than the ramen. |
| p1100 | 12 Dec 23:09 | night | 08:09 | 18:09 | Osaka Castle at night is worth seeing. |
| p1114 | 22 Dec 14:44 | morning | 23:44 | 09:44 | I paid it this morning, after breakfast. |

In Osaka all five are wrong: lunch at 02:20 and 02:35, morning at 22:52, morning at 23:44, night at 08:09. On the US East Coast all five are right. All 19 posts run from 08:41 to 22:30 Eastern, a normal waking day; in Tokyo the same 19 posts run from 00:03 to 23:44, around the clock.

![the solver checking the time-of-day words against Tokyo and US Eastern time](assets/15-solver.png)

### 5.2 The landmarks

Two of the posts name real places, and neither is in Japan.

"Walked past the old star-shaped fort this morning. They were raising the big flag." utxo_ghost read the star-shaped fort as Goryokaku in Hakodate, and S.Nakamuda answered "I was visiting." Goryokaku is a star-shaped fort too, but it is not famous for a big flag. The fort that fits both halves is Fort McHenry: a pentagonal bastion fort on Locust Point in Baltimore, Maryland, and the fort whose 30 by 42 foot garrison flag inspired The Star-Spangled Banner.

![Wikipedia: Fort McHenry, a pentagonal bastion fort in Baltimore, Maryland](assets/16-fort-mchenry-wikipedia.png)

The National Park Service runs a flag change at Fort McHenry every day; in the morning the rangers raise the large garrison flag (30x42 feet) over the star fort.

![NPS flag change programs at Fort McHenry](assets/17-fort-mchenry-nps.png)

"Crab cakes for lunch. Better than the ramen." Crab cakes are the dish of the Chesapeake Bay and Maryland; Wikipedia's article names the "Baltimore crab cakes" directly.

![Wikipedia: crab cakes, Chesapeake Bay and Baltimore crab cakes](assets/18-crab-cakes-wikipedia.png)

![the Living in Japan on sats? thread, star fort, Goryokaku guess, crab cakes, Osaka Castle at night](assets/12-thread-japan-2.png)

A US Eastern clock, a star-shaped fort with a big morning flag and Maryland crab cakes put S.Nakamuda in Baltimore.

---

## 6. Flag

The flag format is idk{city}, lower case, no spaces. The city is Baltimore:

```
idk{baltimore}
```

Solver: `solve/copycat/solve.py` (attached): it reads the saved forum pages in `solve/copycat/forum/`, decodes the base64 posts, prints the removed post from the pre-edit Wayback snapshot, checks S.Nakamuda's time-of-day words against Tokyo and US Eastern time (Tokyo 0/5, US Eastern 5/5), checks nakamuda's Roman-calendar post against Tokyo time, and prints the two landmarks. Working notes are in `notes.md`.

---

## 7. Notes / what I learned

- The posts are base64 in `data-b` attributes and the dates are `<time datetime>` with exact UTC. The visible "2 weeks ago" is rewritten by JavaScript; the exact time is in the HTML all along.
- A removed post is not a deleted post. The Wayback Machine capture from 23 December 02:18 UTC was 23 minutes older than the edit (02:41 UTC) and still had the text signed "Ozrevael".
- The three accounts are three roles: the real Satoshi (nakamuda, near Fujiyoshida, Tokyo clock), the thing he made the deal with (satoshi_nakamuda, "Pacta sunt servanda", the Ozrevael post) and the copycat fan (S.Nakamuda, Osaka in the profile, US Eastern clock).
- The copycat's Latin is the tell: "Licentia me solum" has the wrong case because it was copied by ear; nakamuda's Latin and Roman date are correct and land on 24 December 07:12 in Tokyo.
- The two landmarks are real and both in Baltimore: Fort McHenry (star fort, 30x42 ft garrison flag, morning flag change) and Maryland crab cakes ("Baltimore crab cakes").
- Goryokaku in Hakodate is also a star-shaped fort, and utxo_ghost's guess shows how convincing that is; the "big flag" is what rules it out.
- The second X post quoted in the dialog ("Please leave me. Let me live my final days.") was not in the public search index; the two cards that did turn up were enough to confirm the account.
