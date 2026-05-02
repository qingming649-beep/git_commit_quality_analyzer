from typing import List, Dict, Any
from dataclasses import dataclass
from enum import Enum
from config import RULES


class RuleSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class RuleViolation:
    rule_id: str
    description: str
    severity: RuleSeverity
    commit_hash: str
    subject: str


class RuleDetector:
    def __init__(self, rules: Dict[str, Any] = None):
        self.rules = rules or RULES

    def check_commit(self, commit: Any) -> List[RuleViolation]:
        violations = []

        violations.extend(self._check_subject_length(commit))
        violations.extend(self._check_bad_keywords(commit))

        return violations

    def _check_subject_length(self, commit: Any) -> List[RuleViolation]:
        min_length = self.rules.get("min_subject_length", 10)
        subject = commit.subject.strip()

        if len(subject) < min_length:
            return [
                RuleViolation(
                    rule_id="short_subject",
                    description=f"Commit subject is too short ({len(subject)} chars, minimum {min_length} chars)",
                    severity=RuleSeverity.MEDIUM,
                    commit_hash=commit.hash,
                    subject=commit.subject,
                )
            ]
        return []

    def _check_bad_keywords(self, commit: Any) -> List[RuleViolation]:
        bad_keywords = self.rules.get("bad_keywords", [])
        max_length = self.rules.get("bad_keyword_max_length", 20)
        subject = commit.subject.strip()
        subject_lower = subject.lower()

        violations = []
        for keyword in bad_keywords:
            keyword_lower = keyword.lower()
            if subject_lower == keyword_lower:
                violations.append(
                    RuleViolation(
                        rule_id="bad_keyword",
                        description=f"Commit subject is only '{keyword}' - too vague",
                        severity=RuleSeverity.HIGH,
                        commit_hash=commit.hash,
                        subject=commit.subject,
                    )
                )
                break
            elif subject_lower.startswith(keyword_lower + " ") and len(subject) <= max_length:
                violations.append(
                    RuleViolation(
                        rule_id="vague_subject",
                        description=f"Commit subject starts with vague keyword '{keyword}' and is too short ({len(subject)} chars)",
                        severity=RuleSeverity.MEDIUM,
                        commit_hash=commit.hash,
                        subject=commit.subject,
                    )
                )
                break

        return violations

    def check_high_frequency(
        self, author_commits: Dict[str, List[Any]]
    ) -> Dict[str, List[Dict[str, Any]]]:
        threshold = self.rules.get("high_frequency_threshold", 5)
        results = {}

        for author, commits in author_commits.items():
            daily_commits = {}
            for commit in commits:
                date_str = commit.timestamp
                if date_str not in daily_commits:
                    daily_commits[date_str] = []
                daily_commits[date_str].append(commit)

            high_freq_days = []
            for date_str, day_commits in daily_commits.items():
                if len(day_commits) >= threshold:
                    high_freq_days.append(
                        {"date": date_str, "count": len(day_commits), "commits": day_commits}
                    )

            if high_freq_days:
                results[author] = high_freq_days

        return results
