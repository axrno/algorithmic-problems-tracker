from __future__ import annotations
import argparse
import json
from pathlib import Path
from .core import CONFIG_PATH, add_solution, git, load_config, lookup_problem, save_config

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="leetcode")
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init"); init.add_argument("--repository", required=True); init.add_argument("--solutions-directory", default="leetcode-solutions"); init.add_argument("--branch", default="main")
    add = sub.add_parser("add"); add.add_argument("number", type=int); add.add_argument("--file", required=True); add.add_argument("--runtime"); add.add_argument("--memory"); add.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            repo = str(Path(args.repository).expanduser().resolve())
            save_config({"repository": repo, "branch": args.branch, "solutionsDirectory": args.solutions_directory})
            print(f"Saved configuration to {CONFIG_PATH}"); return 0
        config = load_config(); source = Path(args.file).expanduser().resolve()
        if not source.is_file(): raise ValueError(f"Source file not found: {source}")
        problem = lookup_problem(args.number)
        target, metadata, changed = add_solution(config, problem, source, args.runtime, args.memory, args.dry_run)
        print(json.dumps({"target": str(target), "metadata": metadata, "changed": changed}, indent=2))
        if args.dry_run or not changed: return 0
        repo = Path(config["repository"]); git(repo, "add", str(target), str(target.parent / "metadata.json")); git(repo, "commit", "-m", f"Add LeetCode {problem.number}: {problem.title}"); git(repo, "push", "origin", config["branch"])
        print("Committed and pushed successfully."); return 0
    except (ValueError, RuntimeError) as exc:
        parser.error(str(exc))

if __name__ == "__main__": raise SystemExit(main())
