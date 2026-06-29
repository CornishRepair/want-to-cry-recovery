#!/usr/bin/env python3
"""
want_to_cry photo recovery engine
==================================
Recovers JPEG photos encrypted by the "want_to_cry" ransomware (a WannaCry
imitator that appends .want_to_cry and encrypts ONLY the first 4096 bytes of
each file, leaving everything from offset 0x1000 onward intact).

Two recovery methods, tried in order:
  1. LANDING  - reconstructs a synthetic header that "lands" on the intact
                JPEG structure (DQT/SOF/SOS) found past offset 0x1000. Needs
                no donor. Works when the image's structure survived intact.
  2. GRAFT    - grafts a clean donor's first 4096 bytes (its header, with the
                camera's quantization/Huffman tables) onto the target's intact
                tail. Needs a donor from the SAME camera model. Works when the
                structure is too deep for landing.

Files whose structure was entirely within the encrypted first 4096 bytes are
genuinely unrecoverable by reconstruction (need a clean backup or PhotoRec).

USAGE:
  python recover.py <encrypted_dir> <output_dir> [--donors <donor_dir>] [options]

OPTIONS:
  --donors DIR     folder of donor JPEGs or .hdr header files (for graft)
  --landing-only   only try the donor-free landing method
  --graft-only     only try donor-graft (requires --donors)
  --skip-exported  skip '_exported_' video frame-grabs (rubbish) [default on]
  --include-exported  include them
  --resume         skip files already present in output (default on)

The encrypted originals are never modified - recovery only reads them.
"""
import io, os, struct, sys
from pathlib import Path

try:
    from PIL import Image, ImageFile
except ImportError:
    print("ERROR: Pillow is required.  Install with:  pip install pillow")
    sys.exit(1)

REGION = 0x1000          # ransomware encrypts bytes 0x000-0xFFF
SUFFIX = ".want_to_cry"
MIN_DIM, MAX_DIM = 320, 12000   # plausible real-image dimensions (skip thumbnails/garbage)

# ----------------------------------------------------------------------------
# JPEG structure scanning
# ----------------------------------------------------------------------------
def scan_markers(buf, marker_byte, start=REGION):
    out=[]; i=start
    while i < len(buf)-1:
        if buf[i]==0xFF and buf[i+1]==marker_byte:
            out.append(i)
        i+=1
    return out

def scan_sofs(buf, start=REGION):
    """Return [(offset,width,height)] for all SOF0/1/2 markers."""
    out=[]; i=start
    while i < len(buf)-1:
        if buf[i]==0xFF and buf[i+1] in (0xC0,0xC1,0xC2):
            try:
                h=struct.unpack(">H",buf[i+5:i+7])[0]
                w=struct.unpack(">H",buf[i+7:i+9])[0]
                out.append((i,w,h))
            except Exception:
                pass
        i+=1
    return out

def real_sofs(buf):
    """SOFs with plausible real-image dimensions, largest area first."""
    s=[(o,w,h) for (o,w,h) in scan_sofs(buf)
       if MIN_DIM<=w<=MAX_DIM and MIN_DIM<=h<=MAX_DIM]
    s.sort(key=lambda x:-(x[1]*x[2]))
    return s

# ----------------------------------------------------------------------------
# Synthetic header builder (for landing)
# ----------------------------------------------------------------------------
def build_lead(total):
    """Build a 'total'-byte synthetic JPEG lead-in (SOI + APP1 filler) so the
    real structure that follows lands at the right offset."""
    soi=b"\xff\xd8"
    if total-2 > 0xFFFF:                     # need multiple APP1 segments
        out=bytearray(soi); rem=total-2
        while rem>0:
            chunk=min(rem,0xFFFE)
            out+=b"\xff\xe1"+struct.pack(">H",chunk)+b"\x00"*(chunk-2)
            rem-=2+chunk
        return bytes(out[:total])
    body=total-6
    return soi+b"\xff\xe1"+struct.pack(">H",body+2)+b"Exif\x00\x00"+b"\x00"*(body-6)

