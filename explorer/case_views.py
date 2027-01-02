"""Study-only views of clinical labels and selected human case comparisons."""

from collections import Counter, defaultdict
import json
from pathlib import Path
from hashlib import sha256

# These are the stored clinical classifications, not outcomes inferred from notes.
CLINICAL = {
    "afp_declared_all_causes": "Acute flaccid paralysis, all causes",
    "afp_confirmed_polio": "Confirmed polio",
    "afp_compatible": "Polio-compatible paralysis",
    "combined_clinical": "Clinical polio, forms combined",
    "paralytic_all": "Paralytic polio",
    "spinal": "Spinal",
    "bulbar_or_bulbospinal": "Bulbar or bulbospinal",
    "cranial_facial": "Cranial or facial",
    "nonparalytic_meningitis": "Nonparalytic meningitis",
    "residual_paralysis_60d": "Residual paralysis at 60 days",
    "tentative_mild_signs": "Possible mild signs",
    "minor_illness": "Minor illness",
    "fatal": "Fatal",
    "other_clinical_diagnosis": "Other reported diagnosis",
    "unaffected_control": "Unaffected comparator",
}
REGISTER = Path(__file__).with_name("case-contrasts.json")


def record_views(db, studies, slugs, views):
    # Count complete sets of primary records only. Do not turn the uncharted
    # residue of a published age strip into a purported case distribution.
    plotted = {(slug, p["source"]) for slug, study in studies.items()
               for p in study.get("plots", []) if p.get("field") == "age_yr"}
    counts = defaultdict(Counter)
    for eu, source, endpoint, n in db.execute("""
        SELECT evidence_unit_id,source_id,clinical_endpoint,count(*)
        FROM case_line_lists WHERE is_primary_extract='TRUE'
        GROUP BY evidence_unit_id,source_id,clinical_endpoint
        ORDER BY evidence_unit_id,source_id,clinical_endpoint"""):
        slug = slugs[eu]
        if (slug, source) not in plotted:
            counts[slug, source][endpoint] = n
    for (slug, source), labels in counts.items():
        if len(labels) < 2:
            continue
        rows = [[label, labels[k]] for k, label in CLINICAL.items() if k in labels]
        if len(rows) != len(labels):
            raise ValueError(f"Review new case classifications in {source}")
        if "other_clinical_diagnosis" in labels:
            names = [r[0] for r in db.execute("""
                SELECT DISTINCT json_extract(extra_json, '$.clinical_diagnosis_raw') FROM case_line_lists
                WHERE source_id=? AND evidence_unit_id=? AND is_primary_extract='TRUE'
                AND clinical_endpoint='other_clinical_diagnosis' ORDER BY 1""", (source, studies[slug]["eu"]))]
            rows = [[", ".join(names) if label == CLINICAL["other_clinical_diagnosis"] else label, n]
                    for label, n in rows]
        views[slug].append(dict(
            id="records-" + source, source=source, kind="records", rows=rows,
            title=f"Clinical labels in {labels.total()} individual records",
            note="One dot per primary record. Labels describe the entries, not the frequency of illness in the population.",
        ))


def contrast_inputs(db, spec):
    """Check each table-specific binding before reading the named columns."""
    keys = spec["keys"]
    rows = {r["exp_id"]: dict(r) for r in db.execute(
        "SELECT * FROM human_cofactors_and_ve WHERE source_id=?", (spec["source"],)
    ) if r["exp_id"] in keys}
    ordered = [rows[k] for k in keys]
    if (len(set(keys)) != len(keys) or len({r["setting_id"] for r in ordered}) != 1
            or any(r["is_primary_extract"] != "TRUE" or r["value_provenance"] != "printed_verbatim"
                   for r in ordered)):
        raise ValueError(f"Incompatible clinical contrasts in {spec['id']}")
    return ordered


def signature(spec, rows):
    return sha256(json.dumps([spec, rows], sort_keys=True).encode()).hexdigest()[:24]


def contrast_rows(spec, records):
    # Different study designs use the four count fields in different ways.
    # Bindings name each field or auxiliary printed cell explicitly.
    width = len(spec["fields"])
    labels = spec["labels"]
    if len(records) != width * len(labels) or len(spec["columns"]) != sum(map(len, spec["fields"])):
        raise ValueError(f"Incorrect dimensions for {spec['id']}")
    result = []
    for i, label in enumerate(labels):
        values = []
        for j, fields in enumerate(spec["fields"]):
            record = records[i * width + j]
            extra = json.loads(record["extra_json"])
            for field in fields:
                value = record[field] if field in record else extra[field]
                if (value is None or value < 0 or (spec["kind"] == "percent" and value > 100)
                        or (spec["kind"] != "percent" and not float(value).is_integer())):
                    raise ValueError(f"Invalid published value at {record['exp_id']} {field}")
                values.append(value)
        if spec["kind"] == "families" and values[0] > values[1]:
            raise ValueError("Case count exceeds group size")
        result.append([label, *values])
    return result


def compile_views(db, data):
    slugs = {study["eu"]: key for key, study in data["studies"].items()}
    views = defaultdict(list)
    seen = set()
    for binding in json.loads(REGISTER.read_text()):
        check = binding.pop("check")
        rows = contrast_inputs(db, binding)
        if signature(binding, rows) != check or seen.intersection(binding["keys"]):
            raise ValueError(f"Recheck clinical contrasts at {binding['id']}")
        seen.update(binding["keys"])
        slug = slugs[rows[0]["evidence_unit_id"]]
        view = {k: v for k, v in binding.items() if k not in ("keys", "fields", "labels")}
        view["rows"] = contrast_rows(binding, rows)
        views[slug].append(view)
    record_views(db, data["studies"], slugs, views)
    data["caseViews"] = dict(views)
