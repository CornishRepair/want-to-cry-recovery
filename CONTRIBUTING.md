# Contributing

The most valuable contribution is **donor headers** for camera models not yet
covered. These let other victims recover photos from their camera.

## Adding donor headers

1. Find clean (unencrypted) photos from your camera.
2. Run: `python tools/make_donors.py <your_clean_photos> donors/`
3. This creates privacy-safe `.hdr` files (4KB, thumbnail + GPS scrubbed - no
   actual image, no location).
4. Open a pull request adding the new `.hdr` files in `donors/`.

Even one photo per camera model helps. Please only contribute headers from photos
you own.

## Code contributions

Improvements to recovery methods, support for more file types (videos, documents),
and better camera identification are all welcome. Keep the tool dependency-light
(Python + Pillow only) so non-technical victims can run it easily.

## Reporting what worked

If the tool helped (or didn't) for your camera/situation, open an issue describing
the camera model and outcome - it helps us improve coverage.

## Adding device filename patterns

Many phones/cameras are identifiable by their **filename** even when the camera
model was lost to encryption (e.g. `PXL_` = Google Pixel, `20YYMMDD_HHMMSS` =
Samsung Galaxy, `DSC_` = Nikon). These patterns live in `tools/device_patterns.py`.

If you know a pattern not yet listed:
1. Open `tools/device_patterns.py`.
2. Add a line to `DEVICE_PATTERNS`:
   ```python
   (r"^YOURPATTERN_\d+", "Device Name", "what donor to find"),
   ```
3. Test it: `python tools/identify_camera.py <your_encrypted_folder>`
4. Open a pull request.

This is one of the easiest and most useful ways to contribute - filename
conventions are device-specific knowledge that grows with the community.
