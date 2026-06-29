#!/usr/bin/env python3
"""
recover_videos.py -- Recover encrypted MP4/MOV videos where the index (moov atom)
survived at the END of the file.
================================================================================
Many phone videos (notably Google Pixel .TS.mp4) store their index ("moov" atom)
at the END of the file - which is PAST the encrypted first 4096 bytes, so it
survived. Only the small ftyp + mdat header at the very start was damaged. This
tool rebuilds that header from a donor video (same camera/format), keeping the
intact body and the exact file length so the surviving index stays valid.

WHAT THIS CAN RECOVER:
  - Videos with "moov" at the end (most phone videos: Pixel, many Samsung, etc.)

WHAT IT CAN'T:
  - Videos with "moov" at the FRONT (inside the encrypted region) - those need a
    tool like 'untrunc', or file-carving (PhotoRec).
  - .avi and other non-MP4 formats.

  python recover_videos.py <encrypted_dir> <donor_dir> <output_dir>

  donor_dir: a folder with at least one CLEAN .mp4 from the same camera/format
             (e.g. one clean Pixel .TS.mp4 recovers all your Pixel videos).

ALWAYS test recovered videos in a player (e.g. VLC). A brief glitch at the very
start is normal; the rest should play fine.
"""
from pathlib import Path
import struct, sys

SUFFIX=".want_to_cry"

def donor_layout(donor):
    """Parse the donor's ftyp + mdat header layout."""
    if donor[4:8]!=b"ftyp":
        return None
    ftyp_size=int.from_bytes(donor[0:4],"big")
    ftyp=donor[:ftyp_size]; off=ftyp_size
    if donor[off+4:off+8]!=b"mdat":
        return None
    size32=int.from_bytes(donor[off:off+4],"big")
    if size32==1:                       # 64-bit mdat size
        return ftyp, off, off+16, True
    return ftyp, off, off+8, False      # 32-bit mdat size

def main():
    if len(sys.argv)<4:
        print(__doc__); sys.exit(0)
    ENC=Path(sys.argv[1]); DON=Path(sys.argv[2]); OUT=Path(sys.argv[3])
    OUT.mkdir(parents=True,exist_ok=True)

    donors=[p for p in DON.rglob("*") if p.is_file() and p.suffix.lower()==".mp4"]
    if not donors:
        print(f"ERROR: need at least one clean .mp4 donor in {DON}")
        print("(one clean video from the same camera recovers all of that camera's videos)")
        sys.exit(1)
    layout=None; donor_name=None
    for d in donors:
        L=donor_layout(d.read_bytes())
        if L: layout=L; donor_name=d.name; break
    if not layout:
        print("ERROR: donor isn't ftyp-first MP4 - try a different clean video."); sys.exit(1)
    ftyp,mdat_start,payload_off,is64=layout
    print(f"Donor: {donor_name}  ftyp={len(ftyp)}B  {'64-bit' if is64 else '32-bit'} mdat\n")

    targets=[p for p in ENC.rglob("*.mp4"+SUFFIX)] + [p for p in ENC.rglob("*.mov"+SUFFIX)]
    print(f"{len(targets)} encrypted videos to process\n")
    ok=0; no_moov=0; err=0; no_moov_list=[]
    for i,p in enumerate(sorted(targets),1):
        data=p.read_bytes(); total=len(data)
        m=data.find(b"moov")
        if m<4:
            no_moov+=1; no_moov_list.append(p.name)
            print(f"  SKIP {p.name[:50]} (moov not at end - needs untrunc/PhotoRec)")
            continue
        moov_atom=m-4
        mdat_total=moov_atom-mdat_start
        if mdat_total<=0:
            no_moov+=1; no_moov_list.append(p.name); continue
        head=bytearray(ftyp)
        if is64:
            head+=struct.pack(">I",1)+b"mdat"+struct.pack(">Q",mdat_total)
        else:
            head+=struct.pack(">I",mdat_total)+b"mdat"
        if len(head)!=payload_off:
            err+=1; continue
        recovered=bytes(head)+data[payload_off:]
        if len(recovered)!=total:
            err+=1; continue
        rel=p.relative_to(ENC)
        dest=OUT/"recovered"/rel.parent/p.name.replace(SUFFIX,"")
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(recovered); ok+=1
        print(f"  OK   {p.name.replace(SUFFIX,'')[:50]}  ({total:,}B)")

    print("\n"+"="*60)
    print(f"RECOVERED: {ok}")
    print(f"  moov not at end (need untrunc/PhotoRec): {no_moov}")
    print(f"  errors: {err}")
    print(f"Output: {OUT/'recovered'}")
    if no_moov_list:
        (OUT/"videos_need_untrunc.txt").write_text("\n".join(no_moov_list))
        print(f"List of harder videos -> {OUT/'videos_need_untrunc.txt'}")
    print("\nTEST recovered videos in VLC. A brief glitch at the very start is")
    print("normal; the rest should play. If a video is all-grey or won't play,")
    print("the donor may not match - try a donor from the exact same camera.")

if __name__=="__main__":
    main()
