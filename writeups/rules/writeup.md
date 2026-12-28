# Rules

**Category:** Misc
**Author or team:** zham (0xZen)
**Tools:** Discord

## Challenge

Rules is the sanity check: no handout, no endpoint, no source. The dialog just says:

> Read the rules on the Discord server and you will get the flag.
>
> Join here: https://discord.gg/Z3qpEChkM

Misc, 10 points, 179 solves when I opened it.

![the Rules challenge dialog](assets/02-challenge.png)

## What I tried

Opened the challenge dialog and then the event Discord. The #rules channel topic is where the flag sits; there is nothing to decode.

## Solution

### Reading the rules channel

I joined the Discord server with the invite from the dialog and opened `#rules`. The channel topic at the top says:

> If you agree to the rules, your flag is idk{1_r34d_th3_rul3z_4nd_agr3e}

That is the flag. No decoding, no file, no endpoint: it is written in the channel description itself.

![the #rules channel topic with the flag](assets/01-discord-rules.png)

### Solver and verification

No solver for this one. My working notes are in `notes.md`.

## Why it worked

- Rules is a warm-up: the challenge sends you to the event Discord, and the flag is the topic of the `#rules` channel, not a handout.
- Check channel topics and descriptions on Discord, not just the messages.

## Flag

```
idk{1_r34d_th3_rul3z_4nd_agr3e}
```
