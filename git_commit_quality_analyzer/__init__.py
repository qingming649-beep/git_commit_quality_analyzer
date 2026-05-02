"""Git Commit Quality Analyzer - A modular tool for analyzing git commit quality.

Modules:
    git_reader: Reading git commit history
    rule_detector: Quality rule detection for commits
    statistics: Statistical analysis of commit data
    report_generator: Report generation in markdown and CSV formats
    config: Configuration settings

Usage:
    python main.py --path /path/to/repo --output /path/to/output

For CI:
    python main.py --path /path/to/repo --ci
"""

__version__ = "1.0.0"
__author__ = "Git Commit Quality Analyzer Team"

from .git_reader import GitReader, CommitInfo
from .rule_detector import RuleDetector, RuleViolation, RuleSeverity
from .statistics import StatisticsAnalyzer, AuthorStatistics
from .report_generator import ReportGenerator
from .config import RULES, OUTPUT_FILES

__all__ = [
    "GitReader",
    "CommitInfo",
    "RuleDetector",
    "RuleViolation",
    "RuleSeverity",
    "StatisticsAnalyzer",
    "AuthorStatistics",
    "ReportGenerator",
    "RULES",
    "OUTPUT_FILES",
]
