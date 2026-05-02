from typing import List, Dict, Any
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from rule_detector import RuleDetector, RuleViolation
from config import RULES


@dataclass
class AuthorStatistics:
    name: str
    email: str
    commit_count: int = 0
    total_subject_length: int = 0
    total_files_changed: int = 0
    total_lines_added: int = 0
    total_lines_deleted: int = 0
    commits_by_day: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    violations: List[RuleViolation] = field(default_factory=list)

    @property
    def avg_subject_length(self) -> float:
        return self.total_subject_length / self.commit_count if self.commit_count > 0 else 0.0

    @property
    def avg_files_changed(self) -> float:
        return self.total_files_changed / self.commit_count if self.commit_count > 0 else 0.0

    @property
    def violation_rate(self) -> float:
        return len(self.violations) / self.commit_count if self.commit_count > 0 else 0.0


class StatisticsAnalyzer:
    def __init__(self, rules: Dict[str, Any] = None):
        self.rules = rules or RULES
        self.rule_detector = RuleDetector(rules)

    def analyze(self, commits: List[Any]) -> Dict[str, AuthorStatistics]:
        author_stats = {}
        author_commits = defaultdict(list)

        for commit in commits:
            key = (commit.author_name, commit.author_email)
            author_commits[key].append(commit)

            if key not in author_stats:
                author_stats[key] = AuthorStatistics(
                    name=commit.author_name,
                    email=commit.author_email,
                )

            stat = author_stats[key]
            stat.commit_count += 1
            stat.total_subject_length += len(commit.subject.strip())
            stat.total_files_changed += commit.files_changed
            stat.total_lines_added += commit.lines_added
            stat.total_lines_deleted += commit.lines_deleted

            date_str = datetime.fromtimestamp(commit.timestamp).strftime("%Y-%m-%d")
            stat.commits_by_day[date_str] += 1

            violations = self.rule_detector.check_commit(commit)
            stat.violations.extend(violations)

        return author_stats

    def get_high_frequency_authors(
        self, author_stats: Dict[str, AuthorStatistics]
    ) -> Dict[str, List[Dict[str, Any]]]:
        threshold = self.rules.get("high_frequency_threshold", 5)
        results = {}

        for key, stat in author_stats.items():
            author_name = key[0]
            high_freq_days = []

            for date_str, count in stat.commits_by_day.items():
                if count >= threshold:
                    high_freq_days.append({"date": date_str, "count": count})

            if high_freq_days:
                if author_name not in results:
                    results[author_name] = []
                results[author_name].extend(high_freq_days)

        return results

    def get_overall_statistics(self, commits: List[Any], author_stats: Dict[str, AuthorStatistics]) -> Dict[str, Any]:
        total_commits = len(commits)
        total_violations = sum(len(s.violations) for s in author_stats.values())
        total_authors = len(author_stats)

        total_subject_length = sum(s.total_subject_length for s in author_stats.values())
        avg_subject_length = total_subject_length / total_commits if total_commits > 0 else 0.0

        return {
            "total_commits": total_commits,
            "total_authors": total_authors,
            "total_violations": total_violations,
            "violation_rate": total_violations / total_commits if total_commits > 0 else 0.0,
            "avg_subject_length": avg_subject_length,
        }
