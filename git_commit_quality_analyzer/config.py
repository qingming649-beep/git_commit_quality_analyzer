GIT_LOG_FORMAT = "%H|%an|%ae|%at|%s"

RULES = {
    "min_subject_length": 10,
    "bad_keywords": [
        "fix",
        "update",
        "temp",
        "tmp",
        "test",
        "wip",
        "commit",
        "done",
        "todo",
    ],
    "bad_keyword_max_length": 25,
    "high_frequency_threshold": 5,
}

OUTPUT_FILES = {
    "markdown": "commit_quality_report.md",
    "csv": "author_stats.csv",
}
