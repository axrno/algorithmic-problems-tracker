from __future__ import annotations

import json
import shutil
import subprocess
import urllib.request
from dataclasses import dataclass
from pathlib import Path

CONFIG_PATH = Path.home() / ".config" / "leetcode-tracker" / "config.json"
EXTENSIONS = {".py": "Python", ".cpp": "C++", ".cc": "C++", ".c": "C", ".java": "Java", ".js": "JavaScript", ".ts": "TypeScript", ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".swift": "Swift", ".kt": "Kotlin"}

@dataclass
class Problem:
    number: int
    slug: str
    title: str
    difficulty: str

def load_config(path: Path = CONFIG_PATH) -> dict:
    if not path.exists():
        raise ValueError("No configuration found. Run `leetcode init` first.")
    return json.loads(path.read_text())

def save_config(config: dict, path: Path = CONFIG_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(config, indent=2) + "\n")

def lookup_problem(number: int, endpoint: str = "https://leetcode.com/graphql") -> Problem:
    query = {"query": "query($titleSlug: String!) { question(titleSlug: $titleSlug) { questionFrontendId title titleSlug difficulty } }", "variables": {"titleSlug": str(number)}}
    # LeetCode's API resolves by slug, so use the problemset query to resolve numeric IDs.
    query["query"] = "query { problemsetQuestionListV2(categorySlug: \"\", limit: 1, skip: %d) { questions { questionFrontendId title titleSlug difficulty } } }" % (number - 1)
    req = urllib.request.Request(endpoint, json.dumps(query).encode(), {"Content-Type": "application/json", "User-Agent": "leetcode-tracker/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.load(response)
        item = data["data"]["problemsetQuestionListV2"]["questions"][0]
        return Problem(number, item["titleSlug"], item["title"], item["difficulty"].title())
    except Exception as exc:
        raise RuntimeError(f"Could not look up LeetCode problem {number}: {exc}") from exc

def git(repo: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=repo, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout.strip()

def add_solution(config: dict, problem: Problem, source: Path, runtime: str | None = None, memory: str | None = None, dry_run: bool = False) -> tuple[Path, dict, bool]:
    language = EXTENSIONS.get(source.suffix.lower())
    if not language:
        raise ValueError(f"Unsupported file extension: {source.suffix}")
    repo = Path(config["repository"]).expanduser().resolve()
    target_dir = repo / config.get("solutionsDirectory", "leetcode-solutions") / problem.difficulty.lower() / f"{problem.number:04d}-{problem.slug}"
    target = target_dir / f"solution{source.suffix.lower()}"
    metadata = {"platform": "leetcode", "problemNumber": problem.number, "slug": problem.slug, "title": problem.title, "difficulty": problem.difficulty, "language": language, "sourceFile": target.name}
    if runtime is not None: metadata["runtime"] = runtime
    if memory is not None: metadata["memory"] = memory
    changed = not target.exists() or target.read_bytes() != source.read_bytes() or not (target_dir / "metadata.json").exists() or json.loads((target_dir / "metadata.json").read_text()) != metadata
    if not dry_run and changed:
        target_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        (target_dir / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    return target, metadata, changed
