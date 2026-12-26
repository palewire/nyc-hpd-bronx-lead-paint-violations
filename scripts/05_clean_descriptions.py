"""Clean the violation description field in the final JSON output.

Every HPD violation description begins with the same boilerplate legal
citation, followed by location-specific text describing the exact surface
and room where the lead-paint hazard was found.  This script:

  1. Splits the boilerplate from the location-specific text at the
     work-practices reference that ends every citation
     (``28 RCNY §11-06(B)(2)``).
  2. Keeps the boilerplate in the existing ``description`` field.
  3. Stores the location-specific text in a new ``specificDescription``
     field, converted from ALL-CAPS to sentence case for readability.

Input/Output:  output/bronx_buildings.json  (updated in place)
"""

import json
import re
from pathlib import Path

# Resolve paths relative to the repository root
script_dir = Path(__file__).parent.parent
output_dir = script_dir / "output"

# Pattern that matches the work-practices reference ending the boilerplate.
# The citation appears in several forms due to mixed casing and occasional
# encoding corruption (``§`` rendered as ``?``), so we match all variants.
_SPLIT_PATTERN = re.compile(r"[§?]11-06\([Bb]\)\(2\)")

# Pattern that matches apartment number references such as "apt c3" or "apt 1b"
# so they can be title-cased after the sentence-case conversion.  The identifier
# is limited to 1-4 alphanumeric characters to avoid matching regular words.
_APT_PATTERN = re.compile(r"\bapt\s+([a-z0-9]{1,4})\b", re.IGNORECASE)


def split_description(text: str) -> tuple[str, str]:
    """Split a violation description into boilerplate and location detail.

    The boilerplate is the legal citation. The location detail is the text
    that follows the work-practices reference.

    Args:
        text: The full violation description.

    Returns:
        A ``(boilerplate, specific)`` tuple. If the marker is absent the
        whole text is returned as the boilerplate and ``specific`` is an
        empty string.

    Examples:
        >>> split_description("no marker here")
        ('no marker here', '')
    """
    match = _SPLIT_PATTERN.search(text)
    if not match:
        return text.strip(), ""
    split_idx = match.end()
    boilerplate = text[:split_idx].strip()
    specific = text[split_idx:].strip()
    return boilerplate, specific


def _titlecase_apt(match: re.Match) -> str:
    """Return an apartment reference in title case (e.g. ``Apt C3``)."""
    return "Apt " + match.group(1).upper()


def to_sentence_case(text: str) -> str:
    """Convert an ALL-CAPS string to sentence case.

    The first character is capitalised and the remainder is lower-cased.

    Apartment number references such as ``APT C3`` or ``APT 1B`` are
    title-cased (``Apt C3``, ``Apt 1B``) rather than fully lower-cased.

    Ordinal suffixes such as ``1st``, ``2nd``, ``3rd``, ``4th`` that are
    already lower-cased in the source data are preserved by this approach.

    Args:
        text: The text to convert.

    Returns:
        The text in sentence case.

    Examples:
        >>> to_sentence_case("APT C3 KITCHEN")
        'Apt C3 kitchen'
    """
    if not text:
        return text
    lowered = text.lower()
    result = lowered[0].upper() + lowered[1:]
    return _APT_PATTERN.sub(_titlecase_apt, result)


# ------------------------------------------------------------------
# Load
# ------------------------------------------------------------------

input_path = output_dir / "bronx_buildings.json"
print(f"Loading {input_path} ...")

with Path(input_path).open() as f:
    buildings = json.load(f)

print(f"  {len(buildings):,} buildings loaded.")

# ------------------------------------------------------------------
# Clean descriptions
# ------------------------------------------------------------------

print("Cleaning violation descriptions ...")

cleaned = 0
unmatched = 0

for building in buildings:
    for violation in building.get("violations", []):
        raw = violation.get("description") or ""
        boilerplate, specific = split_description(raw)
        violation["description"] = boilerplate
        violation["specificDescription"] = to_sentence_case(specific)
        if specific:
            cleaned += 1
        else:
            unmatched += 1

print(f"  {cleaned:,} descriptions split and cleaned.")
if unmatched:
    print(
        f"  Warning: {unmatched:,} descriptions did not contain the expected split marker."
    )

# ------------------------------------------------------------------
# Save
# ------------------------------------------------------------------

with Path(input_path).open("w") as f:
    json.dump(buildings, f, indent=2)

print(f"Saved cleaned data to {input_path}")
