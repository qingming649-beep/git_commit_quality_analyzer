#!/usr/bin/env python3
"""
Report Fields Test - No Git Dependency

This test verifies:
1. The CSV output field names are correct
2. Numeric values (Commit Count, Violation Count) are written correctly
3. The entire report generation flow works WITHOUT Git

Test data (matching test_analyzer.py expectations):
- Alice Developer: 5 commits, 4 violations
- Bob Tester: 8 commits, 10 violations
"""

import os
import sys
import csv
import tempfile
import shutil
from collections import defaultdict

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_DIR)

from statistics import AuthorStatistics
from rule_detector import RuleViolation, RuleSeverity
from report_generator import ReportGenerator


def create_mock_violation(rule_id: str, description: str, commit_hash: str, subject: str) -> RuleViolation:
    """Create a mock RuleViolation for testing."""
    return RuleViolation(
        rule_id=rule_id,
        description=description,
        severity=RuleSeverity.HIGH if rule_id == "bad_keyword" else RuleSeverity.MEDIUM,
        commit_hash=commit_hash,
        subject=subject,
    )


def create_test_author_stats() -> dict:
    """
    Create mock AuthorStatistics matching test_analyzer.py expectations:
    
    Alice (5 commits, 4 violations):
    - 3 GOOD commits (no violations)
    - 2 BAD commits:
      - "fix" -> short_subject + bad_keyword = 2 violations
      - "temp" -> short_subject + bad_keyword = 2 violations
    Total: 4 violations
    
    Bob (8 commits, 10 violations):
    - 2 GOOD commits
    - 6 BAD commits:
      - "update" -> 2 violations
      - "fix" -> 2 violations
      - "add" -> 1 violation (short only, not in bad_keywords)
      - "wip" -> 2 violations
      - "temp" -> 2 violations
      - "Short" -> 1 violation (short only)
    Total: 10 violations
    """
    
    alice_violations = [
        create_mock_violation("short_subject", "Commit subject is too short", "a1", "fix"),
        create_mock_violation("bad_keyword", "Commit subject is only 'fix'", "a1", "fix"),
        create_mock_violation("short_subject", "Commit subject is too short", "a2", "temp"),
        create_mock_violation("bad_keyword", "Commit subject is only 'temp'", "a2", "temp"),
    ]
    
    bob_violations = [
        create_mock_violation("short_subject", "too short", "b1", "update"),
        create_mock_violation("bad_keyword", "only 'update'", "b1", "update"),
        create_mock_violation("short_subject", "too short", "b2", "fix"),
        create_mock_violation("bad_keyword", "only 'fix'", "b2", "fix"),
        create_mock_violation("short_subject", "too short", "b3", "add"),
        create_mock_violation("short_subject", "too short", "b4", "wip"),
        create_mock_violation("bad_keyword", "only 'wip'", "b4", "wip"),
        create_mock_violation("short_subject", "too short", "b5", "temp"),
        create_mock_violation("bad_keyword", "only 'temp'", "b5", "temp"),
        create_mock_violation("short_subject", "too short", "b6", "Short"),
    ]
    
    alice = AuthorStatistics(
        name="Alice Developer",
        email="alice.dev@example.com",
        commit_count=5,
        total_subject_length=176,
        total_files_changed=8,
        total_lines_added=40,
        total_lines_deleted=16,
        commits_by_day=defaultdict(int),
        violations=alice_violations,
    )
    
    bob = AuthorStatistics(
        name="Bob Tester",
        email="bob.tester@example.com",
        commit_count=8,
        total_subject_length=117,
        total_files_changed=10,
        total_lines_added=50,
        total_lines_deleted=20,
        commits_by_day=defaultdict(int),
        violations=bob_violations,
    )
    
    alice.commits_by_day["2026-05-01"] = 3
    alice.commits_by_day["2026-04-30"] = 2
    
    bob.commits_by_day["2026-05-02"] = 6
    bob.commits_by_day["2026-05-01"] = 2
    
    author_stats = {
        ("Alice Developer", "alice.dev@example.com"): alice,
        ("Bob Tester", "bob.tester@example.com"): bob,
    }
    
    overall_stats = {
        "total_commits": 13,
        "total_authors": 2,
        "total_violations": 14,
        "violation_rate": 14 / 13,
        "avg_subject_length": (176 + 117) / 13,
    }
    
    high_freq_authors = {
        "Bob Tester": [
            {"date": "2026-05-02", "count": 6},
        ],
    }
    
    return author_stats, overall_stats, high_freq_authors


