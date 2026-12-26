"""Write a second synthetic contract. Only the archive rule and its outcome change."""
import argparse
import json
from pathlib import Path


def revise(data):
    claim = next(c for c in data["model"]["source_claims"] if c["id"] == "CL-ARCHIVE")
    claim.update(source_id="synthetic:archive-amendment",
                 quote='R3. Archiving removes a completed task from the default list and shows it in the archive with a "Restorable" badge.',
                 statement="Archiving a completed task also makes the restore option visible as a badge.")
    step = next(b for b in data["model"]["behaviors"] if b["id"] == "B-ARCHIVE")
    step["outcomes"] = ['Task A is absent from the default list and appears in the archive with a "Restorable" badge.']
    return data


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, default=Path("build/revised.json"))
    args = cli.parse_args()
    path = Path(__file__).resolve().parents[1] / "evidence_test_workbench/data/task-list.contract.json"
    example = revise(json.loads(path.read_text(encoding="utf-8")))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        with args.output.open("x", encoding="utf-8") as out:
            json.dump(example, out, indent=2, ensure_ascii=False)
            out.write("\n")
    except OSError as error:
        cli.exit(2, f"Cannot write the new example: {error}\n")
    print(args.output)
