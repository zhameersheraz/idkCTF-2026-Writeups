# koreaboo - osint, 150 - working ledger

## 2026-12-28 - intake

- Event: idktheCTF 2026 (26-28 Dec 2026), played as zham (0xZen).
- Challenge: **koreaboo**, 150 points, author **VelTa**, 117 solves at capture. Category: `osint`.
- No handout. Dialog text (verbatim):

      I've recently been so obsessed with the sound of their whistle.. I really hope I don't get
      arrested... Maybe I'll queue that game they played with them next round?
      Flag format: idk{gamename_groupname}

- Dialog screenshot: `writeups/koreaboo/assets/raw/dialog-raw.png`.
- Title hint: "koreaboo" is the name of koreaboo.com, the K-pop news site. Two of the articles
  used below are from that site.

## Reading the three lines

1. "so obsessed with the sound of their whistle" -> a group whose recent song is built on a
   whistle sound.
2. "I really hope I don't get arrested" -> the song is about being arrested.
3. "Maybe I'll queue that game they played with them next round?" -> the group played a game in
   some video; "queue" is the matchmaking verb of the game.
- Flag format `idk{gamename_groupname}`: game name + group name, lower case, underscores.
  Same style as `fortnite world tour 1` (`idk{fortnite_location_state}`), also by VelTa.

## Wrong turn: BLACKPINK

- BLACKPINK - "Whistle" (휘파람), 8 Aug 2016, debut single album SQUARE ONE; the hook is a
  whistle (Wikipedia: "whistles alluding to the title"). Official M/V `dISNgvVpWlo`, 974M views.
- BLACKPINK x PUBG Mobile "FUN MATCH" gameplay show, official PUBG MOBILE YouTube
  `VDvJTB6E0TU`, 43M views, Nov 2020; BLACKPINK played PUBG Mobile with MC Kim Heechul and
  streamers DDEDDEDDEDDE and BEENU ("landing in Erangel 2.0").
- This fits line 1 (whistle song) and gives a game for line 3 (PUBG Mobile), which is where
  the `pubgmobile_blackpink` guesses came from.
- Why it fails: "Whistle" has nothing to do with being arrested. Line 2 has no BLACKPINK
  answer. A reading that explains two lines and ignores the most specific one is wrong.

## ILLIT: "You're Under Arrest"

- ILLIT, 5th mini album BREAK EVEN, released 26 Oct 2026 18:00 KST. Title track:
  **"You're Under Arrest"** (체포하겠어).
- Whistle: pre-release whistle challenge; BELIFT LAB released the mobile rhythm game
  **Break Whistle** on 8 Oct 2026. Seoul Vibes (14 Oct 2026): "more than 40,000 people worldwide
  played Break Whistle within four days of its October 8 launch". MK (8 Oct 2026, machine
  translation): the player blows a whistle in time with the rhythm, the title track's melody
  ("I'll Arrest You" in the translation) is the BGM, "the addictive whistle sound" dance
  challenge.
- Arrest: the title is literally "You're Under Arrest". The pre-chorus: official English
  "Read him his rights, I got a lot of questions", Korean "Call Miranda, I've got a lot to
  ask" (Koreaboo, 27 Oct 2026, about the Ernesto Miranda / Miranda rights controversy).
- Koreaboo (18 Oct 2026): the group's police-inspired outfits for "You're Under Arrest"
  (police uniforms, whistles) drew accusations of sexualising female police officers. The
  article compares the case to BLACKPINK's 2020 "Lovesick Girls" nurse-outfit controversy.

## The game: League of Legends

- YouTube, ILLIT official channel: "LITgue of Legends ▶ ILLIT (아일릿) 'SUPER ILLIT' EP.14",
  published 17 Mar 2025, 29:52, 2,938,779 views at capture (2.9M), 70K likes. Video `5rXNVYJs4zk`.
- Thumbnail scoreboard: 민주 (Minju) on Katarina, 47 / 1 / 2, KDA 49.0; "롤 여신" (LoL goddess).
- Description: fans asked "민주 롤 하는 거 없써여??" (is there no Minju playing LoL?); staff
  first say no, then give in ("민주 롤 하는 거 드릴까요?" / "네!!!!!!!").
