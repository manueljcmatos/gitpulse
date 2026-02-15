"""Tests for the GitPulse repository analyzer."""

import os
import subprocess
import tempfile
import shutil
import pytest
from datetime import datetime

from gitpulse.analyzer import RepoAnalyzer


@pytest.fixture
def temp_repo(tmp_path):
    """Create a temporary git repository with some commits."""
    repo_dir = tmp_path / "test-repo"
    repo_dir.mkdir()
    repo = str(repo_dir)

    # Initialize repo
    subprocess.run(["git", "init", repo], capture_output=True, check=True)
    subprocess.run(
        ["git", "-C", repo, "config", "user.email", "test@example.com"],
        capture_output=True,
        check=True,
    )
    subprocess.run(
        ["git", "-C", repo, "config", "user.name", "Test User"],
        capture_output=True,
        check=True,
    )

    # Create some files and commits
    readme = repo_dir / "README.md"
    readme.write_text("# Test Repo\n")
    subprocess.run(["git", "-C", repo, "add", "."], capture_output=True, check=True)
    subprocess.run(
        ["git", "-C", repo, "commit", "-m", "Initial commit"],
        capture_output=True,
        check=True,
    )

    main_py = repo_dir / "main.py"
    main_py.write_text('print("hello world")\n')
    subprocess.run(["git", "-C", repo, "add", "."], capture_output=True, check=True)
    subprocess.run(
        ["git", "-C", repo, "commit", "-m", "Add main.py"],
        capture_output=True,
        check=True,
    )

    utils_py = repo_dir / "utils.py"
    utils_py.write_text("def helper():\n    return 42\n")
    subprocess.run(["git", "-C", repo, "add", "."], capture_output=True, check=True)
    subprocess.run(
        ["git", "-C", repo, "commit", "-m", "Add utils module"],
        capture_output=True,
        check=True,
    )

    return repo


@pytest.fixture
def empty_repo(tmp_path):
    """Create a temporary empty git repository with one commit."""
    repo_dir = tmp_path / "empty-repo"
    repo_dir.mkdir()
    repo = str(repo_dir)

    subprocess.run(["git", "init", repo], capture_output=True, check=True)
    subprocess.run(
        ["git", "-C", repo, "config", "user.email", "test@example.com"],
        capture_output=True,
        check=True,
    )
    subprocess.run(
        ["git", "-C", repo, "config", "user.name", "Test User"],
        capture_output=True,
        check=True,
    )

    gitkeep = repo_dir / ".gitkeep"
    gitkeep.write_text("")
    subprocess.run(["git", "-C", repo, "add", "."], capture_output=True, check=True)
    subprocess.run(
        ["git", "-C", repo, "commit", "-m", "Init"],
        capture_output=True,
        check=True,
    )

    return repo


