PENTIMENTO

Recovered from a small gallery's archive server:

  tilevault.py   TileVault, the tool the curator used (Python 3 + Pillow)
  vault.lock     the curator's vault

TileVault locks a secret with a picture instead of a password. It cuts
the picture into tiles and hashes the exact pixels of each one, so a
resized or re-saved copy will not work. It does forgive a few changed
tiles. The vault also keeps a small preview, so you can see which picture
it wants:

    python3 tilevault.py info vault.lock --preview preview.jpg
    python3 tilevault.py unlock PICTURE vault.lock

The photo was not the curator's own. It is a public-domain picture that
anyone can download. But the curator touched it up before locking the
vault, and the retouched copy is gone.
