#!/usr/bin/env python3
"""
device_patterns.py -- Community-editable database of filename patterns -> devices.
================================================================================
Many phones and cameras can be identified by their FILENAME alone, even when the
camera model in the metadata was lost to encryption. This file maps filename
patterns to device names and the donor type you need.

>>> ADD YOUR OWN! <<<
If you know a filename pattern for a device not listed here, add a line to the
DEVICE_PATTERNS list below and share it back (pull request) so it helps others.

Each entry is:
    (regex_pattern, "Device name", "donor hint")

- regex_pattern : a Python regular expression matched against the FILENAME
                  (case-insensitive). Use raw strings r"...".
- Device name   : human-readable device/camera.
- donor hint    : what kind of donor to find (camera model for a sample JPEG,
                  or note that it's a phone needing a same-model donor).
"""
import re

DEVICE_PATTERNS = [
    # --- Google Pixel phones ---
    (r"^PXL_\d{8}_\d{9}",            "Google Pixel",        "another Pixel photo (same model ideally)"),
    (r"^PXL_\d{8}_\d+\.MP",          "Google Pixel (Motion Photo)", "a Pixel .MP.jpg"),

    # --- Samsung Galaxy phones ---
    (r"^\d{8}_\d{6}\.jpg",           "Samsung Galaxy",      "another Samsung Galaxy photo"),
    (r"^\d{8}_\d{6}_\d+\.jpg",       "Samsung Galaxy (burst/edit)", "another Samsung Galaxy photo"),

    # --- Apple iPhone ---
    (r"^IMG_\d{4}\.(jpg|heic)",      "Apple iPhone / generic", "an iPhone photo of the same model"),
    (r"^IMG_E\d{4}",                 "Apple iPhone (edited)", "an iPhone photo"),

    # --- WhatsApp (heavily compressed - often hard) ---
    (r"^IMG-\d{8}-WA\d+",            "WhatsApp image",      "often unrecoverable (heavily recompressed)"),
    (r"^VID-\d{8}-WA\d+",            "WhatsApp video",      "often unrecoverable"),

    # --- Nikon DSLR ---
    (r"^DSC_\d{4}\.jpg",             "Nikon DSLR",          "a sample JPEG from the same Nikon model"),

    # --- Sony ---
    (r"^DSC\d{5}\.jpg",              "Sony camera",         "a sample JPEG from the same Sony model"),

    # --- Canon ---
    (r"^IMG_\d{4}\.jpg",             "Canon / generic",     "a sample JPEG from the same Canon model"),
    (r"^_MG_\d{4}",                  "Canon EOS",           "a Canon EOS sample JPEG"),

    # --- Olympus ---
    (r"^P\d{7}\.jpg",                "Olympus camera",      "an Olympus sample JPEG"),

    # --- Panasonic Lumix ---
    (r"^P\d{7}\.jpg",                "Panasonic Lumix",     "a Lumix sample JPEG"),

    # --- Windows Phone / Lumia ---
    (r"^WP_\d{8}",                   "Windows Phone / Lumia", "a Windows Phone photo"),

    # --- GoPro ---
    (r"^GOPR\d+",                    "GoPro",               "a GoPro photo of the same model"),
    (r"^G\d{7}",                     "GoPro (burst)",       "a GoPro photo"),

    # --- Screenshots (usually recoverable via landing) ---
    (r"^Screenshot_\d{8}",           "Android screenshot",  "often lands without a donor"),

    # >>> ADD MORE PATTERNS HERE <<<
    # Example:
    # (r"^MYPHONE_\d+", "My Phone Brand", "a sample from my phone brand"),
]

def identify_by_filename(filename):
    """Return (device, donor_hint) if the filename matches a known pattern, else None."""
    for pat, device, hint in DEVICE_PATTERNS:
        if re.match(pat, filename, re.IGNORECASE):
            return device, hint
    return None