class TestRepoAnalyzer:
    """Tests for RepoAnalyzer."""

    def test_init_valid_repo(self, temp_repo):
        """Test initialization with a valid git repo."""
        analyzer = RepoAnalyzer(temp_repo)
        assert analyzer.path == temp_repo
        assert analyzer.days == 30

    def test_init_custom_days(self, temp_repo):
        """Test initialization with custom days parameter."""
        analyzer = RepoAnalyzer(temp_repo, days=7)
        assert analyzer.days == 7

    def test_init_invalid_path(self, tmp_path):
        """Test initialization with a non-repo directory raises error."""
        non_repo = str(tmp_path / "not-a-repo")
        os.makedirs(non_repo, exist_ok=True)
        with pytest.raises(Exception):
            RepoAnalyzer(non_repo)

    def test_analyze_returns_expected_keys(self, temp_repo):
        """Test that analyze() returns all expected data keys."""
        analyzer = RepoAnalyzer(temp_repo)
        data = analyzer.analyze()

        expected_keys = [
            "path",
            "branch",
            "days",
            "total_commits",
            "total_authors",
            "total_insertions",
            "total_deletions",
            "commits",
            "authors",
            "daily_commits",
            "hourly_commits",
            "branches",
            "tags",
            "recent_tags",
        ]
        for key in expected_keys:
            assert key in data, f"Missing key: {key}"

    def test_analyze_commit_count(self, temp_repo):
        """Test that the commit count matches the number of commits we made."""
        analyzer = RepoAnalyzer(temp_repo)
        data = analyzer.analyze()
        assert data["total_commits"] == 3

    def test_analyze_author_count(self, temp_repo):
        """Test that there is exactly one author."""
        analyzer = RepoAnalyzer(temp_repo)
        data = analyzer.analyze()
        assert data["total_authors"] == 1

    def test_analyze_authors_dict(self, temp_repo):
        """Test that the authors dict contains our test user."""
        analyzer = RepoAnalyzer(temp_repo)
        data = analyzer.analyze()
        assert "Test User" in data["authors"]
        assert data["authors"]["Test User"] == 3

    def test_analyze_commits_list(self, temp_repo):
        """Test that commits list contains commit objects with expected fields."""
        analyzer = RepoAnalyzer(temp_repo)
        data = analyzer.analyze()
        assert len(data["commits"]) == 3
        commit = data["commits"][0]
        assert "hash" in commit
        assert "author" in commit
        assert "email" in commit
        assert "date" in commit
        assert "message" in commit

    def test_analyze_insertions(self, temp_repo):
        """Test that insertions are tracked."""
        analyzer = RepoAnalyzer(temp_repo)
        data = analyzer.analyze()
        assert data["total_insertions"] > 0

    def test_analyze_daily_commits(self, temp_repo):
        """Test that daily commit aggregation works."""
        analyzer = RepoAnalyzer(temp_repo)
        data = analyzer.analyze()
        today = datetime.now().strftime("%Y-%m-%d")
        assert today in data["daily_commits"]
        assert data["daily_commits"][today] == 3

    def test_analyze_hourly_commits(self, temp_repo):
        """Test that hourly commit aggregation works."""
        analyzer = RepoAnalyzer(temp_repo)
        data = analyzer.analyze()
        current_hour = datetime.now().hour
        assert current_hour in data["hourly_commits"]

    def test_analyze_branch_info(self, temp_repo):
        """Test that branch information is populated."""
        analyzer = RepoAnalyzer(temp_repo)
        data = analyzer.analyze()
        assert data["branches"] >= 1
        assert len(data["branch"]) > 0

    def test_get_languages(self, temp_repo):
        """Test language detection."""
        analyzer = RepoAnalyzer(temp_repo)
        languages = analyzer.get_languages()
        assert "Python" in languages
        assert "Markdown" in languages
        assert languages["Python"] == 2  # main.py + utils.py
        assert languages["Markdown"] == 1  # README.md

    def test_get_languages_empty(self, empty_repo):
        """Test language detection on a repo with no recognized files."""
        analyzer = RepoAnalyzer(empty_repo)
        languages = analyzer.get_languages()
        # .gitkeep has no recognized extension
        assert len(languages) == 0

    def test_analyze_with_short_timeframe(self, temp_repo):
        """Test analysis with a very short time range still captures today's commits."""
        analyzer = RepoAnalyzer(temp_repo, days=1)
        data = analyzer.analyze()
        assert data["total_commits"] == 3

    def test_analyze_empty_repo(self, empty_repo):
        """Test analysis on a minimal repo."""
        analyzer = RepoAnalyzer(empty_repo)
        data = analyzer.analyze()
        assert data["total_commits"] == 1
        assert data["total_authors"] == 1

    def test_git_command_execution(self, temp_repo):
        """Test that internal _git method works correctly."""
        analyzer = RepoAnalyzer(temp_repo)
        output = analyzer._git("log", "--oneline")
        lines = [l for l in output.split("\n") if l.strip()]
        assert len(lines) == 3
