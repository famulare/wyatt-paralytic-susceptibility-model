"""Study display decisions for the clinical supplement, independent of comparison eligibility."""

import math


def classify(r):
    """Return (draw study plot, reason) without altering the recorded observation."""
    values = r["values"]
    if not values:
        return False, "Clinical context without a numeric observation"
    if len(values) == 1:
        return False, "One value without a within-series contrast"
    if r.get("readoutReason"):
        return False, r["readoutReason"]
    if not r["unit"] or any(not math.isfinite(float(v)) for _, v in values):
        raise ValueError(f"{r['id']}: check units and values")
    labels = {label.strip().casefold() for label, _ in values}
    if len(labels) != len(values):
        raise ValueError(f"{r['id']}: indistinguishable category labels")
    if any("subtotal (printed" in label and "prose" in label for label in labels):
        return False, "Conflicting dates in heading and prose may nest one period inside another"
    if labels & {"all", "overall", "total", "combined"}:
        return False, "Aggregate and subset would share a category axis"
    if r["unit"].casefold() in {"p-value", "p value"}:
        return False, "Reported significance tests are ancillary to the measured outcomes"
    if "sign in label" in r["title"]:
        for label, value in values:
            suffix = label.split()[-1]
            if (suffix not in {"positive", "negative", "zero"} or float(value) < 0
                    or (suffix == "zero") != (float(value) == 0)):
                raise ValueError(f"{r['id']}: ambiguous signed magnitude")
        return True, "Signed differences using explicit direction labels"
    if r["unit"].startswith("reciprocal "):
        if any(float(v) < 0 for _, v in values):
            raise ValueError(f"{r['id']}: negative reciprocal titer")
        if not any(float(v) for _, v in values):
            return False, "All titers recorded as zero, no positive values on log2 scale"
        return True, "Log2 titer with printed zeros shown separately"
    return True, "Labeled observations in the same reported unit"
