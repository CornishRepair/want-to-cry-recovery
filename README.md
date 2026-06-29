# want_to_cry Photo Recovery

A free, open-source toolkit to recover **JPEG photos** encrypted by the
**want_to_cry** ransomware (a WannaCry imitator that appends `.want_to_cry`).

## The weakness it exploits

want_to_cry encrypts only the **first 4096 bytes** of each file. For JPEG photos,
the bulk of the image data lives past that point and survives intact. This toolkit
reconstructs the damaged header so the photos open again — no ransom, no key needed.

## Quick start (Windows)

1. Install [Python 3](https://www.python.org/downloads/) (tick *Add Python to PATH*).
2. **Copy** your `.want_to_cry` files to a working folder (work on copies!).
3. Double-click **`START_HERE.bat`** and follow the menu.

## Quick start (command line / Mac / Linux)

```bash
pip install pillow

# 1. See which cameras your files came from
python tools/identify_camera.py /path/to/encrypted

# 2. Donor-free recovery (try this first)
python tools/recover.py /path/to/encrypted /path/to/output --landing-only

# 3. Recovery with donors (for harder files)
python tools/recover.py /path/to/encrypted /path/to/output --donors /path/to/donors

# 4. Build a privacy-safe donor library from your own clean photos
python tools/make_donors.py /path/to/clean_photos /path/to/donor_library
```

## How it works

Two recovery methods:

- **Landing** (donor-free): builds a synthetic header that aligns with the intact
  JPEG structure surviving past byte 4096.
- **Graft**: transplants a clean donor's first 4096 bytes (the camera's encoding
  tables) onto your photo's surviving data. Needs a donor from the same camera model.

Files whose entire structure was in the first 4096 bytes can't be reconstructed —
they need a clean backup or file-carving (PhotoRec).

## What's included

```
START_HERE.bat            Easy Windows launcher (menu-driven)
tools/
  recover.py              The photo recovery engine (landing + graft)
  recover_videos.py       Video recovery (phone videos, index-at-end)
  device_patterns.py      Editable filename->device database
  identify_camera.py      Identify camera models of encrypted files
  make_donors.py          Build a privacy-safe donor library from clean photos
donors/                   Shared donor headers (4KB each, by camera model)
  README.md
docs/
  GUIDE.md                Full step-by-step user guide
```

## Donor headers — privacy-safe sharing

A "donor" only needs to be the **first 4096 bytes** of any photo from the same
camera model. `make_donors.py` extracts just those bytes and **scrubs the embedded
thumbnail and GPS data**, so a shared `.hdr` file contains no actual image and no
location — only the camera's encoding tables. This lets the community build a
donor library covering many cameras. See `donors/README.md`.

## Important notes

- **Always work on copies** of your encrypted files. The tools only read them, but
  copies protect against mistakes.
- **Always visually check** recovered photos — the graft method can occasionally
  produce a valid-but-wrong image.
- **Check your other backups first** — a clean cloud/email/drive copy beats any
  reconstruction.

## Contributing

If this helped you, consider contributing **donor headers** for your camera model
(via `make_donors.py`) so the next person recovers more of their photos. Pull
requests with new camera headers in `donors/` are very welcome.

## Disclaimer

Provided as-is, with no warranty. This is a community recovery aid, not
professional data-recovery or security software. Always keep backups and keep your
systems patched. Recovered files should be verified by opening them.

## License

MIT

## Note this has been created by Claude (Opus 4.8). 
My files were encrypted and I discovered that it was only the first chunk of the file.
I found an original non encrypted file and copied the 'header' and pasted it using HxD.
It worked! I had the file back. After this I spent numerous weeks using Claude to
help make python scripts to recover as many files as I could from my 100k files. 
All personal family photos.  Had some backups but not everything. 
Once I finished I utilised Claude to create this tool using the python scripts.
I'm not confident coding but have experience with SQL, C# and VB so I could 'follow'
what was going on but most as gone beyond my knowledge. Basically it works.
