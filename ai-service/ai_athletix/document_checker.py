"""Advisory duplicate & image quality flagging for human verification officers."""

from pathlib import Path
from typing import Tuple

from PIL import Image


def inspect_document_for_review(
    file_path: Path,
    mime_type: str,
    duplicate_count: int,
) -> Tuple[str, str]:
    """Return ('clear' | 'flagged_for_review', advisory_reason).

    Flags are strictly advisory for human verification officers—never automated fraud accusations.
    """
    reasons = []
    if duplicate_count > 0:
        reasons.append(
            f"Matching SHA-256 checksum found in {duplicate_count} prior upload(s); human officer should confirm uniqueness."
        )

    if mime_type.startswith("image/"):
        try:
            with Image.open(file_path) as img:
                w, h = img.size
                if w < 300 or h < 300:
                    reasons.append(
                        f"Image dimensions ({w}x{h}px) are low resolution; visual clarity check advised."
                    )
        except Exception:
            reasons.append("Could not inspect image dimensions; manual file review advised.")

    if reasons:
        return "flagged_for_review", " ".join(reasons)
    return "clear", ""
