#!/usr/bin/env python3
"""Unit tests for Git Commit Quality Analyzer core modules"""

import os
import sys
import tempfile
from datetime import datetime

script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

from git_reader import CommitInfo
from rule_detector import RuleDetector, RuleViolation, RuleSeverity
from statistics import StatisticsAnalyzer, AuthorStatistics
from report_generator import ReportGenerator
from config import RULES


def create_mock_commit(
    hash_val: str,
    author_name: str,
    author_email: str,
    subject: str,
    files_changed: int = 1,
    timestamp: int = None,
) -> CommitInfo:
    if timestamp is None:
        timestamp = int(datetime.now().timestamp())
    return CommitInfo(
        hash=hash_val,
        author_name=author_name,
        author_email=author_email,
        timestamp=timestamp,
        subject=subject,
        files_changed=files_changed,
        lines_added=files_changed * 5,
        lines_deleted=files_changed * 2,
    )


def test_rule_detector():
    print("\n" + "=" * 60)
    print("Testing RuleDetector")
    print("=" * 60)

    detector = RuleDetector(RULES)

    test_cases = [
        {
            "name": "Good commit - long descriptive message",
            "subject": "Add user authentication module with JWT support",
            "expected_violations": 0,
        },
        {
            "name": "Short subject - only 'fix'",
            "subject": "fix",
            "expected_violations": 2,
        },
        {
            "name": "Short subject - only 'update'",
            "subject": "update",
            "expected_violations": 2,
        },
        {
            "name": "Short subject starting with 'fix'",
            "subject": "fix bug in login",
            "expected_violations": 1,
        },
        {
            "name": "Longer descriptive commit starting with 'fix'",
            "subject": "Fix authentication bug in JWT token validation logic",
            "expected_violations": 0,
        },
        {
            "name": "Short but not keyword",
            "subject": "Short",
            "expected_violations": 1,
        },
        {
            "name": "Good descriptive commit",
            "subject": "Implement password reset functionality with email",
            "expected_violations": 0,
        },
    ]

    all_passed = True
    for case in test_cases:
        commit = create_mock_commit(
            hash_val="abc123def456",
            author_name="Test User",
            author_email="test@example.com",
            subject=case["subject"],
        )
        violations = detector.check_commit(commit)
        passed = len(violations) == case["expected_violations"]
        status = "[PASS]" if passed else "[FAIL]"
        print(f"\n{status}: {case['name']}")
        print(f"   Subject: '{case['subject']}'")
        print(f"   Expected violations: {case['expected_violations']}")
        print(f"   Actual violations: {len(violations)}")
        for v in violations:
            print(f"      - {v.rule_id}: {v.description}")
        if not passed:
            all_passed = False

    return all_passed


def test_statistics_analyzer():
    print("\n" + "=" * 60)
    print("Testing StatisticsAnalyzer")
    print("=" * 60)

    base_time = int(datetime.now().timestamp())
    day_seconds = 24 * 60 * 60

    commits = [
        create_mock_commit(
            "h1", "Alice", "alice@example.com",
            "Add authentication with JWT tokens", 3, base_time
        ),
        create_mock_commit(
            "h2", "Alice", "alice@example.com",
            "fix", 1, base_time + 3600
        ),
        create_mock_commit(
            "h3", "Bob", "bob@example.com",
            "update", 2, base_time + 7200
        ),
        create_mock_commit(
            "h4", "Alice", "alice@example.com",
            "Implement email verification system", 4, base_time + day_seconds
        ),
        create_mock_commit(
            "h5", "Bob", "bob@example.com",
            "temp", 1, base_time + day_seconds + 3600
        ),
        create_mock_commit(
            "h6", "Bob", "bob@example.com",
            "wip", 1, base_time + day_seconds + 7200
        ),
        create_mock_commit(
            "h7", "Bob", "bob@example.com",
            "add", 1, base_time + day_seconds + 10800
        ),
        create_mock_commit(
            "h8", "Bob", "bob@example.com",
            "Short", 1, base_time + day_seconds + 14400
        ),
    ]

    analyzer = StatisticsAnalyzer(RULES)
    author_stats = analyzer.analyze(commits)
    overall_stats = analyzer.get_overall_statistics(commits, author_stats)
    high_freq = analyzer.get_high_frequency_authors(author_stats)

    print(f"\nTotal commits: {overall_stats['total_commits']}")
    print(f"Total authors: {overall_stats['total_authors']}")
    print(f"Total violations: {overall_stats['total_violations']}")
    print(f"Violation rate: {overall_stats['violation_rate']:.2%}")

    print("\nAuthor statistics:")
    for (name, email), stat in author_stats.items():
        print(f"\n  {name} ({email}):")
        print(f"    Commits: {stat.commit_count}")
        print(f"    Avg subject length: {stat.avg_subject_length:.1f}")
        print(f"    Avg files changed: {stat.avg_files_changed:.1f}")
        print(f"    Violations: {len(stat.violations)}")
        print(f"    Violation rate: {stat.violation_rate:.2%}")

    if high_freq:
        print(f"\nHigh frequency authors (>=5 commits/day): {high_freq}")
    else:
        print("\nNo high frequency authors detected")

    return True


