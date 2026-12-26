# Evidence Test Workbench

**A requirement changed. Which tests need another look?** Generate test drafts with source excerpts and stable IDs, compare revisions and keep unanswered questions visible.

[中文](README.zh-CN.md) · [Sample cases](docs/example-output.md) · [Case design skill](skills/evidence-case-design/SKILL.md) · [Run reviewed cases](https://github.com/FLXOHVE/case-to-automation) · [CI](https://github.com/FLXOHVE/evidence-test-workbench/actions)

## Try it offline

**[Download the Python wheel](https://github.com/FLXOHVE/evidence-test-workbench/releases/download/v0.2.0/evidence_test_workbench-0.2.0-py3-none-any.whl)** · [Case design skill](https://github.com/FLXOHVE/evidence-test-workbench/releases/download/v0.2.0/evidence-case-design.zip) · [Installation and checksums](https://github.com/FLXOHVE/evidence-test-workbench/releases/tag/v0.2.0)

With Python 3.10 or later, run this from a source checkout or after installing the wheel. The source checkout needs no package installation. No account or API key is required.

```sh
python -m evidence_test_workbench demo --output demo-output
```

Open **`demo-output/review.html`** and expand **Source evidence** under any case. The [sample requirements](evidence_test_workbench/data/requirements.md) yield four drafts. The request to synchronize archived tasks stays unresolved because R5 supplies no rule for it.

![Offline review showing a deferred rule and the original source excerpts behind the All filter](docs/review.png)

## Change one rule without changing the case ID

The product owner now wants archived tasks to show a **Restorable** badge. The [fictional amendment](examples/revise_archive.py) changes R3 and the expected observation. After the first demo, run these commands.

```sh
python examples/revise_archive.py
python -m evidence_test_workbench compile build/revised.json --output build/after
python -m evidence_test_workbench compare demo-output/handoff.json build/after/handoff.json --output build/changes
```

Open **`build/changes/changes.html`**. One of four cases needs review. Its ID stayed the same. A test that only checks list membership would miss the new badge. [Comparison rules](docs/design.md)

![The same archive case before and after adding a required badge](docs/changes.png)

## Try to break the example

1. Copy `demo-output/contract.json` and change the filter claim's `semantic_status` from `confirmed` to `proposal`.
2. Save the edited copy as `changed.json` and run the command below.
3. Inspect `build/revised/review.html`. The three filter variants disappear from the draft list. The unrelated archive draft stays visible, together with the gaps.

```sh
python -m evidence_test_workbench compile changed.json --output build/revised
```

Use a fresh output directory each time to keep previous results intact. [Contract example](evidence_test_workbench/data/task-list.contract.json) · [Design and limitations](docs/design.md)

## Take one case all the way to a failing assertion

R3 requires an archived task to **disappear from the default list and remain in the archive**. The compiler keeps both observations in `TASK-e62daab2a5e6f8a8`. The companion example deliberately breaks only the first observation.

With [Case to Automation](https://github.com/FLXOHVE/case-to-automation) cloned alongside this repository, run the following from here after the demo.

```sh
python ../case-to-automation/tools/demo.py --handoff demo-output/handoff.json --output build/proof
```

Open `build/proof/report.html`. Follow the case ID into the failed native test, its XML and its log. The companion ships a reviewed mapping for the unchanged synthetic example. Changing the expected result invalidates that mapping, even if the case ID stays the same.

| Output | What you can inspect |
|---|---|
| `review.html` and `cases.md` | Steps, expected results, evidence and unresolved work |
| `handoff.json` | Versioned draft for review, with referenced claims, scope and case IDs |
| `cases.json` and `summary.json` | Full expansion, generation issues and counts |
| `contract.json` | Input used to reproduce the drafts |

## Bring your own requirements

A human or an agent using the [portable skill](skills/evidence-case-design/SKILL.md) interprets the source material. The skill can produce a Markdown review independently. The Python compiler takes an **explicit structured contract** and expands it offline. It never calls an LLM, approves requirements or executes product tests. Source truth, expected behavior and completeness still require review.

```sh
python -m unittest discover -s tests -v
python tools/package_skill.py --output dist/evidence-case-design.zip
```

Found a missing boundary? Submit a minimal fictional contract with the expected case or gap and the actual output. Keep private requirements out of public issues.

[MIT license](LICENSE) · [Publication scope](docs/publication.md) · [Source provenance](SOURCE_PROVENANCE.json)
