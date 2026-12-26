# Design and boundaries

## Why a compiler

Natural-language interpretation and deterministic expansion have different failure modes. An upstream author identifies source claims, observable behaviors, preparations, and explicit variants. This package expands that contract and preserves the unresolved work.

The compiler can check structural consistency. It cannot establish that a cited claim is true, that a quotation is the right interpretation, or that the selected scenarios cover every important product risk. Those are review responsibilities.

## Data flow

1. The contract identifies its module and case namespace.
2. Source claims describe the evidence supporting expected behavior.
3. Coverage obligations identify what the design needs to check.
4. Recipes reference behavior paths and preparations; explicit variants bind their parameters.
5. The compiler emits draft cases, scoped model data, tasks, and deferred obligations.
6. The CLI exports Markdown, JSON and a local HTML review without invoking a test runner or external system.

## Identity and change

Case identity is based on namespace, recipe ID, and variant ID. It is intentionally independent of presentation titles. Stable identity helps downstream tools relate revisions; it does not justify carrying a previous execution result across a behavior change. That execution-history policy belongs to the full workbench and is outside this package.

## Honest result handling

### What a revision affects

The v1 draft in `handoff.json` retains the target, phase, cases, referenced claims (including exact-text references), deferred obligations, open questions, scope gaps and generation issues. It excludes run times and approval flags. The companion project reviews and binds this entire content separately.

The `compare` command joins two v1 exports by case ID. It flags changed fields and edits to referenced claims, including claims shared by several cases. A new ID counts as an addition and the displaced one as a removal. A different target or phase flags every retained case. Scope changes appear separately even if no case text changed. `impact.json` records the exact IDs. The HTML highlights steps and source excerpts. Compare the original files for details of other fields.

The comparison uses structured equality. Wording, order and evidence edits can trigger review, while a missing rule in both inputs remains invisible. Whole-draft review covers even changes that leave individual steps intact. An unchanged ID never grants approval or carries an old verdict into a new run.

Missing product behavior must remain a rule gap. Missing preparation or observation methods are implementation gaps. Mandatory prerequisites must not be hidden in a deferred phase. Draft cases are unexecuted, and compilation cannot confer independent approval.

The synthetic example is an installation and contract demonstration. It is not a benchmark for LLM quality, real-world coverage, throughput, or defect discovery.

## Extraction tradeoff

The existing compiler depends on several contract-validation modules. Keeping that dependency closure preserves behavior better than rewriting its rules into a smaller, incompatible example. Some advanced validators are included even though the small demo does not exercise every policy. Integration code and real product datasets remain excluded.

The CLI and presentation layer are new. The provenance manifest records which upstream files were copied and their hashes. An open-source license must be selected by someone authorized to license those files.

## Next useful work

- Add a versioned JSON Schema and concise contract-authoring guide.
- Add a second synthetic example exercising integer boundaries and requirement changes.
- Build an optional model adapter that returns a reviewable contract, with measured hallucination and omission checks.
- Preserve independent human review before any real execution or publication.

These are follow-up ideas, not implemented features of this candidate.
