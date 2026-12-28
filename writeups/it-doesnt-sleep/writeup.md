# It Doesn't Sleep

**Category:** OSINT
**Author or team:** zham (0xZen)
**Tools:** Wayback Machine, web search

## Challenge

> Three accounts on a small Bitcoin forum say they are him. One of them isn't a person.
>
> Once, it slipped and signed a post with its real name. Then it deleted the post.
>
> Your task: find the name it signed with.
>
> https://blockhearth-forum.idktheflag-satoshi-returns.workers.dev
>
> Flag format: idk{name} (lowercase, e.g. idk{beelzebub})

OSINT, 200 points, 59 solves, author ForeverFlames. No handout: the challenge is the text and the forum link again.

![the It Doesn't Sleep challenge dialog](assets/01-challenge.png)

The flag is a lowercase name, and the example `idk{beelzebub}` is a demon name. The description says one of the three accounts on the forum is not a person, that it signed one post with its real name, and then deleted the post.

## What I tried

Read the forum and the three accounts again. The removed post is still in a Wayback capture, signed with a name.

## Solution

### The forum and the three accounts

The link is the same Blockhearth forum as Copycat: 3 boards, 7 threads, 9 members, 79 posts. Posts are base64 in `data-b` spans and exact UTC times are in `<time datetime>`.

![the Blockhearth forum home page](assets/02-forum-home.png)

In General Discussion the thread "Is Satoshi back?" (28 November 2026) has three Newbie accounts claiming to be Satoshi Nakamuda: `satoshi_nakamuda` (2 November 2026, location Japan, signature "Pacta sunt servanda."), `nakamuda` (1 November 2026, no location) and `S.Nakamuda` (30 October 2026, location Osaka, JP).

![the thread Is Satoshi back? with the three accounts](assets/03-thread-back.png)

![the members page with the three new accounts](assets/04-members.png)

Which one isn't a person? Reading the threads, `satoshi_nakamuda` talks like the thing from the mountain: "A deal is a deal. He knows the terms.", "Only one of them made a promise to me. He knows which one.", "He has not paid. I would know.", "It is not paid. Die Natali, mane. Non diutius exspectabo.", and every post is signed "Pacta sunt servanda." The other two are people: `nakamuda` lives near Fujiyoshida, and `S.Nakamuda` is a fan who claims Osaka.

### The post that was deleted

In the same thread, post `p1112` by `satoshi_nakamuda` (posted 20 December 2026 16:06:06 UTC) has been edited: the text is now "[post removed by its author]", with "Last edit: Dec 23, 2026 by satoshi_nakamuda" (23 December 2026 02:41:09 UTC).

![the removed post p1112 on the current page](assets/05-thread-back-removed.png)

The text is gone from the page, but not from the web. The Wayback Machine has 11 captures of the forum from 23-24 December 2026, and the capture of this thread from 23 December 2026 02:18:07 UTC was taken 23 minutes before the edit. The archived post still has the original text:

> Satoshi. You told them you only want to be left alone. You will be, once it is paid. Until then I read every thread you read. You wrote my name down at the top of the mountain. Do not make me sign it here.
>
> Ozrevael

![the Wayback Machine snapshot with the original post signed Ozrevael](assets/06-wayback-removed.png)

The last line is the signature: **Ozrevael**. "You wrote my name down at the top of the mountain" fits the challenge text: Satoshi climbed Mt. Fuji, made a deal with "something", and the something is the account `satoshi_nakamuda`, which slipped and signed the post with its real name, then edited the post to remove it.

Two details on the way there: the raw HTML only shows `[enable JavaScript to read posts]` until the `data-b` base64 is decoded, and the Wayback `id_` payload came back zstd-compressed (no gzip magic; decompress before decoding the base64).

### Solver and verification

The flag format is `idk{name}`, lowercase. The name is Ozrevael:

Solver: `solve/it-doesnt-sleep/solve.py` (attached): it reads the saved pages in `solve/it-doesnt-sleep/forum/`, decodes the base64 posts, prints the current p1112 (removed, last edit 2026-12-23 02:41:09 UTC) next to the Wayback copy (posted 2026-12-20 16:06:06 UTC), takes the last line as the signature and prints `idk{ozrevael}`. Working notes are in `notes.md`.

![the solver comparing the current post with the Wayback copy and printing idk{ozrevael}](assets/07-solver.png)

## Why it worked

- A deleted post is still a published post. The edit removes the text from the live forum, but the Wayback capture from 23 minutes earlier has it.
- The edit timestamp is in the page ("Last edit" title attribute); comparing it with the capture time (02:18:07 vs 02:41:09 UTC) is what tells you the snapshot is the right one.
- The signature is the last line of the post: "Ozrevael", the name Satoshi wrote down at the top of the mountain.
- The example in the flag format (`idk{beelzebub}`) is a demon name, which matches the "not a person" line.
- The same forum is used by Copycat (100 points), where the same post identifies the three accounts; this challenge only needs the signature.

## Flag

```
idk{ozrevael}
```
