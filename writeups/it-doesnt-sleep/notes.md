# It Doesn't Sleep - osint, 200 - working ledger

## 2026-12-28 - intake

- Event: idktheCTF 2026 (26-28 Dec 2026), played as zham (0xZen).
- Challenge: **It Doesn't Sleep**, 200 points, author **ForeverFlames**, 59 solves at capture. Category: `osint`.
- No handout. Dialog text (verbatim):

      Three accounts on a small Bitcoin forum say they are him. One of them isn't a person.

      Once, it slipped and signed a post with its real name. Then it deleted the post.

      Your task: find the name it signed with.

      https://blockhearth-forum.idktheflag-satoshi-returns.workers.dev

      Flag format: idk{name} (lowercase, e.g. idk{beelzebub})

- Dialog screenshot: `writeups/it-doesnt-sleep/assets/raw/dialog-raw.png`.
- Mode: GUIDED. Forum pages read and screenshotted for the write-up; nothing submitted.

## Reading the clue

- "One of them isn't a person" -> the three accounts on Blockhearth claiming to be Satoshi Nakamuda
  (same forum as Copycat): S.Nakamuda, nakamuda, satoshi_nakamuda.
- "signed a post with its real name. Then it deleted the post." -> the edited post in "Is Satoshi
  back?". The example `idk{beelzebub}` is a demon name; the signature is the answer, lowercase.

## The forum (same as Copycat)

- `https://blockhearth-forum.idktheflag-satoshi-returns.workers.dev`: Blockhearth, 3 boards,
  7 threads, 9 members, 79 posts; posts base64 in `<span data-b="...">`, exact UTC in `<time datetime>`.
- "Is Satoshi back?" (General Discussion, opened by kettle_miner 2026-11-28): `satoshi_nakamuda`
  (joined 2026-11-02, Japan, sig "Pacta sunt servanda."), `nakamuda` (2026-11-01), `S.Nakamuda`
  (2026-10-30, Osaka, JP).
- satoshi_nakamuda is the non-person: "A deal is a deal. He knows the terms.", "Only one of them made
  a promise to me. He knows which one.", "He has not paid. I would know.", "It is not paid. Die
  Natali, mane. Non diutius exspectabo.", "Vidi.".

## The deleted post

- Current page: `p1112` by satoshi_nakamuda = "[post removed by its author]"; "Last edit: Dec 23,
  2026 by satoshi_nakamuda", title `2026-12-23 02:41:09 UTC`.
- Wayback CDX for the domain: 11 captures (200) on 23-24 Dec 2026. Thread capture
  `20261223021807` is 23 minutes before the edit; the `id_` payload is zstd (magic 28 b5 2f fd),
  decompress, then decode the data-b base64.
- Archived p1112 (posted `2026-12-20 16:06:06 UTC`, author satoshi_nakamuda):

      Satoshi. You told them you only want to be left alone. You will be, once it is paid.
      Until then I read every thread you read. You wrote my name down at the top of the
      mountain. Do not make me sign it here.
      Ozrevael

- Signature = last line = **Ozrevael**. Lowercase for the flag: `idk{ozrevael}`.

## Answer

`idk{ozrevael}` - player to submit. Solver `solve/it-doesnt-sleep/solve.py` (reads
`solve/it-doesnt-sleep/forum/`). Reuses the forum/Wayback evidence captured for Copycat.
