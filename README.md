# LeetCode Tracker

A small terminal tool that copies a local LeetCode solution into a GitHub-backed solutions repository, writes metadata, commits the change, and pushes it.

## Workflow

### 1. Authenticate with GitHub

Install and authenticate the GitHub CLI, then make sure you can push to the target repository:

```bash
gh auth login
```

The target repository should already exist locally and have an `origin` remote configured.

### 2. Create and activate the virtual environment

From this project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

The editable install registers the `leetcode` command in the virtual environment.

### 3. Configure the tracker

Run `init` once, pointing it at your local solutions repository:

```bash
leetcode init --repository ~/Code/leetcode-solutions
```

Optional settings:

```bash
leetcode init \
  --repository ~/Code/leetcode-solutions \
  --solutions-directory solutions \
  --branch main
```

Configuration is saved to `~/.config/leetcode-tracker/config.json`.

### 4. Solve a problem locally

Reuse one local file for each problem, for example:

```python
class Solution:
    def twoSum(self, nums, target):
        seen = {}
        for index, value in enumerate(nums):
            complement = target - value
            if complement in seen:
                return [seen[complement], index]
            seen[value] = index
```

### 5. Preview the generated change

Before changing the repository, run:

```bash
leetcode add 1 --file solution.py --dry-run
```

This looks up the problem, detects the language from the extension, and prints the target path and metadata without writing, committing, or pushing anything.

### 6. Publish the solution

```bash
leetcode add 1 --file solution.py
```

The command will:

1. Look up the title, slug, and difficulty.
2. Copy the current contents of `solution.py` into the configured repository.
3. Generate `metadata.json`.
4. Commit the files.
5. Push the commit to the configured branch.

Optional LeetCode performance information can be included:

```bash
leetcode add 1 \
  --file solution.py \
  --runtime "120 ms" \
  --memory "18.4 MB"
```

The source file is copied, so the tracker does not depend on it after the command finishes.

## Output structure

For example, problem 1 in Python produces:

```text
leetcode-solutions/
└── easy/
    └── 0001-two-sum/
        ├── solution.py
        └── metadata.json
```

Adding the same problem in another language preserves the existing solution:

```text
0001-two-sum/
├── solution.py
├── solution.cpp
└── metadata.json
```

Supported extensions include `.py`, `.cpp`, `.java`, `.js`, `.ts`, `.go`, `.rs`, `.rb`, `.swift`, and `.kt`.

## Updates and duplicate handling

- A new problem creates a new directory.
- Re-adding a problem in the same language updates its solution and metadata.
- Re-adding unchanged contents and metadata does nothing and creates no commit.
- Adding a different language adds another language-specific solution file.

## Running tests

With the virtual environment active:

```bash
pytest
```

Or without activating it:

```bash
.venv/bin/python -m pytest
```
