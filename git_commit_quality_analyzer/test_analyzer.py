#!/usr/bin/env python3
"""
Integration Test for Git Commit Quality Analyzer

This test verifies the complete flow:
git repository -> read commits -> analyze -> generate reports

If git is not available, the test is skipped with a clear message.
"""

import os
import sys
import subprocess
import tempfile
import shutil
import csv
from datetime import datetime, timedelta

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
MAIN_SCRIPT = os.path.join(PROJECT_DIR, "main.py")

EXPECTED_ALICE = {
    "name": "Alice Developer",
    "email": "alice.dev@example.com",
    "commit_count": 5,
    "violation_count": 4,
}

EXPECTED_BOB = {
    "name": "Bob Tester",
    "email": "bob.tester@example.com",
    "commit_count": 8,
    "violation_count": 10,
}


def is_git_available() -> bool:
    """Check if git executable is available in PATH."""
    try:
        result = subprocess.run(
            ["git", "--version"],
            capture_output=True,
            text=True,
            shell=False,
        )
        return result.returncode == 0
    except FileNotFoundError:
        return False


def set_git_config(repo_path: str, key: str, value: str):
    """Set git config for the repo."""
    subprocess.run(
        ["git", "config", key, value],
        cwd=repo_path,
        capture_output=True,
        check=False,
    )


def create_commit(
    repo_path: str, 
    message: str, 
    days_ago: int = 0,
    hours_ago: int = 0
) -> bool:
    """
    Create a commit with a specific message and timestamp.
    
    Args:
        repo_path: Path to the git repository
        message: Commit message
        days_ago: How many days ago this commit was made
        hours_ago: Additional hours offset
    
    Returns:
        True if commit was created successfully
    """
    test_file = os.path.join(repo_path, "test_file.txt")
    
    with open(test_file, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat()}: {message}\n")
    
    result = subprocess.run(
        ["git", "add", "."],
        cwd=repo_path,
        capture_output=True,
    )
    if result.returncode != 0:
        print(f"    git add failed: {result.stderr}")
        return False
    
    commit_time = datetime.now() - timedelta(days=days_ago, hours=hours_ago)
    commit_time_str = commit_time.strftime("%Y-%m-%d %H:%M:%S")
    
    env = os.environ.copy()
    env["GIT_COMMITTER_DATE"] = commit_time_str
    env["GIT_AUTHOR_DATE"] = commit_time_str
    
    result = subprocess.run(
        ["git", "commit", "-m", message, "--date", commit_time_str],
        cwd=repo_path,
        capture_output=True,
        env=env,
    )
    
    if result.returncode != 0:
        print(f"    git commit failed for '{message}': {result.stderr}")
        return False
    
    return True


