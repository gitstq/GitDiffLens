"""
Impact analysis engine - measures change impact and risk levels.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from .parser import DiffFile, DiffResult, ChangeType
from .classifier import ClassificationResult, CommitCategory


class RiskLevel(Enum):
    """Risk levels for changes."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ImpactZone(Enum):
    """Areas of codebase impact."""
    CORE_LOGIC = "core_logic"
    API_SURFACE = "api_surface"
    DATA_MODEL = "data_model"
    CONFIGURATION = "configuration"
    TESTS = "tests"
    DOCUMENTATION = "documentation"
    DEPENDENCIES = "dependencies"
    INFRASTRUCTURE = "infrastructure"
    UI_FRONTEND = "ui_frontend"
    UNKNOWN = "unknown"


# File patterns for impact zone detection
IMPACT_ZONE_PATTERNS = {
    ImpactZone.CORE_LOGIC: [
        "src/", "lib/", "core/", "internal/", "pkg/",
        "app/", "main.", "index.", "app.",
    ],
    ImpactZone.API_SURFACE: [
        "api/", "routes/", "handlers/", "controllers/",
        "endpoints/", "views/", "middleware/",
    ],
    ImpactZone.DATA_MODEL: [
        "models/", "schemas/", "entities/", "db/",
        "migrations/", "database/", "dao/", "repository/",
    ],
    ImpactZone.CONFIGURATION: [
        "config/", "settings/", ".env", "conf/",
        "properties", "application.",
    ],
    ImpactZone.TESTS: [
        "tests/", "test/", "spec/", "__tests__/",
    ],
    ImpactZone.DOCUMENTATION: [
        "docs/", "doc/", "README", "CHANGELOG",
        "LICENSE", "CONTRIBUTING", "examples/",
    ],
    ImpactZone.DEPENDENCIES: [
        "package.json", "requirements.txt", "Pipfile",
        "Cargo.toml", "go.mod", "pom.xml", "build.gradle",
        "Gemfile", "composer.json", "pyproject.toml",
        "setup.py", "setup.cfg",
    ],
    ImpactZone.INFRASTRUCTURE: [
        "Dockerfile", "docker-compose", ".github/",
        ".gitlab-ci", "Makefile", "deploy/", "k8s/",
        "helm/", "terraform/", ".circleci/",
    ],
    ImpactZone.UI_FRONTEND: [
        "components/", "pages/", "views/", "templates/",
        "static/", "public/", "assets/", "styles/",
        "hooks/", "store/", "redux/",
    ],
}

# High-risk file patterns
HIGH_RISK_PATTERNS = [
    "auth", "login", "password", "secret", "token",
    "payment", "billing", "checkout", "order",
    "security", "permission", "role", "access",
    "database", "migration", "schema",
    "config", "setting", "env",
    "main.", "index.", "app.", "server.",
    "router", "middleware",
]

# Sensitive file extensions
SENSITIVE_EXTENSIONS = [
    "env", "key", "pem", "p12", "pfx", "jks",
    "credentials", "secret",
]


@dataclass
class FileImpact:
    """Impact analysis for a single file."""
    file: DiffFile
    risk_level: RiskLevel
    impact_zones: list
    risk_score: float
    is_sensitive: bool = False
    reasons: list = None

    def __post_init__(self):
        if self.reasons is None:
            self.reasons = []


@dataclass
class ImpactResult:
    """Complete impact analysis result."""
    files: list = None
    overall_risk: RiskLevel = RiskLevel.LOW
    overall_score: float = 0.0
    affected_zones: list = None
    sensitive_files: list = None
    recommendations: list = None

    def __post_init__(self):
        if self.files is None:
            self.files = []
        if self.affected_zones is None:
            self.affected_zones = []
        if self.sensitive_files is None:
            self.sensitive_files = []
        if self.recommendations is None:
            self.recommendations = []


