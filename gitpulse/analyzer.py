"""Git repository analyzer -- extracts metrics from local repos."""

import subprocess
import os
import click
from datetime import datetime, timedelta
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Any


class RepoAnalyzer:
    """Analyzes a git repository and extracts metrics."""

    LANGUAGE_MAP = {
        ".py": "Python",
        ".js": "JavaScript",
        ".ts": "TypeScript",
        ".java": "Java",
        ".go": "Go",
        ".rs": "Rust",
        ".cpp": "C++",
        ".c": "C",
        ".rb": "Ruby",
        ".php": "PHP",
        ".swift": "Swift",
        ".kt": "Kotlin",
        ".cs": "C#",
        ".html": "HTML",
        ".css": "CSS",
        ".scss": "SCSS",
        ".vue": "Vue",
        ".jsx": "JSX",
        ".tsx": "TSX",
        ".sh": "Shell",
        ".yml": "YAML",
        ".yaml": "YAML",
        ".json": "JSON",
        ".md": "Markdown",
        ".sql": "SQL",
        ".r": "R",
        ".dart": "Dart",
    }

    SKIP_DIRS = {
        ".git",
        "node_modules",
        "venv",
        ".venv",
        "__pycache__",
        "dist",
        "build",
        ".tox",
        ".mypy_cache",
        ".pytest_cache",
        "env",
        ".eggs",
        "*.egg-info",
    }

    def __init__(self, path: str, days: int = 30, branch: Optional[str] = None):
        self.path = path
        self.days = days
        self.branch = branch
        self._validate_repo()

    def _validate_repo(self):
        """Ensure the path points to a valid git repository."""
        if not os.path.isdir(os.path.join(self.path, ".git")):
            raise click.ClickException(
                f"Not a git repository: {self.path}\n"
                "Please run this command inside a git repository or pass a valid path."
            )

    def _git(self, *args: str) -> str:
        """Run a git command and return its stdout."""
        cmd = ["git", "-C", self.path] + list(args)
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=30
            )
            return result.stdout.strip()
        except subprocess.TimeoutExpired:
            return ""
        except FileNotFoundError:
            raise click.ClickException(
                "Git is not installed or not found in PATH."
            )

    def _parse_commits(self, since: str, branch_arg: List[str]) -> List[Dict]:
        """Parse the git log into structured commit data."""
        log_format = "%H|%an|%ae|%at|%s"
        log_output = self._git(
            "log",
            f"--since={since}",
            f"--format={log_format}",
            *branch_arg,
        )

        commits = []
        for line in log_output.split("\n"):
            if not line.strip():
                continue
            parts = line.split("|", 4)
            if len(parts) < 5:
                continue
            hash_, author, email, timestamp, message = parts
            try:
                dt = datetime.fromtimestamp(int(timestamp))
            except (ValueError, OSError):
                continue
            commits.append(
                {
                    "hash": hash_[:8],
                    "author": author,
                    "email": email,
                    "date": dt,
                    "message": message,
                }
            )
        return commits

    def _parse_stats(self, since: str, branch_arg: List[str]) -> tuple:
        """Parse insertions and deletions from git log --shortstat."""
        total_insertions = 0
        total_deletions = 0
        stat_output = self._git(
            "log",
            f"--since={since}",
            "--shortstat",
            "--format=",
            *branch_arg,
        )
        for line in stat_output.split("\n"):
            if "insertion" in line or "deletion" in line:
                parts = line.split(",")
                for part in parts:
                    part = part.strip()
                    if "insertion" in part:
                        try:
                            total_insertions += int(part.split()[0])
                        except (ValueError, IndexError):
                            pass
                    elif "deletion" in part:
                        try:
                            total_deletions += int(part.split()[0])
                        except (ValueError, IndexError):
                            pass
        return total_insertions, total_deletions

    def analyze(self) -> Dict[str, Any]:
        """Run full analysis on the repository."""
        since = (datetime.now() - timedelta(days=self.days)).strftime("%Y-%m-%d")
        branch_arg = [self.branch] if self.branch else []

        # Parse commits
        commits = self._parse_commits(since, branch_arg)

        # Aggregate metrics
        authors: Counter = Counter()
        daily_commits: Dict[str, int] = defaultdict(int)
        hourly_commits: Dict[int, int] = defaultdict(int)

        for commit in commits:
            authors[commit["author"]] += 1
            daily_commits[commit["date"].strftime("%Y-%m-%d")] += 1
            hourly_commits[commit["date"].hour] += 1

        # Insertions / deletions
        total_insertions, total_deletions = self._parse_stats(since, branch_arg)

        # Branch info
        branches_output = self._git("branch", "-a")
        branches = [b for b in branches_output.split("\n") if b.strip()]
        current_branch = ""
        for b in branches:
            if b.startswith("*"):
                current_branch = b[2:].strip()
                break

        # Tags
        tags_output = self._git("tag", "--sort=-creatordate")
        tags = [t for t in tags_output.split("\n") if t.strip()]

        return {
            "path": self.path,
            "branch": current_branch,
            "days": self.days,
            "total_commits": len(commits),
            "total_authors": len(authors),
            "total_insertions": total_insertions,
            "total_deletions": total_deletions,
            "commits": commits[:50],
            "authors": dict(authors.most_common(20)),
            "daily_commits": dict(daily_commits),
            "hourly_commits": dict(hourly_commits),
            "branches": len(branches),
            "tags": tags[:10],
            "recent_tags": tags[:5],
        }

    def get_languages(self) -> Dict[str, int]:
        """Get language breakdown by file count."""
        languages: Counter = Counter()
        for root, dirs, files in os.walk(self.path):
            # Skip hidden directories and common non-source dirs
            dirs[:] = [
                d
                for d in dirs
                if not d.startswith(".") and d not in self.SKIP_DIRS
            ]
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in self.LANGUAGE_MAP:
                    languages[self.LANGUAGE_MAP[ext]] += 1
        return dict(languages.most_common(15))
