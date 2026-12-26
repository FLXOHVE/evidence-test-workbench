"""Portable draft for independent review. Exclude timestamps and mutable execution state."""
from __future__ import annotations

from html import escape


def references(case):
    """All direct and exact-text references, in first-use order."""
    keys = list(case["claim_ids"])
    for step in case["steps"]:
        keys.extend(step.get("exact_text_claim_ids", []))
    return list(dict.fromkeys(keys))


def handoff(result):
    model = result["model"]
    fields = ("id", "title", "obligation_ids", "claim_ids", "preconditions", "steps")
    cases = [{key: row[key] for key in fields} for row in model["cases"]]
    referenced = {claim for row in cases for claim in references(row)}
    claims = [claim for claim in model["source_claims"] if claim["id"] in referenced]
    return {
        "schema": "evidence-test-workbench/handoff/v1",
        "status": "draft",
        "target": model["target"],
        "phase": result["summary"]["phase"],
        "claims": sorted(claims, key=lambda row: row["id"]),
        "cases": cases,
        "deferred": result["backlog"],
        "gaps": [row for row in model["coverage_obligations"] if row["status"] != "planned"],
        "questions": model["open_questions"],
        "generation_issues": result["tasks"],
    }


def review_page(draft):
    """A local, script-free report. Every requirement and case field is untrusted text."""
    def safe(value):
        return escape(str(value))

    rows = []
    sources = {c["id"]: c for c in draft["claims"]}
    for case in draft["cases"]:
        prep = "".join(f'<p>{safe(p["setup"])} <strong>{safe(p["state"])}</strong></p>'
                       for p in case["preconditions"])
        steps = "".join(f'<li>{safe(s["action"])}<br><b>{safe(s["expected"])}</b></li>'
                        for s in case["steps"])
        links = []
        for key in references(case):
            source = sources.get(key, {})
            detail = source.get("quote") or source.get("statement", "Missing source")
            links.append(f'<p><code>{safe(key)}</code> {safe(detail)}</p>')
        rows.append(f'<article><code>{safe(case["id"])}</code><h2>{safe(case["title"])}</h2>'
                    f'{prep}<ol>{steps}</ol><details><summary>Source evidence ({len(links)})</summary>'
                    f'{"".join(links)}</details></article>')

    pending = []
    for key, title in (("deferred", "Deferred"), ("gaps", "Coverage gap"),
                       ("questions", "Open question"), ("generation_issues", "Generation issue")):
        for row in draft[key]:
            if isinstance(row, dict):
                label = row.get("id", row.get("obligation_id", ""))
                detail = (row.get("reason") or row.get("rationale") or row.get("message")
                          or row.get("question") or row.get("objective") or row)
            else:
                label, detail = "", row
            pending.append(f'<p><b>{title} {safe(label)}</b> {safe(detail)}</p>')
    return """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Review · Evidence Test Workbench</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f6f2;color:#182c33;font:16px/1.55 system-ui,sans-serif}
main{width:min(940px,94vw);margin:3rem auto;overflow-wrap:anywhere}header{border-top:5px solid #086861}
h1{font-size:clamp(30px,5vw,46px);line-height:1.12;letter-spacing:-.04em;margin:.5em 0}
h2{margin:6px 0 14px;line-height:1.25;font-size:22px}code,summary,b{color:#086861}
code{font-size:14px}aside,article{padding:22px 26px;margin:16px 0;border:1px solid #d4dedc;border-radius:12px;background:white}
aside{background:#fff4df;border-color:#f4dbab}aside b{color:#8c4604}aside p{margin:4px 0}
details{border-top:1px solid #dfebe9;padding-top:10px}summary{cursor:pointer;font-weight:600}
li{margin-bottom:8px}li,p{white-space:pre-wrap}footer{color:#495960}
</style><main><header><p>Evidence Test Workbench / """ + safe(draft["phase"]) + f"""</p>
<h1>{len(rows)} draft cases to review</h1>
<p>Unapproved · No tests executed · Source claims supplied by the author</p></header>
{('<aside>' + ''.join(pending) + '</aside>') if pending else ''}
{''.join(rows)}<footer>Review the steps and evidence before binding handoff.json to native tests.
Unresolved items remain outside the execution result.</footer></main></html>"""
