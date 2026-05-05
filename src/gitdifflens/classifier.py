"""
Smart change classification engine - auto-detects conventional commit types.
"""

import re
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from .parser import DiffFile, DiffResult, ChangeType


class CommitCategory(Enum):
    """Conventional commit categories."""
    FEAT = "feat"
    FIX = "fix"
    DOCS = "docs"
    STYLE = "style"
    REFACTOR = "refactor"
    PERF = "perf"
    TEST = "test"
    BUILD = "build"
    CI = "ci"
    CHORE = "chore"
    REVERT = "revert"
    SECURITY = "security"
    UNKNOWN = "unknown"


# File path patterns for category detection
CATEGORY_PATTERNS = {
    CommitCategory.DOCS: [
        r"\.md$", r"\.rst$", r"\.txt$", r"\.adoc$", r"\.asciidoc$",
        r"docs?/", r"README", r"CHANGELOG", r"LICENSE", r"COPYING",
        r"CONTRIBUTING", r"AUTHORS", r"NEWS$", r"HISTORY$",
        r"tox\.ini$", r"readthedocs",
    ],
    CommitCategory.TEST: [
        r"tests?/", r"spec/", r"__tests__/", r"_test\.py$",
        r"_test\.js$", r"\.test\.py$", r"\.test\.js$", r"\.spec\.py$",
        r"\.spec\.js$", r"test_", r"_spec\.py$", r"_spec\.js$",
        r"conftest\.py$", r"pytest\.ini$", r"jest\.config",
        r"coverage/", r".coveragerc", r".codecov",
    ],
    CommitCategory.BUILD: [
        r"Makefile$", r"CMakeLists\.txt$", r"\.cmake$",
        r"build\.gradle", r"pom\.xml$", r"setup\.py$",
        r"setup\.cfg$", r"pyproject\.toml$", r"Cargo\.toml$",
        r"package\.json$", r"package-lock\.json$",
        r"yarn\.lock$", r"pnpm-lock\.yaml$",
        r"\.dll$", r"\.so$", r"\.dylib$", r"\.a$",
        r"dist/", r"build/", r"out/", r"target/",
    ],
    CommitCategory.CI: [
        r"\.github/workflows/", r"\.gitlab-ci\.yml$",
        r"\.travis\.yml$", r"Jenkinsfile$", r"\.circleci/",
        r"azure-pipelines", r"bitbucket-pipelines",
        r"\.drone\.yml$", r"\.woodpecker",
    ],
    CommitCategory.STYLE: [
        r"\.prettierrc", r"\.eslintrc", r"\.stylelintrc",
        r"\.editorconfig$", r"\.css$", r"\.scss$", r"\.less$",
        r"tailwind\.config", r"postcss\.config",
    ],
    CommitCategory.SECURITY: [
        r"security/", r"\.security", r"SECURITY\.md$",
        r"vuln", r"cve", r"audit",
    ],
}

# Content patterns for category detection
CONTENT_PATTERNS = {
    CommitCategory.FIX: [
        r"fix", r"bug", r"issue", r"error", r"crash", r"patch",
        r"broken", r"regression", r"resolve", r"hotfix",
    ],
    CommitCategory.FEAT: [
        r"add", r"new", r"implement", r"support", r"feature",
        r"introduce", r"enable", r"create",
    ],
    CommitCategory.PERF: [
        r"optim", r"speed", r"fast", r"slow", r"performance",
        r"cach", r"lazy", r"async", r"concurrent", r"parallel",
    ],
    CommitCategory.REFACTOR: [
        r"refactor", r"clean", r"simplif", r"restructure",
        r"reorganize", r"rework", r"rewrite", r"extract",
        r"move", r"rename",
    ],
    CommitCategory.SECURITY: [
        r"vulnerability", r"xss", r"injection", r"sqli",
        r"csrf", r"auth", r"permission", r"sanitize",
        r"escap", r"encrypt", r"hash",
    ],
}

# Language categories based on file extensions
LANGUAGE_MAP = {
    "py": "Python", "js": "JavaScript", "ts": "TypeScript",
    "jsx": "React JSX", "tsx": "React TSX", "vue": "Vue",
    "java": "Java", "kt": "Kotlin", "scala": "Scala",
    "go": "Go", "rs": "Rust", "c": "C", "cpp": "C++",
    "h": "C/C++ Header", "cs": "C#", "rb": "Ruby",
    "php": "PHP", "swift": "Swift", "m": "Objective-C",
    "sh": "Shell", "bash": "Bash", "zsh": "Zsh",
    "sql": "SQL", "html": "HTML", "css": "CSS",
    "scss": "SCSS", "less": "LESS", "json": "JSON",
    "yaml": "YAML", "yml": "YAML", "toml": "TOML",
    "xml": "XML", "md": "Markdown", "rst": "reStructuredText",
    "dockerfile": "Dockerfile", "tf": "Terraform",
    "lua": "Lua", "r": "R", "dart": "Dart",
    "ex": "Elixir", "exs": "Elixir", "erl": "Erlang",
    "hs": "Haskell", "ml": "OCaml", "clj": "Clojure",
    "vim": "VimScript", "proto": "Protocol Buffers",
    "graphql": "GraphQL", "gql": "GraphQL",
}


@dataclass
class FileClassification:
    """Classification result for a single file."""
    file: DiffFile
    category: CommitCategory
    confidence: float
    language: str = ""
    reason: str = ""


