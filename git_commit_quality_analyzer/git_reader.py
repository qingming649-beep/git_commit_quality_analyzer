import subprocess
import os
from datetime import datetime
from dataclasses import dataclass
from typing import List, Optional
from config import GIT_LOG_FORMAT


@dataclass
class CommitInfo:
    hash: str
    author_name: str
    author_email: str
    timestamp: int
    subject: str
    files_changed: int = 0
    lines_added: int = 0
    lines_deleted: int = 0


class GitReader:
    def __init__(self, repo_path: str = "."):
        self.repo_path = os.path.abspath(repo_path)
        if not os.path.exists(os.path.join(self.repo_path, ".git")):
            raise ValueError(f"Not a git repository: {self.repo_path}")

    def _run_git_command(self, args: List[str]) -> str:
        result = subprocess.run(
            ["git"] + args,
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode != 0:
            raise RuntimeError(f"Git command failed: {result.stderr}")
        return result.stdout

    def get_commits(self, since: Optional[str] = None) -> List[CommitInfo]:
        log_args = [
            "log",
            f"--pretty=format:{GIT_LOG_FORMAT}",
            "--no-merges",
            "--reverse",
        ]

        if since:
            log_args.append(f"--since={since}")

        log_output = self._run_git_command(log_args)

        if not log_output.strip():
            return []

        commits = []
        lines = log_output.strip().split("\n")

        for line in lines:
            parts = line.split("|", 4)
            if len(parts) < 5:
                continue

            commit_hash, author_name, author_email, timestamp_str, subject = parts

            try:
                timestamp = int(timestamp_str)
            except ValueError:
                continue

            commit = CommitInfo(
                hash=commit_hash,
                author_name=author_name,
                author_email=author_email,
                timestamp=timestamp,
                subject=subject,
            )

            stats_args = [
                "show",
                "--stat",
                "--format=",
                commit_hash,
            ]
            stats_output = self._run_git_command(stats_args)
            stats = self._parse_stats(stats_output)
            commit.files_changed = stats["files"]
            commit.lines_added = stats["added"]
            commit.lines_deleted = stats["deleted"]

            commits.append(commit)

        return commits

    def _parse_stats(self, stats_output: str) -> dict:
        files = 0
        added = 0
        deleted = 0

        lines = stats_output.strip().split("\n")
        for line in lines:
            if not line.strip():
                continue

            if " file" in line or " files" in line:
                parts = line.split(",")
                for part in parts:
                    part = part.strip()
                    if " file" in part:
                        files = int(part.split()[0])
                    elif " insertion" in part:
                        added = int(part.split()[0])
                    elif " deletion" in part:
                        deleted = int(part.split()[0])

        return {"files": files, "added": added, "deleted": deleted}
