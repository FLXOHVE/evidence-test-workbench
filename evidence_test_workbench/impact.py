"""Compare explicit v1 draft exports. This does not infer semantic equivalence."""
from html import escape
import json
from pathlib import Path

from .handoff import references

SCOPE = ("deferred", "questions", "gaps", "generation_issues")


def _index(rows, kind):
    if not isinstance(rows, list):
        raise ValueError(f"Expected a list of {kind} entries")
    result = {}
    for entry in rows:
        key = entry.get("id") if isinstance(entry, dict) else None
        if not isinstance(key, str) or not key.strip() or key in result:
            raise ValueError(f"Invalid or duplicate {kind} ID")
        result[key] = entry
    return result


def _read(draft):
    if draft.get("schema") != "evidence-test-workbench/handoff/v1" or draft.get("status") != "draft":
        raise ValueError("Compare accepts v1 handoff drafts only")
    if not isinstance(draft.get("target"), dict) or draft.get("phase") not in {"core", "coupling"}:
        raise ValueError("Draft missing target or phase")
    if any(not isinstance(draft.get(key), list) for key in SCOPE):
        raise ValueError("Incomplete deferred scope or coverage information")
    cases = _index(draft["cases"], "case")
    claims = _index(draft["claims"], "claim")
    for case in cases.values():
        if not isinstance(case.get("title"), str) or not isinstance(case.get("claim_ids"), list):
            raise ValueError("Case missing title or claim list")
        if not isinstance(case.get("steps"), list) or not case["steps"]:
            raise ValueError("Expected case steps")
        for step in case["steps"]:
            if (not all(isinstance(step.get(k), str) for k in ("action", "expected"))
                    or not isinstance(step.get("exact_text_claim_ids", []), list)):
                raise ValueError("Incomplete case step")
        if not all(key in claims for key in references(case)):
            raise ValueError(f"Unresolved source reference for {case['id']}")
    return cases, claims


def compare(before, after):
    old, a = _read(before)
    new, b = _read(after)
    context = [key for key in ("target", "phase") if before[key] != after[key]]
    scope = [key for key in SCOPE if before[key] != after[key]]
    changed, unchanged = [], []
    for key in sorted(old.keys() & new.keys()):
        left, right = old[key], new[key]
        refs = set(references(left)) | set(references(right))
        claims = [item for item in sorted(refs) if a.get(item) != b.get(item)]
        fields = [field for field in sorted(left.keys() | right.keys())
                  if field not in left or field not in right or left[field] != right[field]]
        if context or fields or claims:
            changed.append({"id": key, "fields": fields, "changed_claims": claims})
        else:
            unchanged.append(key)
    added = sorted(new.keys() - old.keys())
    removed = sorted(old.keys() - new.keys())
    return {"schema": "evidence-test-workbench/impact/v1",
            "counts": {"added": len(added), "removed": len(removed), "changed": len(changed),
                       "unchanged": len(unchanged)},
            "context_changes": context, "scope_changes": scope, "added": added, "removed": removed,
            "changed": changed, "unchanged": unchanged, "handoff_changed": before != after}


def page(result, before, after):
    old, a = _read(before)
    new, b = _read(after)

    def proof(case, sources, changed):
        if not case:
            return "<p>Case absent in this draft</p>"
        steps = "".join(f'<li>{escape(s["action"])}<br><b>{escape(s["expected"])}</b></li>'
                        for s in case["steps"])
        quotes = []
        for key in changed:
            claim = sources.get(key)
            if claim:
                quote = claim.get("quote") or claim.get("statement") or ""
                quotes.append(f'<p><code>{escape(key)}</code> {escape(str(quote))}</p>')
        return f'<h3>{escape(case["title"])}</h3><ol>{steps}</ol>{"".join(quotes)}'

    rows = []

    def row(key, label, changed):
        rows.append(f'<article><h2>{escape(key)}</h2><p class="why">{escape(label)}</p>'
                    f'<div class="pair"><section><small>BEFORE</small>{proof(old.get(key), a, changed)}</section>'
                    f'<section><small>AFTER</small>{proof(new.get(key), b, changed)}</section></div></article>')

    for case in result["changed"]:
        reasons = result["context_changes"] + case["fields"] + case["changed_claims"]
        row(case["id"], "Review changes to " + ", ".join(reasons), case["changed_claims"])
    for key in result["added"]:
        row(key, "Added case", references(new[key]))
    for key in result["removed"]:
        row(key, "Removed case", references(old[key]))

    summary = " · ".join(f"{number} {label}" for label, number in result["counts"].items())
    scope = result["scope_changes"] + result["context_changes"]
    warning = ("<p>Review scope separately · " + escape(", ".join(scope)) + "</p>") if scope else ""
    same = "".join(f"<li>{escape(key)}</li>" for key in result["unchanged"])
    note = ("The draft changed. Recheck the downstream mapping before running tests."
            if result["handoff_changed"] else "The two draft exports match.")
    return """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Case changes · Evidence Test Workbench</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f6f2;color:#182c33;font:16px/1.5 system-ui,sans-serif}
main{max-width:1020px;width:93vw;margin:2rem auto;overflow-wrap:anywhere;border-top:5px solid #086861}
article,details{background:white;margin:16px 0;padding:20px;border-radius:12px;border:1px solid #d4dedc}
h1{font-size:clamp(26px,5vw,42px);letter-spacing:-.04em;line-height:1.1;margin:16px 0}
h2,h3{font-size:18px;margin:5px 0}h2,small,summary{color:#086861}small{font-weight:700;letter-spacing:.1em}
summary{cursor:pointer}p{margin:8px 0 14px}.why{color:#984911}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}.pair section{min-width:0;padding:15px;border-radius:8px;background:#f4f5f4}
.pair section+section{background:#ebf6ef}li{margin-bottom:10px}ol{padding-left:20px}
@media(max-width:700px){.pair{display:block}.pair section{margin:8px 0}}
</style>""" + f"""<main><p>Evidence Test Workbench / Comparison</p><h1>Which cases need review?</h1>
<strong>{summary}</strong><p>{note}</p>{warning}{''.join(rows)}
<details><summary>Cases with unchanged content and referenced claims ({len(result['unchanged'])})</summary><ul>{same}</ul></details>
<p>Draft comparison only. This does not approve cases or verify behavior. <a href="impact.json">Full diff summary</a></p>
</main></html>"""


def compare_files(before: Path, after: Path, output: Path):
    original, revised = [json.loads(path.read_text(encoding="utf-8-sig")) for path in (before, after)]
    impact = compare(original, revised)
    html = page(impact, original, revised)
    output.mkdir(parents=True, exist_ok=False)
    (output / "impact.json").write_text(json.dumps(impact, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    (output / "changes.html").write_text(html, encoding="utf-8")
    return impact["counts"]
