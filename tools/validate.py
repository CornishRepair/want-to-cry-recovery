#!/usr/bin/env python3
"""
validate.py -- Check recovered photos and flag any that are grey/blank/corrupt.
Useful as a final check, or to scan an existing output folder.

  python validate.py <folder_of_recovered_photos>

Moves (or just lists) suspicious grey/uniform images so you can spot any that
slipped through. Use --move to relocate bad ones into a 'suspect_grey' subfolder.
"""
import sys, os
from pathlib import Path
try:
    from PIL import Image
except ImportError:
    print("Install Pillow: pip install pillow"); sys.exit(1)

def looks_real(path):
    try:
        im=Image.open(path); im.load()
        g=im.convert("L"); g.thumbnail((128,128))
        h=g.histogram(); total=sum(h)
        if total==0: return False
        lo,hi=g.getextrema()
        if hi-lo<40: return False
        if max(h)/total>0.92: return False
        if sum(1 for c in h if c>total*0.001)<20: return False
        return True
    except Exception:
        return False

def main():
    if len(sys.argv)<2:
        print(__doc__); sys.exit(0)
    root=Path(sys.argv[1]); move="--move" in sys.argv
    good=0; bad=0; bad_list=[]
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in ('.jpg','.jpeg','.png'):
            if looks_real(p): good+=1
            else:
                bad+=1; bad_list.append(p)
                if move:
                    d=root/"suspect_grey"/p.relative_to(root)
                    d.parent.mkdir(parents=True,exist_ok=True)
                    p.rename(d)
    print(f"Good images: {good}")
    print(f"Suspect (grey/blank/corrupt): {bad}")
    if bad_list and not move:
        print("\nSuspect files:")
        for p in bad_list[:40]: print(f"  {p}")
        if len(bad_list)>40: print(f"  ... and {len(bad_list)-40} more")
        print("\nRe-run with --move to relocate these into a 'suspect_grey' folder.")
    elif move and bad:
        print(f"Moved {bad} suspect files into {root/'suspect_grey'}")

if __name__=="__main__":
    main()
