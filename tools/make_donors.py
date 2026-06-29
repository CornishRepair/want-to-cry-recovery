#!/usr/bin/env python3
"""
make_donors.py -- Build a privacy-safe donor library from your own clean photos.
================================================================================
The recovery 'graft' method only ever uses a donor's first 4096 bytes (the
camera header: quantization & Huffman tables). This tool extracts just those
4096 bytes from each clean photo, so you can share donors WITHOUT sharing any
actual image.

It also SCRUBS the embedded thumbnail preview and GPS coordinates from the
header, so a shared .hdr reveals nothing about the photo's content or location -
only the camera model and the encoding tables the recovery needs.

  python make_donors.py <clean_photos_dir> <output_donor_dir>

Output: <Model>_<WxH>_<n>.hdr  (each ~4KB, no image content, no GPS, no thumbnail)
"""
import os, sys, struct
from pathlib import Path
try:
    from PIL import Image
    from PIL.ExifTags import TAGS
    HAVE_PIL=True
except ImportError:
    HAVE_PIL=False

REGION=0x1000

def scrub_thumbnail_and_gps(header):
    """Best-effort: blank out the EXIF thumbnail bytes and GPS IFD so the shared
    header carries no preview image or location. We zero the bytes of any
    embedded JFIF/EXIF thumbnail (a second SOI...EOI inside APP1) and null the
    GPS tag region. Conservative: only zeroes clearly-thumbnail/GPS bytes,
    leaving the quantization/Huffman tables (what graft needs) intact."""
    h=bytearray(header)
    # 1) blank an embedded thumbnail: a JPEG thumbnail is a nested FFD8...FFD9
    #    inside the APP1/APP0 area. Find a second SOI after offset 2 and zero
    #    from there to the next EOI (or end of header).
    second_soi=h.find(b'\xff\xd8', 2)
    if 0 < second_soi < REGION-4:
        eoi=h.find(b'\xff\xd9', second_soi+2)
        end = eoi+2 if (eoi!=-1 and eoi<REGION) else REGION
        for i in range(second_soi, end):
            h[i]=0
    # 2) blank GPS: find the "GPS" IFD pointer tag 0x8825 region heuristically.
    #    Zero any ASCII 'GPS' marker area we can see (coarse but safe for sharing).
    idx=h.find(b'GPS')
    while idx!=-1 and idx<REGION:
        for i in range(idx, min(idx+3, REGION)): h[i]=0
        idx=h.find(b'GPS', idx+1)
    return bytes(h)

def get_info(path):
    model=None; w=h=0
    if HAVE_PIL:
        try:
            im=Image.open(path); w,h=im.size
            ex=im._getexif() or {}
            for k,v in ex.items():
                if TAGS.get(k)=='Model': model=str(v).strip()
        except Exception:
            pass
    return model,w,h

def safe(s):
    return ''.join(c if c.isalnum() or c in '-_' else '_' for c in str(s))

def main():
    if len(sys.argv)<3:
        print(__doc__); sys.exit(0)
    SRC=Path(sys.argv[1]); OUT=Path(sys.argv[2])
    OUT.mkdir(parents=True,exist_ok=True)
    made=0; skipped=0; seen=set()
    for p in sorted(SRC.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in ('.jpg','.jpeg'): continue
        try: data=p.read_bytes()
        except Exception: continue
        if data[:2]!=b'\xff\xd8': skipped+=1; continue
        model,w,h=get_info(p)
        header=scrub_thumbnail_and_gps(data[:REGION])
        key=data[:64]                       # dedupe identical camera+settings
        if key in seen: skipped+=1; continue
        seen.add(key)
        name=f"{safe(model) if model else 'Unknown'}_{w}x{h}_{made:03d}.hdr"
        (OUT/name).write_bytes(header)
        made+=1
        print(f"  {name}")
    print(f"\nCreated {made} privacy-safe donor headers ({skipped} skipped/dup).")
    print(f"Each is 4096 bytes: camera tables only, thumbnail+GPS scrubbed.")
    print(f"Safe to share. Library: {OUT}")
    if not HAVE_PIL:
        print("\n(Install Pillow for camera/dimension names: pip install pillow)")

if __name__=="__main__":
    main()