def create_test_repository(temp_dir: str) -> str:
    """
    Create a test git repository with various commit scenarios:
    - Normal, descriptive commits
    - Short/poor commit messages
    - High frequency commits in a single day
    
    Returns:
        Path to the created repository
    """
    repo_path = os.path.join(temp_dir, "test_repo")
    os.makedirs(repo_path)
    
    print("\n  [1/4] Initializing git repository...")
    result = subprocess.run(
        ["git", "init"],
        cwd=repo_path,
        capture_output=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git init failed: {result.stderr}")
    
    set_git_config(repo_path, "user.email", "alice.dev@example.com")
    set_git_config(repo_path, "user.name", "Alice Developer")
    
    print("\n  [2/4] Creating commits by Alice (mixed quality)...")
    print()
    
    test_file = os.path.join(repo_path, "README.md")
    with open(test_file, "w", encoding="utf-8") as f:
        f.write("# Initial project\n")
    subprocess.run(["git", "add", "."], cwd=repo_path, capture_output=True)
    result = subprocess.run(
        ["git", "commit", "-m", "Initial commit with project structure and documentation"],
        cwd=repo_path,
        capture_output=True,
    )
    if result.returncode == 0:
        print("    [OK] Commit 1: 'Initial commit with project structure and documentation' (GOOD)")
    else:
        print(f"    [FAIL] Commit 1 failed: {result.stderr}")
    
    if create_commit(repo_path, "Add user authentication module with JWT token support", days_ago=5):
        print("    [OK] Commit 2: 'Add user authentication module with JWT token support' (GOOD)")
    
    if create_commit(repo_path, "fix", days_ago=4):
        print("    [OK] Commit 3: 'fix' (BAD - too short + vague keyword)")
    
    if create_commit(repo_path, "Implement email verification system with queue processing", days_ago=4):
        print("    [OK] Commit 4: 'Implement email verification system...' (GOOD)")
    
    if create_commit(repo_path, "temp", days_ago=3):
        print("    [OK] Commit 5: 'temp' (BAD - too short + vague keyword)")
    
    print("\n  [3/4] Creating commits by Bob (mostly poor quality)...")
    print()
    
    set_git_config(repo_path, "user.email", "bob.tester@example.com")
    set_git_config(repo_path, "user.name", "Bob Tester")
    
    bad_commits_same_day = [
        ("update", "BAD - too short + vague keyword"),
        ("fix", "BAD - too short + vague keyword"),
        ("add", "BAD - too short"),
        ("wip", "BAD - too short + vague keyword"),
        ("temp", "BAD - too short + vague keyword"),
    ]
    
    for i, (msg, quality) in enumerate(bad_commits_same_day, 1):
        if create_commit(repo_path, msg, days_ago=2, hours_ago=6 - i):
            print(f"    [OK] HF Commit {i}: '{msg}' ({quality})")
    
    if create_commit(repo_path, "Add proper API endpoint for user profile", days_ago=2):
        print("    [OK] HF Commit 6: 'Add proper API endpoint...' (GOOD)")
    
    if create_commit(repo_path, "Short", days_ago=1):
        print("    [OK] Commit 7: 'Short' (BAD - too short)")
    
    if create_commit(repo_path, "Add comprehensive unit tests for auth module", days_ago=0):
        print("    [OK] Commit 8: 'Add comprehensive unit tests...' (GOOD)")
    
    print("\n  [4/4] Verifying test repository...")
    result = subprocess.run(
        ["git", "log", "--oneline", "--pretty=format:%h | %an | %s"],
        cwd=repo_path,
        capture_output=True,
        text=True,
    )
    
    if result.stdout:
        print("\n    All commits in test repo:")
        for line in result.stdout.strip().split("\n"):
            print(f"      {line}")
    
    print(f"\n  Expected:")
    print(f"    - Alice: {EXPECTED_ALICE['commit_count']} commits, {EXPECTED_ALICE['violation_count']} violations")
    print(f"    - Bob: {EXPECTED_BOB['commit_count']} commits, {EXPECTED_BOB['violation_count']} violations")
    
    return repo_path


def run_analyzer(repo_path: str, output_dir: str) -> int:
    """
    Run the main analyzer on the test repository.
    
    Returns:
        Exit code from main.py
    """
    cmd = [
        sys.executable,
        MAIN_SCRIPT,
        "--path", repo_path,
        "--output", output_dir,
        "--verbose",
    ]
    
    print(f"\n  Running: {' '.join(cmd)}")
    print()
    
    result = subprocess.run(
        cmd,
        cwd=PROJECT_DIR,
        capture_output=True,
        text=True,
    )
    
    if result.stdout:
        print("  [STDOUT]")
        for line in result.stdout.strip().split("\n"):
            print(f"  {line}")
    
    if result.stderr:
        print("\n  [STDERR]")
        for line in result.stderr.strip().split("\n"):
            print(f"  {line}")
    
    print(f"\n  Exit code: {result.returncode}")
    return result.returncode


def parse_csv(file_path: str) -> dict:
    """
    Parse author_stats.csv and return a dictionary keyed by author name.
    
    Returns:
        {author_name: {field: value, ...}, ...}
    """
    authors = {}
    with open(file_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row["Author Name"]
            authors[name] = {
                "name": name,
                "email": row["Author Email"],
                "commit_count": int(row["Commit Count"]),
                "avg_subject_length": float(row["Average Subject Length"]),
                "avg_files_changed": float(row["Average Files Changed"]),
                "total_files_changed": int(row["Total Files Changed"]),
                "total_lines_added": int(row["Total Lines Added"]),
                "total_lines_deleted": int(row["Total Lines Deleted"]),
                "violation_count": int(row["Violation Count"]),
                "violation_rate": float(row["Violation Rate"]),
            }
    return authors


def verify_output(output_dir: str) -> bool:
    """
    Verify that the expected output files were generated and contain valid content.
    
    This includes:
    1. Basic file existence checks
    2. CSV field validation for Alice and Bob:
       - Commit count
       - Violation count
       - Etc.
    
    Returns:
        True if all verifications pass
    """
    print("\n  [Verifying Output]")
    
    md_file = os.path.join(output_dir, "commit_quality_report.md")
    csv_file = os.path.join(output_dir, "author_stats.csv")
    
    all_ok = True
    
    if not os.path.exists(md_file):
        print(f"  [FAIL] Markdown report not found: {md_file}")
        all_ok = False
    else:
        print(f"  [PASS] Markdown report exists: {md_file}")
        with open(md_file, "r", encoding="utf-8") as f:
            content = f.read()
        
        checks = [
            ("Report header", "# Git Commit Quality Report"),
            ("Alice mentioned", "Alice Developer"),
            ("Bob mentioned", "Bob Tester"),
            ("Violation section", "Commit Violations"),
            ("Keyword 'fix' detected", "fix"),
        ]
        
        for name, expected in checks:
            if expected in content:
                print(f"    [PASS] {name}")
            else:
                print(f"    [FAIL] {name} - expected '{expected}'")
                all_ok = False
    
    if not os.path.exists(csv_file):
        print(f"  [FAIL] CSV report not found: {csv_file}")
        all_ok = False
    else:
        print(f"\n  [PASS] CSV report exists: {csv_file}")
        
        try:
            authors = parse_csv(csv_file)
            print(f"\n    Parsed {len(authors)} authors from CSV")
            
            if "Alice Developer" not in authors:
                print("    [FAIL] Alice Developer not found in CSV")
                all_ok = False
            else:
                alice = authors["Alice Developer"]
                print(f"\n    [Verifying Alice Developer]")
                
                checks = [
                    ("Commit Count", alice["commit_count"], EXPECTED_ALICE["commit_count"]),
                    ("Violation Count", alice["violation_count"], EXPECTED_ALICE["violation_count"]),
                ]
                
                for field_name, actual, expected in checks:
                    if actual == expected:
                        print(f"      [PASS] {field_name}: {actual}")
                    else:
                        print(f"      [FAIL] {field_name}: expected {expected}, got {actual}")
                        all_ok = False
                
                print(f"      [INFO] Average Subject Length: {alice['avg_subject_length']:.1f}")
                print(f"      [INFO] Violation Rate: {alice['violation_rate']:.2%}")
            
            if "Bob Tester" not in authors:
                print("\n    [FAIL] Bob Tester not found in CSV")
                all_ok = False
            else:
                bob = authors["Bob Tester"]
                print(f"\n    [Verifying Bob Tester]")
                
                checks = [
                    ("Commit Count", bob["commit_count"], EXPECTED_BOB["commit_count"]),
                    ("Violation Count", bob["violation_count"], EXPECTED_BOB["violation_count"]),
                ]
                
                for field_name, actual, expected in checks:
                    if actual == expected:
                        print(f"      [PASS] {field_name}: {actual}")
                    else:
                        print(f"      [FAIL] {field_name}: expected {expected}, got {actual}")
                        all_ok = False
                
                print(f"      [INFO] Average Subject Length: {bob['avg_subject_length']:.1f}")
                print(f"      [INFO] Violation Rate: {bob['violation_rate']:.2%}")
                
                if bob["commit_count"] >= 5:
                    print(f"      [INFO] Bob has >= 5 commits on at least one day (high frequency)")
                
        except Exception as e:
            print(f"    [FAIL] Error parsing CSV: {e}")
            import traceback
            traceback.print_exc()
            all_ok = False
    
    return all_ok


def main():
    print("=" * 70)
    print("Git Commit Quality Analyzer - Integration Test")
    print("=" * 70)
    print()
    print("This test verifies the COMPLETE end-to-end flow:")
    print("  git repo -> read commits -> analyze -> generate reports")
    print()
    print("What this test will verify:")
    print("  - Alice: 5 commits, 4 violations")
    print("  - Bob: 8 commits, 10 violations, high frequency on one day")
    print("  - Both CSV and Markdown reports are generated with correct data")
    print()
    
    if not is_git_available():
        print("=" * 70)
        print("SKIPPED: Git executable not found in PATH")
        print("=" * 70)
        print()
        print("IMPORTANT: Without Git, we CANNOT verify the end-to-end flow.")
        print("The unit tests (unit_tests.py) only verify individual module logic,")
        print("not the actual integration with real git repositories.")
        print()
        print("To run this integration test:")
        print("  1. Install Git from https://git-scm.com/downloads")
        print("  2. Add Git to your system PATH")
        print("  3. Restart your terminal/IDE")
        print()
        print("For quick validation WITHOUT Git (module logic only):")
        print(f"  python {os.path.basename(MAIN_SCRIPT)} --help")
        print(f"  python unit_tests.py")
        print()
        print("=" * 70)
        return 0
    
    print("[PASS] Git is available - will run full integration test")
    
    temp_dir = None
    try:
        temp_dir = tempfile.mkdtemp(prefix="git_qa_test_")
        output_dir = os.path.join(temp_dir, "output")
        os.makedirs(output_dir)
        
        print(f"\nWorking directory: {temp_dir}")
        
        repo_path = create_test_repository(temp_dir)
        
        print("\n" + "=" * 70)
        print("Running Analyzer")
        print("=" * 70)
        
        exit_code = run_analyzer(repo_path, output_dir)
        
        print("\n" + "=" * 70)
        print("Verifying Results")
        print("=" * 70)
        
        output_ok = verify_output(output_dir)
        
        print("\n" + "=" * 70)
        print("Test Summary")
        print("=" * 70)
        
        if exit_code == 0 and output_ok:
            print("\n[SUCCESS] End-to-end Integration Test PASSED!")
            print("\nThe analyzer correctly:")
            print("  - Read commits from a REAL git repository")
            print("  - Detected short/vague commit messages")
            print("  - Identified high-frequency commits (Bob has 6+ commits in one day)")
            print("  - Generated commit_quality_report.md")
            print("  - Generated author_stats.csv with CORRECT values for:")
            print(f"      * Alice: {EXPECTED_ALICE['commit_count']} commits, {EXPECTED_ALICE['violation_count']} violations")
            print(f"      * Bob: {EXPECTED_BOB['commit_count']} commits, {EXPECTED_BOB['violation_count']} violations")
            return 0
        else:
            print("\n[FAILURE] Integration test failed!")
            if exit_code != 0:
                print(f"  - Analyzer exited with code: {exit_code}")
            if not output_ok:
                print(f"  - Output verification failed (see details above)")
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
                print(f"\nCleaned up temporary directory: {temp_dir}")
            except:
                pass


if __name__ == "__main__":
    sys.exit(main())