def test_report_generator():
    print("\n" + "=" * 60)
    print("Testing ReportGenerator")
    print("=" * 60)

    base_time = int(datetime.now().timestamp())

    commits = [
        create_mock_commit(
            "h1", "Alice", "alice@example.com",
            "Add authentication with JWT tokens", 3, base_time
        ),
        create_mock_commit(
            "h2", "Alice", "alice@example.com",
            "fix", 1, base_time + 3600
        ),
        create_mock_commit(
            "h3", "Bob", "bob@example.com",
            "update", 2, base_time + 7200
        ),
    ]

    analyzer = StatisticsAnalyzer(RULES)
    author_stats = analyzer.analyze(commits)
    overall_stats = analyzer.get_overall_statistics(commits, author_stats)
    high_freq = analyzer.get_high_frequency_authors(author_stats)

    with tempfile.TemporaryDirectory() as tmp_dir:
        generator = ReportGenerator(tmp_dir)

        md_content = generator.generate_markdown_report(
            author_stats, overall_stats, high_freq
        )
        csv_content = generator.generate_csv_report(author_stats)

        print("\nGenerated Markdown (preview):")
        lines = md_content.split("\n")[:30]
        print("\n".join(lines))
        if len(md_content.split("\n")) > 30:
            print("... (truncated)")

        print("\nGenerated CSV:")
        print(csv_content)

        md_path, csv_path = generator.save_reports(
            author_stats, overall_stats, high_freq
        )

        print(f"\nReports saved to:")
        print(f"  - {md_path}")
        print(f"  - {csv_path}")

        with open(md_path, "r", encoding="utf-8") as f:
            saved_md = f.read()
            assert saved_md == md_content, "Markdown content mismatch"

        with open(csv_path, "r", encoding="utf-8") as f:
            saved_csv = f.read()
            assert saved_csv == csv_content, "CSV content mismatch"

        print("\n[PASS] Report generation verified!")

    return True


def test_ci_mode_concept():
    print("\n" + "=" * 60)
    print("Testing CI Mode Concept")
    print("=" * 60)

    base_time = int(datetime.now().timestamp())

    good_commits = [
        create_mock_commit("h1", "Dev1", "dev1@example.com", "Add proper feature X", 3, base_time),
        create_mock_commit("h2", "Dev1", "dev1@example.com", "Fix bug with proper description", 2, base_time + 3600),
    ]

    bad_commits = [
        create_mock_commit("h1", "Dev2", "dev2@example.com", "fix", 1, base_time),
        create_mock_commit("h2", "Dev2", "dev2@example.com", "update", 2, base_time + 3600),
    ]

    analyzer = StatisticsAnalyzer(RULES)

    good_stats = analyzer.analyze(good_commits)
    good_overall = analyzer.get_overall_statistics(good_commits, good_stats)
    print(f"\nGood commits - violations: {good_overall['total_violations']}")
    print(f"  CI exit code should be: 0")

    bad_stats = analyzer.analyze(bad_commits)
    bad_overall = analyzer.get_overall_statistics(bad_commits, bad_stats)
    print(f"\nBad commits - violations: {bad_overall['total_violations']}")
    print(f"  CI exit code should be: 1 (non-zero)")

    return True


def main():
    print("=" * 60)
    print("Git Commit Quality Analyzer - Unit Tests")
    print("=" * 60)

    tests = [
        ("RuleDetector", test_rule_detector),
        ("StatisticsAnalyzer", test_statistics_analyzer),
        ("ReportGenerator", test_report_generator),
        ("CI Mode Concept", test_ci_mode_concept),
    ]

    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n[ERROR] in {name}: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))

    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)

    all_passed = True
    for name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"  {status}: {name}")
        if not passed:
            all_passed = False

    print("\n" + "=" * 60)
    if all_passed:
        print("All tests passed!")
    else:
        print("Some tests failed.")
    print("=" * 60)

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