# ----------------------------------------------------------------------------
# Decode validation
# ----------------------------------------------------------------------------
def _looks_like_real_photo(im):
    """Reject grey boxes / near-uniform images. A real photo spreads its tones
    across many brightness levels; a corrupt 'grey' result concentrates almost
    all pixels in one or two values. Cheap checks first for speed."""
    g=im.convert("L")
    g.thumbnail((96,96))            # small sample = fast
    lo,hi=g.getextrema()
    if hi-lo < 40:                  # cheap reject: no tonal range
        return False
    h=g.histogram()
    total=sum(h)
    if total==0: return False
    if max(h)/total > 0.92:         # one brightness dominates = grey box
        return False
    if sum(1 for c in h if c > total*0.001) < 20:  # too few tones used
        return False
    return True

def decodes_clean(candidate, min_dim=MIN_DIM):
    """True if candidate decodes to a real-looking (non-grey) image of real size."""
    for trunc in (False, True):
        try:
            ImageFile.LOAD_TRUNCATED_IMAGES=trunc
            im=Image.open(io.BytesIO(candidate)); im.load()
            ImageFile.LOAD_TRUNCATED_IMAGES=False
            if im.size[0]>=min_dim and im.size[1]>=min_dim and _looks_like_real_photo(im):
                return True, im.size
        except Exception:
            ImageFile.LOAD_TRUNCATED_IMAGES=False
    return False, None

# ----------------------------------------------------------------------------
# Recovery methods
# ----------------------------------------------------------------------------
def _dqt_cluster_before(dqts, sof, gap=0x300):
    """Find the DQT table-cluster preceding a SOF and return its EARLIEST DQT.
    Multi-DQT files (e.g. Samsung) only decode if you land on the first DQT of
    the run, not the nearest one - this is the key to landing them correctly."""
    before=sorted(d for d in dqts if d<sof)
    if not before: return None
    cluster=[before[-1]]
    for d in reversed(before[:-1]):
        if cluster[-1]-d <= gap:
            cluster.append(d)
        else:
            break
    return min(cluster)

def try_landing(data):
    """Donor-free: land a synthetic lead-in on the main image's DQT cluster.
    Tries, for each real SOF (largest first): the cluster-start DQT, the first
    and last preceding DQTs, then the SOF itself; finally the very first DQT."""
    sofs=real_sofs(data)
    dqts=scan_markers(data,0xDB)
    if not sofs and not dqts: return None
    lands=[]
    for (sof,w,h) in sofs:
        c=_dqt_cluster_before(dqts, sof)
        if c is not None: lands.append(c)
        before=[d for d in dqts if d<sof]
        if before:
            lands.append(before[0]); lands.append(before[-1])
        lands.append(sof)
    if dqts: lands.append(dqts[0])
    # de-dup, preserve order
    seen=set(); ordered=[x for x in lands if not (x in seen or seen.add(x))]
    for land in ordered:
        cand=build_lead(land)+data[land:]
        ok,size=decodes_clean(cand)
        if ok: return cand, size, f"landing@{hex(land)}"
    return None

def try_graft(data, donors):
    """Graft each donor's first 4096 bytes onto the target's intact tail."""
    tail=data[REGION:]
    for dname,dhead in donors:
        cand=dhead+tail
        ok,size=decodes_clean(cand)
        if ok: return cand, size, f"graft:{dname}"
    return None

def has_structure(data):
    """Quick check: is there ANY intact JPEG structure past 0x1000?
    If not, the file is unrecoverable by reconstruction."""
    end=min(len(data),0x300000)
    i=REGION
    while i<end-1:
        if data[i]==0xFF and data[i+1] in (0xDB,0xDA,0xC0,0xC1,0xC2):
            return True
        i+=1
    return False