class ImpactAnalyzer:
    """Analyzes the impact and risk of git changes."""

    def __init__(self):
        self._compiled_zone_patterns = {}
        for zone, patterns in IMPACT_ZONE_PATTERNS.items():
            self._compiled_zone_patterns[zone] = [
                p.lower() for p in patterns
            ]
        self._compiled_risk_patterns = [
            p.lower() for p in HIGH_RISK_PATTERNS
        ]

    def analyze(
        self,
        diff_result: DiffResult,
        classification: Optional[ClassificationResult] = None,
    ) -> ImpactResult:
        """Perform impact analysis on a diff result."""
        result = ImpactResult()
        total_score = 0.0

        for diff_file in diff_result.files:
            impact = self._analyze_file(diff_file)
            result.files.append(impact)
            total_score += impact.risk_score

            # Track affected zones
            for zone in impact.impact_zones:
                if zone not in result.affected_zones:
                    result.affected_zones.append(zone)

            # Track sensitive files
            if impact.is_sensitive:
                result.sensitive_files.append(diff_file.display_path)

        # Calculate overall risk
        if diff_result.files:
            result.overall_score = total_score / len(diff_result.files)
            result.overall_risk = self._score_to_risk(result.overall_score)

        # Generate recommendations
        result.recommendations = self._generate_recommendations(
            result, diff_result, classification
        )

        return result

    def _analyze_file(self, diff_file: DiffFile) -> FileImpact:
        """Analyze impact of a single file change."""
        score = 0.0
        reasons = []
        zones = []

        # Detect impact zones
        path = (diff_file.new_path or diff_file.old_path).lower()
        for zone, patterns in self._compiled_zone_patterns.items():
            for pattern in patterns:
                if pattern in path:
                    zones.append(zone)
                    break

        if not zones:
            zones.append(ImpactZone.UNKNOWN)

        # Check for sensitive files
        is_sensitive = self._check_sensitive(diff_file)
        if is_sensitive:
            score += 3.0
            reasons.append("Sensitive file detected (credentials/secrets)")

        # Risk based on change type
        type_scores = {
            ChangeType.ADDED: 0.5,
            ChangeType.MODIFIED: 1.0,
            ChangeType.DELETED: 1.5,
            ChangeType.RENAMED: 0.3,
            ChangeType.MODE_CHANGE: 0.2,
        }
        score += type_scores.get(diff_file.change_type, 0.5)

        # Risk based on high-risk patterns
        for pattern in self._compiled_risk_patterns:
            if pattern in path:
                score += 0.5
                reasons.append(f"High-risk area: {pattern}")
                break

        # Risk based on change size
        changes = diff_file.total_changes
        if changes > 100:
            score += 1.5
            reasons.append(f"Large change: {changes} lines")
        elif changes > 50:
            score += 1.0
            reasons.append(f"Medium change: {changes} lines")
        elif changes > 20:
            score += 0.5

        # Risk based on impact zones
        high_risk_zones = {
            ImpactZone.CORE_LOGIC, ImpactZone.API_SURFACE,
            ImpactZone.DATA_MODEL, ImpactZone.CONFIGURATION,
        }
        for zone in zones:
            if zone in high_risk_zones:
                score += 0.5
                reasons.append(f"Critical zone: {zone.value}")

        # Binary files are lower risk (usually assets)
        if diff_file.binary:
            score *= 0.3

        risk_level = self._score_to_risk(score)

        return FileImpact(
            file=diff_file,
            risk_level=risk_level,
            impact_zones=zones,
            risk_score=score,
            is_sensitive=is_sensitive,
            reasons=reasons,
        )

    def _check_sensitive(self, diff_file: DiffFile) -> bool:
        """Check if a file contains sensitive information."""
        path = (diff_file.new_path or diff_file.old_path).lower()

        # Check extension
        for ext in SENSITIVE_EXTENSIONS:
            if path.endswith(f".{ext}"):
                return True

        # Check filename patterns
        sensitive_names = [
            ".env", "credentials", "secret", "private",
            "id_rsa", "id_dsa", "id_ed25519",
        ]
        for name in sensitive_names:
            if name in path:
                return True

        # Check content for potential secrets
        secret_patterns = [
            "password", "secret_key", "api_key", "private_key",
            "access_token", "auth_token", "bearer",
        ]
        for hunk in diff_file.hunks:
            for line in hunk.lines:
                if line.line_type.value == "addition":
                    content_lower = line.content.lower()
                    for pattern in secret_patterns:
                        if pattern in content_lower and (
                            "=" in line.content or ":" in line.content
                        ):
                            return True

        return False

    def _score_to_risk(self, score: float) -> RiskLevel:
        """Convert numeric score to risk level."""
        if score >= 3.0:
            return RiskLevel.CRITICAL
        elif score >= 2.0:
            return RiskLevel.HIGH
        elif score >= 1.0:
            return RiskLevel.MEDIUM
        return RiskLevel.LOW

    def _generate_recommendations(
        self,
        impact: ImpactResult,
        diff: DiffResult,
        classification: Optional[ClassificationResult],
    ) -> list:
        """Generate actionable recommendations based on impact analysis."""
        recs = []

        # Large change warning
        if diff.total_changes > 200:
            recs.append(
                "Consider splitting this into smaller, focused commits "
                f"({diff.total_changes} total changes)"
            )

        # Sensitive file warning
        if impact.sensitive_files:
            recs.append(
                f"Review sensitive files carefully: {', '.join(impact.sensitive_files[:3])}"
            )

        # Missing tests
        if ImpactZone.TESTS not in impact.affected_zones:
            if ImpactZone.CORE_LOGIC in impact.affected_zones:
                recs.append(
                    "Core logic changes detected but no test files modified - "
                    "consider adding/updating tests"
                )

        # High risk warning
        if impact.overall_risk in (RiskLevel.HIGH, RiskLevel.CRITICAL):
            recs.append(
                f"High overall risk score ({impact.overall_score:.1f}) - "
                "recommend thorough code review"
            )

        # Deleted files warning
        deleted = diff.deleted_files
        if len(deleted) > 3:
            recs.append(
                f"Multiple files deleted ({len(deleted)}) - "
                "verify no unintended deletions"
            )

        # Binary files
        if diff.binary_files:
            recs.append(
                f"{len(diff.binary_files)} binary file(s) changed - "
                "consider using Git LFS for large binaries"
            )

        # Classification-based recommendations
        if classification:
            if classification.primary_category == CommitCategory.FIX:
                recs.append(
                    "Bug fix detected - consider adding a regression test"
                )
            elif classification.primary_category == CommitCategory.FEAT:
                recs.append(
                    "New feature detected - ensure documentation is updated"
                )
            elif classification.primary_category == CommitCategory.PERF:
                recs.append(
                    "Performance change detected - include benchmark results"
                )

        return recs
