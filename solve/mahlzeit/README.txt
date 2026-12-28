Mahlzeit

A visitor sat at our release engineer's unlocked workstation for about two
minutes at lunch. They left with the USB stick they plugged in. We happened
to be capturing USB traffic for an unrelated keyboard driver bug, so here is
the capture. Please answer the incident team's questions.


Files

  capture.pcapng    USB bus 1 of the workstation, from Linux usbmon.
                    All times in it are UTC.
  ir_questions.py   The questions. It checks your answers and gives the flag.


How to answer

Run it and answer the questions one at a time:

    python3 ir_questions.py

Or put your answers in a text file, one per line in question order, and run:

    python3 ir_questions.py --answers answers.txt

It needs Python 3.8 or newer and nothing else. It tells you which answers are
right. The flag needs all ten.


Notes

  IT started the capture over SSH at 12:30 UTC and ran lsusb -v once.
  Hashes are SHA-256, written in hex.
  For Q5, give the path from the root of the drive, like dir/file.ext.
  For Q9, give the passphrase itself, exactly as openssl got it. Case matters.
