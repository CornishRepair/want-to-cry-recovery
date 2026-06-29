#!/usr/bin/env python3
"""
identify_camera.py -- Identify the camera/device of encrypted files, so you know
which donor to find.

Uses TWO methods:
  1. Metadata: the camera model often survives past the encrypted region.
  2. Filename patterns: phones/cameras are often identifiable by filename alone
     (e.g. PXL_ = Pixel, 20YYMMDD_ = Samsung). These patterns live in
     device_patterns.py, which YOU and the community can extend.

  python identify_camera.py <encrypted_dir>
"""
import sys, re
from pathlib import Path
from collections import Counter

REGION=0x1000; SUFFIX=".want_to_cry"

# import the community filename-pattern database
try:
    from device_patterns import identify_by_filename
except ImportError:
    sys.path.insert(0, str(Path(__file__).parent))
    from device_patterns import identify_by_filename

KNOWN=[b'NIKON',b'Canon',b'CANON',b'SONY',b'Panasonic',b'FUJIFILM',b'OLYMPUS',
       b'GoPro',b'Apple',b'Google',b'samsung',b'SAMSUNG']

def find_model_metadata(data):
    tail=data[REGION:REGION+0x80000]
    for tag in [b'CreatorTool>',b'tiff:Model>',b'<tiff:Model>',b'Model>']:
        ti=tail.find(tag)
        if ti>=0:
            chunk=tail[ti+len(tag):ti+len(tag)+50]
            txt=bytes(c if 32<=c<127 else 32 for c in chunk).decode('ascii','replace').strip().split('<')[0].strip()
            if txt and len(txt)>4 and any(k.lower() in txt.lower().encode() for k in [m.lower() for m in KNOWN]):
                return txt
    return None

def main():
    if len(sys.argv)<2:
        print(__doc__); sys.exit(0)
    enc=Path(sys.argv[1])
    files=[p for p in enc.rglob("*"+SUFFIX)
           if p.name.lower().endswith(('.jpg'+SUFFIX,'.jpeg'+SUFFIX))]
    print(f"Scanning {len(files)} encrypted JPEGs...\n")

    devices=Counter()        # combined best-guess per file
    by_metadata=Counter()
    by_filename=Counter()
    donor_hints={}
    unidentified=0

    for p in files:
        clean_name=p.name[:-len(SUFFIX)]
        # 1. filename pattern (works even when metadata is encrypted)
        fn=identify_by_filename(clean_name)
        # 2. metadata model (more specific when present)
        try: data=p.read_bytes()
        except Exception: data=b''
        meta=find_model_metadata(data) if data else None

        if meta:
            devices[meta]+=1; by_metadata[meta]+=1
            donor_hints[meta]="sample JPEG from this exact model"
        elif fn:
            device,hint=fn
            devices[device]+=1; by_filename[device]+=1
            donor_hints[device]=hint
        else:
            unidentified+=1

    print("="*64)
    print("DEVICES IDENTIFIED  (and what donor to find for each)")
    print("="*64)
    for dev,n in devices.most_common():
        src="metadata" if dev in by_metadata else "filename"
        print(f"  {n:5}  {dev}")
        print(f"         -> donor needed: {donor_hints.get(dev,'same-model sample')}  [{src}]")
    if unidentified:
        print(f"  {unidentified:5}  (unidentified - try a same-era donor, or PhotoRec)")
    print()
    print("Tip: for cameras, search '<model> sample gallery' on dpreview.com or")
    print("imaging-resource.com for full-res straight-from-camera donor JPEGs.")
    print("For phones, any photo from the same phone model works as a donor.")
    print()
    print("Know a filename pattern we don't? Add it to tools/device_patterns.py")
    print("and share it back so it helps the next person!")

if __name__=="__main__":
    main()
