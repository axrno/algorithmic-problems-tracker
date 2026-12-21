import json
from pathlib import Path
from leetcode_tracker.core import Problem, add_solution

def test_add_solution_copies_source_and_metadata(tmp_path):
    source = tmp_path / "solution.py"; source.write_text("print('ok')\n")
    target, metadata, changed = add_solution({"repository": str(tmp_path)}, Problem(1, "two-sum", "Two Sum", "Easy"), source, runtime="1 ms")
    assert changed and target.read_text() == source.read_text()
    assert json.loads(target.parent.joinpath("metadata.json").read_text())["runtime"] == "1 ms"

def test_dry_run_does_not_write(tmp_path):
    source = tmp_path / "solution.js"; source.write_text("return 1")
    target, _, changed = add_solution({"repository": str(tmp_path)}, Problem(20, "valid-parentheses", "Valid Parentheses", "Easy"), source, dry_run=True)
    assert changed and not target.exists()