- Chapters in the description: 02:31 박민주 선생님의 롤 강의 (Teacher Park Minju's LoL lecture),
  17:43 초딩이랑 싸우는 노윤아 실존 (Yunah fighting elementary school kids is real),
  19:49 "민주(캐릭터)만 죽이면 돼" (just kill Minju's character),
  24:04 구슬아 구슬아 오리가 누구니? (Goose Goose Duck), 25:54 무서워…! 무서워…!!
- Fan clip `S0jTEnrxahA` (ILLIT布教部, 8 Dec 2026): five members in school uniforms form a
  gaming club and go to an internet cafe; practice match vs staff, then a serious match vs
  five elementary school kids where MINJU gets "47 kills and 1 death"; then the werewolf game
  Goose Goose Duck.
- Minju's Pink Cabinet (KBS Kpop), EP.13 `PjYpOIR07YY`: "LOL goddess Minju Rina 🤭 vs Overwatch
  goddess Sull General 💕 | Minju's Pink Cabinet💝 EP.13 | NMIXX", guests NMIXX (Sullyoon,
  Jiwoo), 496K views. Minju is the group's LoL player.
- "Queue" is LoL's matchmaking verb; "next round" = another match.

## Answer

- Format `idk{gamename_groupname}`: game = League of Legends -> `leagueoflegends`;
  group = ILLIT -> `illit`.
- Flag: `idk{leagueoflegends_illit}` (confirmed by the player).
- Runner-up if LoL had missed: `idk{goosegooseduck_illit}`, the other game in the same episode
  (Goose Goose Duck, played after the LoL match). "Queue" and the 47-kill match point to LoL.

## Sources

- Seoul Vibes, 14 Oct 2026: https://www.seoulvibes.net/illit-break-even-with-youre-under-arrest-teasers/
- MK (Star Today), 8 Oct 2026: https://www.mk.co.kr/en/musics/12171437
- Koreaboo, 18 Oct 2026: https://www.koreaboo.com/news/illit-accused-sexualizing-police-uniforms/
- Koreaboo, 27 Oct 2026: https://www.koreaboo.com/news/illit-faces-serious-accusation-new-song/
- YouTube, ILLIT, SUPER ILLIT EP.14: https://www.youtube.com/watch?v=5rXNVYJs4zk
- YouTube, ILLIT布教部 clip: https://www.youtube.com/watch?v=S0jTEnrxahA
- YouTube, KBS Kpop, Minju's Pink Cabinet EP.13: https://www.youtube.com/watch?v=PjYpOIR07YY
- YouTube, BLACKPINK - '휘파람 (WHISTLE)' M/V: https://www.youtube.com/watch?v=dISNgvVpWlo
- YouTube, PUBG MOBILE X BLACKPINK FUN MATCH: https://www.youtube.com/watch?v=VDvJTB6E0TU

## Evidence files

- `assets/01-challenge.png` - annotated dialog (yellow box on the three lines + flag format).
- `assets/02-blackpink-whistle.png` - BLACKPINK "Whistle" M/V (974M views), the wrong turn.
- `assets/03-pubg-funmatch.png` - PUBG MOBILE X BLACKPINK FUN MATCH (43M views, Nov 2020).
- `assets/04-seoulvibes-whistle.png` - Seoul Vibes: whistle teaser and Break Whistle, 40,000 players in four days.
- `assets/05-mk-breakwhistle.png` - MK: Break Whistle rhythm game built on the title track's whistle.
- `assets/06-koreaboo-uniforms.png` - Koreaboo: police uniforms and whistles for "You're Under Arrest".
- `assets/07-koreaboo-miranda.png` - Koreaboo: the pre-chorus ("Read him his rights" / "Call Miranda").
- `assets/08-yt-episode.png` - SUPER ILLIT EP.14 "LITgue of Legends", 2.9M views, 17 Mar 2025, thumbnail 47/1/2.
- `assets/09-yt-chapters.png` - EP.14 chapters: 17:43 elementary school kids, 24:04 Goose Goose Duck.
- `assets/10-yt-47kills.png` - fan clip summary: Minju 47 kills and 1 death vs five elementary school kids.
- `assets/11-pink-cabinet.png` - Minju's Pink Cabinet EP.13 with NMIXX ("LOL goddess Minju").
- Originals in `writeups/koreaboo/assets/raw/`; capture helpers in `work/koreaboo/scr/`.