# ----------------------------------------------------------------------------
# Donor loading (.jpg or .hdr)
# ----------------------------------------------------------------------------
def load_donors(donor_dir):
    donors=[]
    if not donor_dir: return donors
    for p in sorted(Path(donor_dir).rglob("*")):
        if not p.is_file(): continue
        if p.suffix.lower() not in ('.jpg','.jpeg','.hdr'): continue
        try: d=p.read_bytes()
        except Exception: continue
        if d[:2]==b'\xff\xd8':
            donors.append((p.name, d[:REGION]))
    return donors

# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    args=sys.argv[1:]
    if len(args)<2 or args[0] in ('-h','--help'):
        print(__doc__); sys.exit(0)
    enc_dir=Path(args[0]); out_dir=Path(args[1])
    donor_dir=None
    for i,a in enumerate(args):
        if a=="--donors" and i+1<len(args): donor_dir=args[i+1]
    landing_only="--landing-only" in args
    graft_only="--graft-only" in args
    include_exported="--include-exported" in args
    resume = "--no-resume" not in args

    donors=load_donors(donor_dir)
    print(f"want_to_cry recovery")
    print(f"  encrypted: {enc_dir}")
    print(f"  output:    {out_dir}")
    if donors: print(f"  donors:    {len(donors)} loaded from {donor_dir}")
    elif graft_only:
        print("ERROR: --graft-only needs --donors"); sys.exit(1)
    print()

    out_dir.mkdir(parents=True, exist_ok=True)
    targets=[p for p in enc_dir.rglob("*"+SUFFIX)
             if p.name.lower().endswith((".jpg"+SUFFIX,".jpeg"+SUFFIX))]
    if not include_exported:
        targets=[p for p in targets if "_exported_" not in p.name.lower()]
    print(f"{len(targets)} encrypted JPEGs to process\n")

    ok=landed=grafted=skipped=nostruct=fail=0
    fails=[]; nostruct_list=[]
    for i,p in enumerate(targets,1):
        rel=p.relative_to(enc_dir)
        out_path=out_dir/"recovered"/rel.parent/p.name.replace(SUFFIX,"")
        if resume and out_path.exists() and out_path.stat().st_size>1000:
            skipped+=1; continue
        data=p.read_bytes()
        if not has_structure(data):
            nostruct+=1; nostruct_list.append(str(rel)); fail+=1
            print(f"\r  [{i}/{len(targets)}] ok={ok} no_struct={nostruct} fail={fail}  {p.name[:40]:40}",end="",flush=True)
            continue
        result=None
        if not graft_only:
            result=try_landing(data)
            if result: landed+=1
        if not result and not landing_only and donors:
            result=try_graft(data,donors)
            if result: grafted+=1
        if result:
            blob,size,method=result
            out_path.parent.mkdir(parents=True,exist_ok=True)
            out_path.write_bytes(blob); ok+=1
        else:
            fail+=1; fails.append(str(rel))
        print(f"\r  [{i}/{len(targets)}] ok={ok} (land={landed} graft={grafted}) skip={skipped} fail={fail}  {p.name[:35]:35}",end="",flush=True)
    print()

    print("\n"+"="*60)
    print(f"RECOVERED: {ok}  (landing={landed}, graft={grafted})")
    print(f"  already done (skipped): {skipped}")
    print(f"  no structure (need backup/PhotoRec): {nostruct}")
    print(f"  other failures: {fail-nostruct}")
    print(f"Output: {out_dir/'recovered'}")
    if nostruct_list:
        (out_dir/"needs_backup_or_photorec.txt").write_text("\n".join(nostruct_list))
        print(f"Unrecoverable list -> {out_dir/'needs_backup_or_photorec.txt'}")
    if fails:
        (out_dir/"failed.txt").write_text("\n".join(fails))
        print(f"Failed (may need a matching donor) -> {out_dir/'failed.txt'}")
    print("\nIMPORTANT: open recovered photos to check they look correct -")
    print("donor-graft can occasionally produce a valid-but-wrong image.")

if __name__=="__main__":
    main()
