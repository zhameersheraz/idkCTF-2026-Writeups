# koreaboo

**Category:** OSINT
**Author or team:** zham (0xZen)
**Tools:** Web search, YouTube

## Challenge

> I've recently been so obsessed with the sound of their whistle.. I really hope I don't get arrested... Maybe I'll queue that game they played with them next round?
>
> Flag format: idk{gamename_groupname}

OSINT, 150 points, 117 solves, author VelTa. No handout: the whole challenge is the three lines, the title and the flag format.

![the koreaboo challenge dialog](assets/01-challenge.png)

The title is the first hint. Koreaboo (koreaboo.com) is a K-pop news site, so the answer is a K-pop group, and the two articles that carry the clues are Koreaboo articles.

## What I tried

Read the three lines and tried BLACKPINK's Whistle first; nothing in it explains the arrest. ILLIT's police concept and the League of Legends episode fit.

## Solution

### Reading the three lines

Each line is a separate clue about the same group:

- "so obsessed with the sound of their whistle" is about a song with a whistle hook.
- "I really hope I don't get arrested" is about an arrest. That is unusually specific for a pop song.
- "Maybe I'll queue that game they played with them next round?" is about a video game the group played in some show. "Queue" is the word you use to enter a match in a competitive online game.

The flag format `idk{gamename_groupname}` confirms that the answer is a game plus a group, in lower case with an underscore between them. That is the same pattern as `fortnite world tour 1` (`idk{fortnite_location_state}`), also by VelTa.

### The wrong turn: BLACKPINK

The first name that comes to mind for "K-pop group with a whistle song" is BLACKPINK. "Whistle" (휘파람) is the group's debut single from 8 August 2016, released on the single album SQUARE ONE, and the whole hook is a whistle. The official music video has 974 million views.

![BLACKPINK Whistle M/V on YouTube](assets/02-blackpink-whistle.png)

BLACKPINK also has a game connection. In November 2020 PUBG MOBILE ran a "FUN MATCH" gameplay show with the group: the members dropped into Erangel 2.0 with MC Kim Heechul and the streamers DDEDDEDDEDDE and BEENU. The official upload has 43 million views.

![PUBG MOBILE X BLACKPINK FUN MATCH on YouTube](assets/03-pubg-funmatch.png)

So the first guesses went down this road, something like `idk{pubgmobile_blackpink}`. They explain line 1 and they give a game for line 3, but they leave line 2 completely unexplained. "Whistle" is about a crush and the whistle is a signal of attraction; nobody is arrested, and no BLACKPINK song is about an arrest. A reading that ignores the most specific line is the wrong reading.

### ILLIT: the whistle and the arrest

The group that fits all three lines is ILLIT. Their fifth mini album, BREAK EVEN, came out on 26 October 2026, and the title track is called "You're Under Arrest" (체포하겠어).

The whistle is not just in the song. Before the release there was a whistle-themed pre-release challenge, and on 8 October 2026 the group launched "Break Whistle", a mobile rhythm game built around that whistle sound. Seoul Vibes reported that more than 40,000 people worldwide played the game within four days of launch.

![Seoul Vibes: whistle teaser and Break Whistle](assets/04-seoulvibes-whistle.png)

MK's article on the game describes the mechanic: memories of someone you once liked come up, and you blow a whistle in time with the rhythm to cut them off. The melody of the title track is the background music. The translation renders the title as "I'll Arrest You" and calls the hook of the dance challenge "the addictive whistle sound".

![MK: Break Whistle and the title track](assets/05-mk-breakwhistle.png)

The second line is the title itself. Koreaboo's first article about the comeback covers the police styling: the members wear stylized police uniforms and the concept includes whistles, and some Korean netizens accused HYBE of sexualizing female police officers.

![Koreaboo: police uniforms and whistles](assets/06-koreaboo-uniforms.png)

Koreaboo's second article is about the lyrics. The pre-chorus starts with "Read him his rights, I got a lot of questions" in the official English translation; the Korean line is "Call Miranda, I've got a lot to ask". Some posts claimed the song was naming Ernesto Miranda, while fans pointed out that it is the Miranda warning that police read when they arrest someone.

![Koreaboo: the Miranda pre-chorus](assets/07-koreaboo-miranda.png)

So line 1 is the whistle of "You're Under Arrest" and line 2 is the arrest in the title and the Miranda pre-chorus. One line left.

### The game: League of Legends

ILLIT's own variety show is SUPER ILLIT, and one episode is a gaming episode. Episode 14 is called "LITgue of Legends", published on 17 March 2025 and 29 minutes 52 seconds long. It has 2.9 million views at the time I looked.

![SUPER ILLIT EP.14 LITgue of Legends](assets/08-yt-episode.png)

The thumbnail already shows the punchline: the in-game scoreboard has Minju on Katarina at 47 kills, 1 death and 2 assists, a 49.0 KDA, with the caption "롤 여신" (League of Legends goddess). The description has the fans asking for Minju playing League of Legends, the staff saying no, and then giving in.

The chapter list in the description names the rest of the episode. At 17:43 there is "초딩이랑 싸우는 노윤아 실존" (Yunah fighting elementary school kids is real), and at 24:04 "구슬아 구슬아 오리가 누구니?" (Goose Goose Duck).

![EP.14 chapters: elementary school kids and Goose Goose Duck](assets/09-yt-chapters.png)

The episode itself: the five members dress in school uniforms, form a gaming club and go to a PC bang. After a practice match against the staff they play a serious match against five elementary school kids, and Minju carries it. A fan clip that summarizes the episode describes the match as "MINJU's incredible 47 kills and 1 death in a serious showdown against five elementary school kids", and then the group plays the werewolf game Goose Goose Duck.

![fan clip summary of EP.14: Minju's 47 kills and 1 death](assets/10-yt-47kills.png)

Minju's role as the group's League of Legends player is not a one-off. Her own KBS Kpop web show, Minju's Pink Cabinet, has an episode titled "LOL goddess Minju Rina vs Overwatch goddess Sull General" with NMIXX's Sullyoon and Jiwoo.

![Minju's Pink Cabinet EP.13 with NMIXX](assets/11-pink-cabinet.png)

"Queue" in the challenge is the matchmaking verb of League of Legends, and "next round" is the next match after the one in the episode. "Them" fits the five elementary school kids ILLIT faced. The same episode also ends with Goose Goose Duck, so `idk{goosegooseduck_illit}` was the runner-up; "queue" and the 47-kill match are what point at League of Legends.

### Solver and verification

The format is `idk{gamename_groupname}`: game name first, group name second, lower case and joined with an underscore.

- Game: League of Legends -> `leagueoflegends`
- Group: ILLIT -> `illit`

No solver for this one: the answer is the game and the group, found from the articles and the episode. My working notes are in `notes.md`.

## Why it worked

- The title is a hint. "koreaboo" is the site where the police-uniform and Miranda stories were published.
- "Whistle" alone points at BLACKPINK, and BLACKPINK even has a PUBG Mobile game show. The second line is the discriminator: "You're Under Arrest" is a literal song title, and BLACKPINK's "Whistle" has no arrest in it.
- "Queue" is League of Legends language. "Next round" fits another match.
- The same episode contains two games (League of Legends and Goose Goose Duck), so line 3 needed the verb "queue" and the flag format to pick the right one.
- The episode chapter list is a fast way to check what happens in a long video: 17:43 for the elementary school match and 24:04 for Goose Goose Duck.

## Flag

```
idk{leagueoflegends_illit}
```
