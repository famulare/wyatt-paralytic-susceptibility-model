"""Print proposed input fingerprints for review. Never update the lock during a build."""

import csv
import json

import measurement_semantics as ms


def main():
    spec = ms.read_json(ms.SCHEMA / "atlas_schema.json")
    tables = {}
    for table in (ms.CLIN, ms.SERO):
        path = ms.SCHEMA.parent / "data" / (table + ".csv")
        with path.open(encoding="utf8", newline="") as f:
            tables[table] = list(csv.DictReader(f))
    rules = ms.load_rules()
    proposed = {}
    for name, rule in rules.items():
        table = rule["table"]
        key = spec["tables"][table]["primary_key"]
        proposed[name] = ms.fingerprint(ms.selected(tables[table], rule, key), key)
    ms.assign(spec, tables, rules, proposed)
    print(json.dumps(proposed, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
