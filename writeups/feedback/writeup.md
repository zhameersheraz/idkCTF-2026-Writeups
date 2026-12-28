# FEEDBACK

**Category:** Misc
**Author or team:** zham (0xZen)
**Tools:** Google Forms

## Challenge

> https://forms.gle/xSHQeuvvUDcEzTxz7

Misc, 1234 points, 80 solves, author "All staff". No description and no handout, just the link.

![the FEEDBACK challenge dialog](assets/01-challenge.png)

The metadata is the first joke: 1234 points and "All staff" as the author. A challenge with no description that only links to a feedback form is either a free flag or a trap.

## What I tried

The dialog only links a Google Form. The form description on the card prints the flag.

## Solution

### The form

The link opens a Google Form titled "idktheCTF feedback form". It asks for the username, the team name, whether you played solo or with a team, and a rating of the overall CTF experience from 1 to 10.

![the idktheCTF feedback form](assets/03-form-live.png)

On the form card the description line is the flag itself: `idk{th4nk_y0u_f0r_y0ur_f33db4ck}`.

![the form card with the flag in the description](assets/02-form-flag.png)

"thank you for your feedback" in leetspeak. The 1234 points and the "All staff" author are the rest of the joke: the reward for filling in the form is the flag.

### Solver and verification

The flag is printed in the form description:

No solver for this one: the flag is in the form itself. My working notes are in `notes.md`.

## Why it worked

- Read the metadata. 1234 points, "All staff", 80 solves and a forms.gle link: the challenge is the feedback form itself.
- The flag was in the form description on the card, not in the questions.

## Flag

```
idk{th4nk_y0u_f0r_y0ur_f33db4ck}
```