@dataclass
class ClassificationResult:
    """Complete classification result for a diff."""
    files: list = None
    categories: dict = None
    primary_category: CommitCategory = CommitCategory.UNKNOWN
    confidence: float = 0.0
    languages: dict = None
    scope: str = ""

    def __post_init__(self):
        if self.files is None:
            self.files = []
        if self.categories is None:
            self.categories = {}
        if self.languages is None:
            self.languages = {}


class ChangeClassifier:
    """Classifies git changes into conventional commit categories."""

    def __init__(self):
        self._compiled_path_patterns = {}
        for cat, patterns in CATEGORY_PATTERNS.items():
            self._compiled_path_patterns[cat] = [
                re.compile(p, re.IGNORECASE) for p in patterns
            ]
        self._compiled_content_patterns = {}
        for cat, patterns in CONTENT_PATTERNS.items():
            self._compiled_content_patterns[cat] = [
                re.compile(p, re.IGNORECASE) for p in patterns
            ]

    def classify(self, diff_result: DiffResult) -> ClassificationResult:
        """Classify all files in a diff result."""
        result = ClassificationResult()
        category_scores = {}

        for diff_file in diff_result.files:
            classification = self._classify_file(diff_file)
            result.files.append(classification)

            # Track language stats
            lang = classification.language
            if lang:
                result.languages[lang] = result.languages.get(lang, 0) + 1

            # Track category scores
            cat = classification.category
            if cat != CommitCategory.UNKNOWN:
                category_scores[cat] = (
                    category_scores.get(cat, 0) + classification.confidence
                )

        # Determine primary category
        if category_scores:
            result.primary_category = max(
                category_scores, key=category_scores.get
            )
            result.confidence = category_scores[result.primary_category] / len(
                diff_result.files
            ) if diff_result.files else 0

        result.categories = category_scores
        result.scope = self._detect_scope(diff_result)

        return result

    def _classify_file(self, diff_file: DiffFile) -> FileClassification:
        """Classify a single file change."""
        path = diff_file.display_path
        scores = {}

        # Check path-based patterns
        for cat, patterns in self._compiled_path_patterns.items():
            for pattern in patterns:
                if pattern.search(path):
                    scores[cat] = scores.get(cat, 0) + 0.8

        # Check content-based patterns (from added lines)
        for hunk in diff_file.hunks:
            for line in hunk.lines:
                if line.line_type.value == "addition":
                    content = line.content.lower()
                    for cat, patterns in self._compiled_content_patterns.items():
                        for pattern in patterns:
                            if pattern.search(content):
                                scores[cat] = scores.get(cat, 0) + 0.3

        # Special handling for deleted files
        if diff_file.change_type == ChangeType.DELETED:
            if not scores:
                scores[CommitCategory.CHORE] = 0.5

        # Determine best category
        if scores:
            best_cat = max(scores, key=scores.get)
            confidence = min(scores[best_cat] / 2.0, 1.0)
        else:
            best_cat = CommitCategory.UNKNOWN
            confidence = 0.0

        # Detect language
        language = LANGUAGE_MAP.get(diff_file.extension, diff_file.extension.upper() if diff_file.extension else "Unknown")

        # Generate reason
        reason = self._generate_reason(diff_file, best_cat)

        return FileClassification(
            file=diff_file,
            category=best_cat,
            confidence=confidence,
            language=language,
            reason=reason,
        )

    def _detect_scope(self, diff_result: DiffResult) -> str:
        """Detect the scope/area of changes."""
        paths = []
        for f in diff_result.files:
            path = f.new_path or f.old_path
            parts = path.split("/")
            if len(parts) > 1:
                paths.append(parts[0])
            else:
                paths.append("root")

        if not paths:
            return ""

        # Find common prefix
        common = paths[0]
        for path in paths[1:]:
            while not path.startswith(common):
                common = common[:-1]
                if not common:
                    return ""

        return common if common else ""

    def _generate_reason(self, diff_file: DiffFile, category: CommitCategory) -> str:
        """Generate a human-readable reason for classification."""
        reasons = {
            CommitCategory.FEAT: f"New feature detected in {diff_file.display_path}",
            CommitCategory.FIX: f"Bug fix pattern detected in {diff_file.display_path}",
            CommitCategory.DOCS: f"Documentation change in {diff_file.display_path}",
            CommitCategory.STYLE: f"Style/formatting change in {diff_file.display_path}",
            CommitCategory.REFACTOR: f"Code refactoring in {diff_file.display_path}",
            CommitCategory.PERF: f"Performance optimization in {diff_file.display_path}",
            CommitCategory.TEST: f"Test file change: {diff_file.display_path}",
            CommitCategory.BUILD: f"Build/dependency change in {diff_file.display_path}",
            CommitCategory.CI: f"CI/CD configuration change: {diff_file.display_path}",
            CommitCategory.CHORE: f"Maintenance change in {diff_file.display_path}",
            CommitCategory.SECURITY: f"Security-related change in {diff_file.display_path}",
            CommitCategory.REVERT: f"Reverted change in {diff_file.display_path}",
            CommitCategory.UNKNOWN: f"Unclassified change in {diff_file.display_path}",
        }
        return reasons.get(category, reasons[CommitCategory.UNKNOWN])