def parse_csv(file_path: str) -> dict:
    """Parse CSV file and return data keyed by Author Name."""
    authors = {}
    with open(file_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row["Author Name"]
            authors[name] = {
                "Author Name": row["Author Name"],
                "Author Email": row["Author Email"],
                "Commit Count": int(row["Commit Count"]),
                "Average Subject Length": float(row["Average Subject Length"]),
                "Average Files Changed": float(row["Average Files Changed"]),
                "Total Files Changed": int(row["Total Files Changed"]),
                "Total Lines Added": int(row["Total Lines Added"]),
                "Total Lines Deleted": int(row["Total Lines Deleted"]),
                "Violation Count": int(row["Violation Count"]),
                "Violation Rate": float(row["Violation Rate"]),
            }
    return authors


def main():
    print("=" * 70)
    print("Report Fields Test - No Git Dependency")
    print("=" * 70)
    print()
    print("This test verifies:")
    print("  1. CSV output field names are correct")
    print("  2. Numeric values are written correctly")
    print("  3. Report generation works WITHOUT Git")
    print()
    print("Expected test data (matching test_analyzer.py):")
    print("  - Alice Developer: 5 commits, 4 violations")
    print("  - Bob Tester: 8 commits, 10 violations")
    print()
    
    temp_dir = None
    try:
        temp_dir = tempfile.mkdtemp(prefix="report_fields_test_")
        output_dir = os.path.join(temp_dir, "output")
        os.makedirs(output_dir)
        
        print("[1/4] Creating mock author statistics...")
        author_stats, overall_stats, high_freq_authors = create_test_author_stats()
        
        alice = author_stats[("Alice Developer", "alice.dev@example.com")]
        bob = author_stats[("Bob Tester", "bob.tester@example.com")]
        
        print(f"  Alice: {alice.commit_count} commits, {len(alice.violations)} violations")
        print(f"  Bob: {bob.commit_count} commits, {len(bob.violations)} violations")
        print()
        
        print("[2/4] Generating reports using ReportGenerator...")
        generator = ReportGenerator(output_dir)
        
        md_path, csv_path = generator.save_reports(
            author_stats, overall_stats, high_freq_authors
        )
        
        print(f"  Markdown: {md_path}")
        print(f"  CSV: {csv_path}")
        print()
        
        print("[3/4] Verifying files exist...")
        
        all_ok = True
        
        if not os.path.exists(md_path):
            print(f"  [FAIL] Markdown file not found: {md_path}")
            all_ok = False
        else:
            print(f"  [PASS] Markdown file exists")
            
        if not os.path.exists(csv_path):
            print(f"  [FAIL] CSV file not found: {csv_path}")
            all_ok = False
        else:
            print(f"  [PASS] CSV file exists")
            print()
            
            print("[4/4] Verifying CSV field names and values...")
            authors = parse_csv(csv_path)
            
            expected_fields = [
                "Author Name",
                "Author Email",
                "Commit Count",
                "Violation Count",
            ]
            
            print()
            print("  Checking field names exist...")
            for field in expected_fields:
                if "Alice Developer" in authors:
                    if field in authors["Alice Developer"]:
                        print(f"    [PASS] Field '{field}' exists")
                    else:
                        print(f"    [FAIL] Field '{field}' NOT FOUND in CSV")
                        all_ok = False
            
            print()
            print("  Checking Alice Developer values...")
            
            if "Alice Developer" not in authors:
                print("    [FAIL] Alice Developer not found in CSV")
                all_ok = False
            else:
                alice_data = authors["Alice Developer"]
                
                checks = [
                    ("Commit Count", alice_data["Commit Count"], 5),
                    ("Violation Count", alice_data["Violation Count"], 4),
                ]
                
                for field_name, actual, expected in checks:
                    if actual == expected:
                        print(f"    [PASS] {field_name}: {actual} (expected: {expected})")
                    else:
                        print(f"    [FAIL] {field_name}: expected {expected}, got {actual}")
                        all_ok = False
            
            print()
            print("  Checking Bob Tester values...")
            
            if "Bob Tester" not in authors:
                print("    [FAIL] Bob Tester not found in CSV")
                all_ok = False
            else:
                bob_data = authors["Bob Tester"]
                
                checks = [
                    ("Commit Count", bob_data["Commit Count"], 8),
                    ("Violation Count", bob_data["Violation Count"], 10),
                ]
                
                for field_name, actual, expected in checks:
                    if actual == expected:
                        print(f"    [PASS] {field_name}: {actual} (expected: {expected})")
                    else:
                        print(f"    [FAIL] {field_name}: expected {expected}, got {actual}")
                        all_ok = False
            
            print()
            print("  Sample CSV content:")
            with open(csv_path, "r", encoding="utf-8") as f:
                for i, line in enumerate(f):
                    print(f"    {line.rstrip()}")
                    if i >= 3:
                        print("    ...")
                        break
        
        print()
        print("=" * 70)
        print("Test Summary")
        print("=" * 70)
        
        if all_ok:
            print()
            print("[SUCCESS] All field tests PASSED!")
            print()
            print("Verified:")
            print("  - CSV field names are correct")
            print("  - Alice: Commit Count = 5, Violation Count = 4")
            print("  - Bob: Commit Count = 8, Violation Count = 10")
            print()
            print("This confirms report_generator.py correctly outputs:")
            print("  - 'Commit Count' field (matches test_analyzer.py)")
            print("  - 'Violation Count' field (matches test_analyzer.py)")
            print()
            print("Note: This test does NOT require Git.")
            print("For full end-to-end test with Git, run: python test_analyzer.py")
            return 0
        else:
            print()
            print("[FAILURE] Some tests FAILED!")
            return 1
            
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
            except:
                pass


if __name__ == "__main__":
    sys.exit(main())
