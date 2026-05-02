#!/usr/bin/env python3
"""
Git Commit Quality Analyzer - A tool for analyzing git commit quality
"""

import argparse
import os
import sys
from datetime import datetime

from git_reader import GitReader
from statistics import StatisticsAnalyzer
from report_generator import ReportGenerator
from config import RULES


def parse_args():
    parser = argparse.ArgumentParser(
        description="Git Commit Quality Analyzer - Analyze git repository commit quality"
    )
    parser.add_argument(
        "-p",
        "--path",
        default=".",
        help="Path to git repository (default: current directory)",
    )
    parser.add_argument(
        "-s",
        "--since",
        help="Analyze commits since specified date (e.g., '2024-01-01' or '1 month ago')",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=".",
        help="Output directory for reports (default: current directory)",
    )
    parser.add_argument(
        "--min-subject-length",
        type=int,
        default=RULES["min_subject_length"],
        help=f"Minimum commit subject length (default: {RULES['min_subject_length']})",
    )
    parser.add_argument(
        "--high-freq-threshold",
        type=int,
        default=RULES["high_frequency_threshold"],
        help=f"High frequency commits threshold per day (default: {RULES['high_frequency_threshold']})",
    )
    parser.add_argument(
        "--ci",
        action="store_true",
        help="CI mode - exit with non-zero code if violations detected",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Verbose output",
    )

    return parser.parse_args()


def main():
    args = parse_args()

    repo_path = os.path.abspath(args.path)
    output_dir = os.path.abspath(args.output)

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    custom_rules = RULES.copy()
    custom_rules["min_subject_length"] = args.min_subject_length
    custom_rules["high_frequency_threshold"] = args.high_freq_threshold

    if args.verbose:
        print(f"Repository: {repo_path}")
        print(f"Output directory: {output_dir}")
        print(f"Rules: {custom_rules}")
        print()

    try:
        if args.verbose:
            print("Reading git commits...")

        reader = GitReader(repo_path)
        commits = reader.get_commits(since=args.since)

        if not commits:
            print("No commits found.")
            return 0

        if args.verbose:
            print(f"Found {len(commits)} commits")
            print("Analyzing statistics...")

        analyzer = StatisticsAnalyzer(custom_rules)
        author_stats = analyzer.analyze(commits)
        overall_stats = analyzer.get_overall_statistics(commits, author_stats)
        high_freq_authors = analyzer.get_high_frequency_authors(author_stats)

        if args.verbose:
            print("Generating reports...")

        generator = ReportGenerator(output_dir)
        md_path, csv_path = generator.save_reports(
            author_stats, overall_stats, high_freq_authors
        )

        print()
        print("=" * 50)
        print("Git Commit Quality Analysis Completed")
        print("=" * 50)
        print()
        print(f"Total commits analyzed: {overall_stats['total_commits']}")
        print(f"Total authors: {overall_stats['total_authors']}")
        print(f"Violation rate: {overall_stats['violation_rate']:.2%}")
        print()
        print(f"Reports generated:")
        print(f"  - Markdown: {md_path}")
        print(f"  - CSV: {csv_path}")
        print()

        if args.ci and overall_stats["total_violations"] > 0:
            print(f"CI mode: Found {overall_stats['total_violations']} violations, exiting with code 1")
            return 1

        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
