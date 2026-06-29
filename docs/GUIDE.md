# want_to_cry Photo Recovery — User Guide

## What this does

The **want_to_cry** ransomware (a WannaCry imitator) renames your files with a
`.want_to_cry` extension and scrambles them. But it has a critical weakness:

> **It only encrypts the FIRST 4096 bytes of each file. Everything after that is untouched.**

For photos (JPEGs), the actual picture data mostly lives *after* those first 4096
bytes — so it survived. This tool reconstructs the small damaged part at the
start so your photos open again.

## Before you start — READ THIS

1. **Work on COPIES.** Never run recovery against your only copy of the encrypted
   files. Copy the `.want_to_cry` files to a working folder first. This tool only
   reads the encrypted files (never changes them), but copies protect you from
   mistakes.
2. **You need Python 3.** Get it from <https://www.python.org/downloads/> and tick
   **"Add Python to PATH"** when installing.
3. **Check your other backups first.** Phone photos may be in Google Photos /
   iCloud. Documents may be in email or cloud drives. A clean copy beats any
   reconstruction.

## The easy way

Double-click **`START_HERE.bat`**. It checks Python, installs the image library,
and gives you a menu. Follow the prompts.

## What to expect — the three kinds of file

After encryption, your photos fall into three groups:

| Group | What happened | Can we recover it? |
|-------|---------------|--------------------|
| **Structure intact** | The photo's internal structure survived past byte 4096 | **YES** — the donor-free "landing" method recovers these |
| **Structure deep/buried** | Structure survived but is tangled up | **YES** — needs a "donor" from the same camera model |
| **Structure destroyed** | All structure was in the first 4096 bytes | **NO** — needs a clean backup or file-carving (PhotoRec) |

Most photos are in the first two groups. The tool tells you how many fall into
the third (unrecoverable) group at the end.

## Step-by-step

### 1. Try the donor-free method first (menu option 2)
This needs nothing but your encrypted files. It recovers everything with intact
structure. Point it at your `.want_to_cry` folder and an output folder.

### 2. For the rest, use donors (menu option 3)
Some photos need a "donor" — a clean photo from the **same camera model**. The
tool grafts the donor's header (the camera's encoding tables) onto your photo's
surviving data.

The identify step uses two clues: the camera model in surviving metadata, AND
the **filename pattern** (e.g. `PXL_` = Pixel, `20YYMMDD_` = Samsung). The filename
patterns live in `tools/device_patterns.py` - a community-editable list. If your
device isn't recognised, you can add its filename pattern there (and share it).

**Where to get donors:**
- **Your own clean photos** from the same camera (if you have any that escaped
  encryption) — even one is enough for thousands of photos from that camera.
- **Use menu option 1** to identify which camera models your encrypted files came
  from. Then download a full-resolution sample photo of that model from a camera
  review site (dpreview.com and imaging-resource.com publish straight-from-camera
  sample galleries — perfect donors).
- Put donor photos (or `.hdr` donor headers) in a folder and point option 3 at it.

A donor works if it's the **same camera model**. The image content doesn't matter
— only the camera's header is used.

### 3. Check your recovered photos
**Always open a selection of recovered photos to confirm they look right.** The
donor method can occasionally produce a valid-but-wrong image. If some look
wrong, you may need a closer-matching donor.

## Making a donor library to share (menu option 4)

If you have clean photos, you can help others by sharing **donor headers** — just
the first 4096 bytes of each photo, with the thumbnail and GPS scrubbed out. These
4KB files contain no actual image and no location — only the camera's encoding
tables. See `donors/README.md`.

## Videos

Use **menu option 4** (or `tools/recover_videos.py`). Many phone videos (e.g.
Google Pixel `.TS.mp4`) store their index at the END of the file, which survived
the encryption. The tool rebuilds the small damaged header at the start using a
clean donor video from the same camera.

- You need **one clean .mp4** from the same camera as a donor - it recovers all
  videos of that type.
- Videos whose index is at the FRONT (inside the encrypted region) can't be done
  this way - they're listed in `videos_need_untrunc.txt` and need the `untrunc`
  tool or file-carving (PhotoRec).
- **Always test in VLC.** A brief glitch at the very start is normal.

## Documents

The same 4096-byte weakness applies, but documents need different repair:
- **Office files (.docx/.xlsx/.pptx):** these are ZIP archives with their index at
  the end — ZIP repair tools (7-Zip, `zip -FF`) often recover most content.
- **PDFs:** the cross-reference is at the end — `qpdf --recover` or `mutool clean`
  often rebuild them.

## If reconstruction fails

For "structure destroyed" files, the remaining options are:
- **A clean backup** — cloud sync, an old external drive, email attachments.
- **PhotoRec** (free file-carving tool) — scans the raw disk and rebuilds intact
  files independently of the damaged headers. Best run on the original drive.

## You are not alone

This ransomware hit a lot of people. If this tool helped, consider contributing
donor headers for your camera model so the next person has an easier time.
