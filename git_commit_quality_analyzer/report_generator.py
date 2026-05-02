import csv
from typing import Dict, List, Any
from datetime import datetime
from statistics import AuthorStatistics, StatisticsAnalyzer
from config import OUTPUT_FILES


class ReportGenerator:
    def __init__(self, output_dir: str = "."):
        self.output_dir = output_dir

    def generate_markdown_report(
        self,
        author_stats: Dict[str, AuthorStatistics],
        overall_stats: Dict[str, Any],
        high_freq_authors: Dict[str, List[Dict[str, Any]]],
    ) -> str:
        lines = []
        lines.append("# Git Commit Quality Report")
        lines.append("")
        lines.append(f"Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")

        lines.append("## Overview")
        lines.append("")
        lines.append(f"- **Total Commits**: {overall_stats['total_commits']}")
        lines.append(f"- **Total Authors**: {overall_stats['total_authors']}")
        lines.append(f"- **Total Violations**: {overall_stats['total_violations']}")
        lines.append(f"- **Violation Rate**: {overall_stats['violation_rate']:.2%}")
        lines.append(f"- **Average Subject Length**: {overall_stats['avg_subject_length']:.1f} chars")
        lines.append("")

        lines.append("## Author Statistics")
        lines.append("")
        lines.append("| Author | Commits | Avg Subject Length | Avg Files Changed | Violations | Violation Rate |")
        lines.append("|--------|---------|-------------------|-------------------|------------|----------------|")

        sorted_authors = sorted(
            author_stats.items(),
            key=lambda x: x[1].commit_count,
            reverse=True,
        )

        for (name, email), stat in sorted_authors:
            lines.append(
                f"| {name} ({email}) | {stat.commit_count} | {stat.avg_subject_length:.1f} | {stat.avg_files_changed:.1f} | {len(stat.violations)} | {stat.violation_rate:.2%} |"
            )
        lines.append("")

        if high_freq_authors:
            lines.append("## High Frequency Commits")
            lines.append("")
            lines.append(
                "Commits per day exceeding threshold may indicate improper commit practices."
            )
            lines.append("")

            for author, days in high_freq_authors.items():
                lines.append(f"### {author}")
                lines.append("")
                lines.append("| Date | Commit Count |")
                lines.append("|------|--------------|")
                for day_info in days:
                    lines.append(f"| {day_info['date']} | {day_info['count']} |")
                lines.append("")

        has_violations = any(len(s.violations) > 0 for s in author_stats.values())
        if has_violations:
            lines.append("## Commit Violations")
            lines.append("")

            for (name, email), stat in sorted_authors:
                if stat.violations:
                    lines.append(f"### {name} ({email})")
                    lines.append("")
                    lines.append("| Severity | Rule | Description | Commit Hash | Subject |")
                    lines.append("|----------|------|-------------|-------------|---------|")

                    for violation in stat.violations:
                        short_hash = violation.commit_hash[:8]
                        lines.append(
                            f"| {violation.severity.value} | {violation.rule_id} | {violation.description} | {short_hash} | {violation.subject} |"
                        )
                    lines.append("")

        return "\n".join(lines)

    def generate_csv_report(
        self, author_stats: Dict[str, AuthorStatistics]
    ) -> str:
        lines = []

        header = [
            "Author Name",
            "Author Email",
            "Commit Count",
            "Average Subject Length",
            "Average Files Changed",
            "Total Files Changed",
            "Total Lines Added",
            "Total Lines Deleted",
            "Violation Count",
            "Violation Rate",
        ]
        lines.append(",".join(header))

        sorted_authors = sorted(
            author_stats.items(),
            key=lambda x: x[1].commit_count,
            reverse=True,
        )

        for (name, email), stat in sorted_authors:
            row = [
                name,
                email,
                str(stat.commit_count),
                f"{stat.avg_subject_length:.1f}",
                f"{stat.avg_files_changed:.1f}",
                str(stat.total_files_changed),
                str(stat.total_lines_added),
                str(stat.total_lines_deleted),
                str(len(stat.violations)),
                f"{stat.violation_rate:.4f}",
            ]
            lines.append(",".join(row))

        return "\n".join(lines)

    def save_reports(
        self,
        author_stats: Dict[str, AuthorStatistics],
        overall_stats: Dict[str, Any],
        high_freq_authors: Dict[str, List[Dict[str, Any]]],
    ) -> tuple:
        import os

        md_content = self.generate_markdown_report(
            author_stats, overall_stats, high_freq_authors
        )
        csv_content = self.generate_csv_report(author_stats)

        md_path = os.path.join(self.output_dir, OUTPUT_FILES["markdown"])
        csv_path = os.path.join(self.output_dir, OUTPUT_FILES["csv"])

        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md_content)

        with open(csv_path, "w", encoding="utf-8", newline="") as f:
            f.write(csv_content)

        return md_path, csv_path
