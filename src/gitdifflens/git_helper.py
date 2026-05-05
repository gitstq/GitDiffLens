"""
Git operations helper - runs git commands and retrieves diff data.
"""

import os
import subprocess
from typing import Optional


class GitHelper:
    """Helper for running git commands."""

    @staticmethod
    def is_git_repo(path: str = ".") -> bool:
        """Check if the current directory is a git repository."""
        try:
            result = subprocess.run(
                ["git", "rev-parse", "--is-inside-work-tree"],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=10,
            )
            return result.returncode == 0 and result.stdout.strip() == "true"
        except (subprocess.SubprocessError, FileNotFoundError):
            return False

    @staticmethod
    def get_diff(
        ref1: Optional[str] = None,
        ref2: Optional[str] = None,
        staged: bool = False,
        path: str = ".",
        stat_only: bool = False,
    ) -> str:
        """Get git diff output.

        Args:
            ref1: First git reference (commit, branch, tag).
            ref2: Second git reference. If None, compares ref1 with working tree.
            staged: If True, get staged changes (git diff --cached).
            path: Repository path.
            stat_only: If True, get only stat output.

        Returns:
            Raw git diff output string.
        """
        cmd = ["git", "diff"]

        if stat_only:
            cmd.append("--stat")

        if staged:
            cmd.append("--cached")

        if ref1 and ref2:
            cmd.extend([ref1, ref2])
        elif ref1:
            cmd.extend([ref1])

        # Common options for better parsing
        if not stat_only:
            cmd.extend([
                "-M",  # Detect renames
                "--no-color",
                "--unified=3",
            ])

        try:
            result = subprocess.run(
                cmd,
                cwd=path,
                capture_output=True,
                text=True,
                timeout=30,
            )
            return result.stdout
        except subprocess.SubprocessError as e:
            raise RuntimeError(f"Failed to run git diff: {e}")

    @staticmethod
    def get_diff_from_string(diff_text: str) -> str:
        """Return diff text as-is (for piped input)."""
        return diff_text

    @staticmethod
    def get_branch_name(path: str = ".") -> str:
        """Get current branch name."""
        try:
            result = subprocess.run(
                ["git", "branch", "--show-current"],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=10,
            )
            return result.stdout.strip() or "HEAD"
        except subprocess.SubprocessError:
            return "unknown"

    @staticmethod
    def get_commit_info(path: str = ".") -> dict:
        """Get latest commit info."""
        try:
            result = subprocess.run(
                ["git", "log", "-1", "--format=%H|%an|%ae|%s|%ai"],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=10,
            )
            parts = result.stdout.strip().split("|", 4)
            if len(parts) >= 5:
                return {
                    "hash": parts[0][:8],
                    "author": parts[1],
                    "email": parts[2],
                    "message": parts[3],
                    "date": parts[4],
                }
        except subprocess.SubprocessError:
            pass
        return {}

    @staticmethod
    def get_unstaged_files(path: str = ".") -> list:
        """Get list of unstaged changed files."""
        try:
            result = subprocess.run(
                ["git", "diff", "--name-only"],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=10,
            )
            return [f for f in result.stdout.strip().split("\n") if f]
        except subprocess.SubprocessError:
            return []

    @staticmethod
    def get_staged_files(path: str = ".") -> list:
        """Get list of staged files."""
        try:
            result = subprocess.run(
                ["git", "diff", "--cached", "--name-only"],
                cwd=path,
                capture_output=True,
                text=True,
                timeout=10,
            )
            return [f for f in result.stdout.strip().split("\n") if f]
        except subprocess.SubprocessError:
            return []
