"""The grade of a number, derived from envelope/grades.json and never stated (template v40; dft-14, bundle check B19).

    python src/grade.py <source> <value_kind> [--inputs <grade> ...]

`source` is `<kind>:<locator>`, the kind being where the number comes from (classify-knowledge). The grade is the
table's for that kind and that kind of value. A computed value is no better than its worst input: with --inputs, the
grade printed is the worst of the table's and the inputs' grades. The table is a copy of the builder's, checked equal
to it by the builder's bundle check B19; nothing here changes it.

Prints one JSON object. Ends with a success status when a grade was derived; with status 2 when the table refuses
one (an unregistered kind of source, a kind of value or a grade the table forbids, no row for the pair, an input that
is not a grade); with status 1 when the command was not understood or the table is not here.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(os.path.dirname(HERE), "envelope", "grades.json")


def rank(grade):
    """E1 is the best and a larger number is worse; None for what is not a grade."""
    if isinstance(grade, str) and len(grade) > 1 and grade[0] == "E" and grade[1:].isdigit():
        return int(grade[1:])
    return None


def derive(table, source, value_kind, inputs=()):
    """{grade, rule, ...} or {refused: why}, by the table alone."""
    out = {"source": source, "value_kind": value_kind, "table": "envelope/grades.json"}
    if not isinstance(source, str) or ":" not in source or not source.split(":", 1)[0]:
        return dict(out, refused="the source is not <kind>:<locator>")
    kind = source.split(":", 1)[0]
    if value_kind in (table.get("forbidden_value_kinds") or []):
        return dict(out, refused="the table forbids the kind of value %r: such a number enters nothing" % value_kind)
    rules = [r for r in table.get("rules") or [] if isinstance(r, dict) and not r.get("retired_on")]
    if kind not in {r.get("source_kind") for r in rules}:
        return dict(out, refused="unregistered kind of source %r; the table's rule for it is %s"
                    % (kind, table.get("unregistered_source_kind")))
    row = next((r for r in rules if r.get("source_kind") == kind and value_kind in (r.get("value_kinds") or [])), None)
    if row is None:
        return dict(out, refused="the table has no row for the kind of source %r with the kind of value %r" % (kind, value_kind))
    grade = row.get("grade")
    if grade in (table.get("forbidden_grades") or []):
        return dict(out, refused="the table's row gives %s, a grade it forbids: such a number enters nothing" % grade)
    out["rule"] = {k: row[k] for k in ("source_kind", "value_kinds", "grade", "note") if k in row}
    bad = [g for g in inputs if rank(g) is None]
    if bad:
        return dict(out, refused="input grade(s) %s: not a grade" % ", ".join(map(repr, bad)))
    if any(g in (table.get("forbidden_grades") or []) for g in inputs):
        return dict(out, refused="an input has a grade the table forbids, so the value computed from it enters nothing")
    if inputs:
        out["inputs"] = list(inputs)
        grade = max([grade] + list(inputs), key=rank)
        out["worst_of"] = "the table's %s and the inputs' %s" % (row.get("grade"), ", ".join(inputs))
    out["grade"] = grade
    return out


def main(argv):
    args = list(argv)
    inputs = []
    if "--inputs" in args:
        i = args.index("--inputs")
        inputs, args = args[i + 1:], args[:i]
    if len(args) != 2:
        print(__doc__.strip().splitlines()[2].strip(), file=sys.stderr)
        return 1
    if not os.path.isfile(TABLE):
        print(json.dumps({"refused": "envelope/grades.json is not in this directory"}))
        return 1
    with open(TABLE, encoding="utf-8") as f:
        table = json.load(f)
    r = derive(table, args[0], args[1], inputs)
    print(json.dumps(r, indent=2, ensure_ascii=False))
    return 0 if "grade" in r else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
