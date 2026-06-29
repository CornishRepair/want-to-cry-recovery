# Donor Header Library

This folder holds **donor headers** — the first 4096 bytes of clean photos, one
per camera model. The recovery `graft` method uses these to repair encrypted
photos from the same camera.

## What a donor header is (and isn't)

- It is **exactly 4096 bytes**: the camera's JPEG header — quantization tables,
  Huffman tables, and EXIF camera info.
- The embedded **thumbnail preview and GPS location are scrubbed** (zeroed).
- It contains **no actual photograph** and **no location data**. It's safe to share.

## Naming convention

```
<CameraModel>_<Width>x<Height>_<n>.hdr
e.g.  NIKON_D3400_6000x4000_000.hdr
      Canon_EOS_700D_5184x3456_001.hdr
```

## Using these donors

Point the recovery tool at this folder:
```
python tools/recover.py <encrypted> <output> --donors donors/
```
The tool tries each donor and keeps whichever produces a clean image, so it's fine
to have many cameras here — each file finds its match.

## Contributing donors

If you have clean photos from a camera not yet covered:
```
python tools/make_donors.py <your_clean_photos> donors/
```
This creates privacy-safe `.hdr` files. Please contribute them via pull request —
each new camera model helps the next victim recover more photos.

**Tip:** even a single photo per camera model is enough. One `NIKON_D3400` header
can recover thousands of D3400 photos.
