"""
Output formatters - generate output in multiple formats (terminal, markdown, JSON).
"""

import json
import os
from typing import Optional

from .parser import DiffResult, ChangeType
from .classifier import ClassificationResult, CommitCategory
from .analyzer import ImpactResult, RiskLevel


class TerminalFormatter:
    """Formats output for terminal display with colors."""

    # ANSI color codes
    COLORS = {
        "reset": "\033[0m",
        "bold": "\033[1m",
        "dim": "\033[2m",
        "red": "\033[31m",
        "green": "\033[32m",
        "yellow": "\033[33m",
        "blue": "\033[34m",
        "magenta": "\033[35m",
        "cyan": "\033[36m",
        "white": "\033[37m",
        "bg_red": "\033[41m",
        "bg_green": "\033[42m",
        "bg_yellow": "\033[43m",
        "bg_blue": "\033[44m",
    }

    RISK_COLORS = {
        RiskLevel.LOW: "green",
        RiskLevel.MEDIUM: "yellow",
        RiskLevel.HIGH: "red",
        RiskLevel.CRITICAL: ("bg_red", "white"),
    }

    CHANGE_COLORS = {
        ChangeType.ADDED: "green",
        ChangeType.MODIFIED: "blue",
        ChangeType.DELETED: "red",
        ChangeType.RENAMED: "magenta",
        ChangeType.COPIED: "cyan",
        ChangeType.MODE_CHANGE: "yellow",
    }

    CATEGORY_ICONS = {
        CommitCategory.FEAT: "✨",
        CommitCategory.FIX: "🔧",
        CommitCategory.DOCS: "📝",
        CommitCategory.STYLE: "🎨",
        CommitCategory.REFACTOR: "♻️",
        CommitCategory.PERF: "⚡",
        CommitCategory.TEST: "🧪",
        CommitCategory.BUILD: "📦",
        CommitCategory.CI: "🔄",
        CommitCategory.CHORE: "🧹",
        CommitCategory.REVERT: "⏪",
        CommitCategory.SECURITY: "🔒",
        CommitCategory.UNKNOWN: "❓",
    }

    def __init__(self, no_color: bool = False):
        self.no_color = no_color
        if no_color:
            self.COLORS = {k: "" for k in self.COLORS}

    def _c(self, text: str, *color_keys) -> str:
        """Apply color(s) to text."""
        result = text
        for key in reversed(color_keys):
            color = self.COLORS.get(key, "")
            if isinstance(color, tuple):
                color = "".join(self.COLORS.get(c, "") for c in color)
            result = f"{color}{result}"
        return f"{result}{self.COLORS['reset']}"

    def format_summary(
        self,
        diff: DiffResult,
        classification: ClassificationResult,
        impact: ImpactResult,
    ) -> str:
        """Format complete summary for terminal."""
        lines = []

        # Header
        lines.append("")
        lines.append(self._c("  ╔══════════════════════════════════════════════╗", "bold", "cyan"))
        lines.append(self._c("  ║", "bold", "cyan") + self._c("       🔍 GitDiffLens - Change Summary       ", "bold", "white") + self._c("║", "bold", "cyan"))
        lines.append(self._c("  ╚══════════════════════════════════════════════╝", "bold", "cyan"))
        lines.append("")

        # Overview stats
        lines.append(self._c("  📊 Overview", "bold"))
        lines.append(f"  {'─' * 46}")
        lines.append(f"  Files changed:  {self._c(str(diff.files_count), 'bold', 'white')}")
        lines.append(f"  Lines added:    {self._c(f'+{diff.total_added}', 'green')}")
        lines.append(f"  Lines deleted:  {self._c(f'-{diff.total_deleted}', 'red')}")
        lines.append(f"  Total changes:  {self._c(str(diff.total_changes), 'bold')}")
        lines.append("")

        # Change type breakdown
        lines.append(self._c("  📁 Change Types", "bold"))
        lines.append(f"  {'─' * 46}")
        type_icons = {
            ChangeType.ADDED: ("➕", "green"),
            ChangeType.MODIFIED: ("✏️", "blue"),
            ChangeType.DELETED: ("🗑️", "red"),
            ChangeType.RENAMED: ("📝", "magenta"),
            ChangeType.BINARY: ("📦", "yellow"),
        }
        for ct, (icon, color) in type_icons.items():
            count = len([f for f in diff.files if f.change_type == ct])
            if count > 0:
                lines.append(f"  {icon} {ct.value.capitalize():<12} {self._c(str(count), color)}")
        lines.append("")

        # Classification
        cat = classification.primary_category
        icon = self.CATEGORY_ICONS.get(cat, "❓")
        lines.append(self._c("  🏷️  Classification", "bold"))
        lines.append(f"  {'─' * 46}")
        lines.append(f"  {icon} Primary: {self._c(cat.value.upper(), 'bold', 'cyan')} "
                      f"({classification.confidence:.0%} confidence)")
        if classification.scope:
            lines.append(f"  🎯 Scope:   {self._c(classification.scope, 'bold')}")
        lines.append("")

        # Language breakdown
        if classification.languages:
            lines.append(self._c("  💻 Languages", "bold"))
            lines.append(f"  {'─' * 46}")
            sorted_langs = sorted(
                classification.languages.items(), key=lambda x: -x[1]
            )
            max_name_len = max(len(name) for name, _ in sorted_langs) if sorted_langs else 0
            for lang, count in sorted_langs:
                bar_len = min(int(count / max(c for _, c in sorted_langs) * 20), 20)
                bar = self._c("█" * bar_len, "cyan") + self._c("░" * (20 - bar_len), "dim")
                lines.append(f"  {lang:<{max_name_len}} {bar} {count}")
            lines.append("")

        # Risk assessment
        risk = impact.overall_risk
        risk_color = self.RISK_COLORS.get(risk, "white")
        if isinstance(risk_color, tuple):
            risk_color = risk_color[0]
        lines.append(self._c("  ⚠️  Risk Assessment", "bold"))
        lines.append(f"  {'─' * 46}")
        lines.append(f"  Overall Risk:  {self._c(risk.value.upper(), 'bold', risk_color)} "
                      f"({impact.overall_score:.1f})")
        if impact.affected_zones:
            zones_str = ", ".join(z.value for z in impact.affected_zones[:5])
            lines.append(f"  Impact Zones:  {self._c(zones_str, 'dim')}")
        if impact.sensitive_files:
            lines.append(f"  🔒 Sensitive:  {self._c(str(len(impact.sensitive_files)), 'yellow')} file(s)")
        lines.append("")

        # File details
        lines.append(self._c("  📋 File Details", "bold"))
        lines.append(f"  {'─' * 46}")
        for file_impact in impact.files:
            f = file_impact.file
            ct = f.change_type
            color = self.CHANGE_COLORS.get(ct, "white")
            risk_c = self.RISK_COLORS.get(file_impact.risk_level, "white")
            if isinstance(risk_c, tuple):
                risk_c = risk_c[0]

            change_indicator = {
                ChangeType.ADDED: "A",
                ChangeType.MODIFIED: "M",
                ChangeType.DELETED: "D",
                ChangeType.RENAMED: "R",
                ChangeType.BINARY: "B",
            }.get(ct, "?")

            path_display = f.display_path
            if len(path_display) > 35:
                path_display = "..." + path_display[-32:]

            stats = f"+{f.added_lines}/-{f.deleted_lines}"
            lines.append(
                f"  {self._c(f'[{change_indicator}]', 'bold', color)} "
                f"{path_display:<37} "
                f"{self._c(stats, 'dim'):>10} "
                f"{self._c(file_impact.risk_level.value[0].upper(), risk_c)}"
            )
        lines.append("")

        # Recommendations
        if impact.recommendations:
            lines.append(self._c("  💡 Recommendations", "bold"))
            lines.append(f"  {'─' * 46}")
            for i, rec in enumerate(impact.recommendations, 1):
                lines.append(f"  {self._c(f'{i}.', 'yellow')} {rec}")
            lines.append("")

        # ASCII change chart
        lines.append(self._c("  📈 Change Distribution", "bold"))
        lines.append(f"  {'─' * 46}")
        lines.extend(self._ascii_bar_chart(diff))
        lines.append("")

        return "\n".join(lines)

    def _ascii_bar_chart(self, diff: DiffResult) -> list:
        """Generate ASCII bar chart for change distribution."""
        lines = []
        if not diff.files:
            lines.append("  No files changed")
            return lines

        # Sort files by total changes, take top 10
        sorted_files = sorted(diff.files, key=lambda f: -f.total_changes)[:10]
        max_changes = max(f.total_changes for f in sorted_files) if sorted_files else 1
        bar_width = 30

        for f in sorted_files:
            path = f.display_path
            if len(path) > 18:
                path = "..." + path[-15:]

            added_bar_len = int(f.added_lines / max_changes * bar_width) if max_changes else 0
            deleted_bar_len = int(f.deleted_lines / max_changes * bar_width) if max_changes else 0

            added_bar = self._c("▓" * added_bar_len, "green")
            deleted_bar = self._c("▓" * deleted_bar_len, "red")

            lines.append(f"  {path:<20} {added_bar}{deleted_bar}")

        lines.append(f"  {'':20} {self._c('▓ Added', 'green')} {self._c('▓ Deleted', 'red')}")
        return lines


class MarkdownFormatter:
    """Formats output as Markdown."""

    CATEGORY_ICONS = {
        CommitCategory.FEAT: "✨",
        CommitCategory.FIX: "🔧",
        CommitCategory.DOCS: "📝",
        CommitCategory.STYLE: "🎨",
        CommitCategory.REFACTOR: "♻️",
        CommitCategory.PERF: "⚡",
        CommitCategory.TEST: "🧪",
        CommitCategory.BUILD: "📦",
        CommitCategory.CI: "🔄",
        CommitCategory.CHORE: "🧹",
        CommitCategory.REVERT: "⏪",
        CommitCategory.SECURITY: "🔒",
        CommitCategory.UNKNOWN: "❓",
    }

    RISK_BADGES = {
        RiskLevel.LOW: "🟢",
        RiskLevel.MEDIUM: "🟡",
        RiskLevel.HIGH: "🟠",
        RiskLevel.CRITICAL: "🔴",
    }

    def format(
        self,
        diff: DiffResult,
        classification: ClassificationResult,
        impact: ImpactResult,
    ) -> str:
        """Format complete summary as Markdown."""
        lines = []

        # Header
        lines.append("## 🔍 GitDiffLens - Change Summary")
        lines.append("")

        # Overview
        lines.append("### 📊 Overview")
        lines.append("")
        lines.append(f"| Metric | Value |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Files changed | **{diff.files_count}** |")
        lines.append(f"| Lines added | `+{diff.total_added}` |")
        lines.append(f"| Lines deleted | `-{diff.total_deleted}` |")
        lines.append(f"| Total changes | **{diff.total_changes}** |")
        lines.append("")

        # Classification
        cat = classification.primary_category
        icon = self.CATEGORY_ICONS.get(cat, "❓")
        lines.append("### 🏷️ Classification")
        lines.append("")
        lines.append(f"- **Primary**: {icon} `{cat.value}` ({classification.confidence:.0%} confidence)")
        if classification.scope:
            lines.append(f"- **Scope**: `{classification.scope}`")
        lines.append("")

        # Languages
        if classification.languages:
            lines.append("### 💻 Languages")
            lines.append("")
            for lang, count in sorted(classification.languages.items(), key=lambda x: -x[1]):
                lines.append(f"- `{lang}`: {count} file(s)")
            lines.append("")

        # Risk
        risk = impact.overall_risk
        badge = self.RISK_BADGES.get(risk, "⚪")
        lines.append("### ⚠️ Risk Assessment")
        lines.append("")
        lines.append(f"- **Overall Risk**: {badge} `{risk.value.upper()}` ({impact.overall_score:.1f})")
        if impact.affected_zones:
            zones = ", ".join(f"`{z.value}`" for z in impact.affected_zones)
            lines.append(f"- **Impact Zones**: {zones}")
        if impact.sensitive_files:
            lines.append(f"- **Sensitive Files**: {len(impact.sensitive_files)} file(s)")
        lines.append("")

        # File details
        lines.append("### 📋 File Details")
        lines.append("")
        lines.append("| Status | File | Changes | Risk |")
        lines.append("|--------|------|---------|------|")
        for fi in impact.files:
            f = fi.file
            status = f.change_type.value[0].upper()
            badge = self.RISK_BADGES.get(fi.risk_level, "⚪")
            path = f.display_path
            if len(path) > 50:
                path = f"`...{path[-47:]}`"
            else:
                path = f"`{path}`"
            lines.append(f"| `{status}` | {path} | +{f.added_lines}/-{f.deleted_lines} | {badge} {fi.risk_level.value} |")
        lines.append("")

        # Recommendations
        if impact.recommendations:
            lines.append("### 💡 Recommendations")
            lines.append("")
            for rec in impact.recommendations:
                lines.append(f"- {rec}")
            lines.append("")

        return "\n".join(lines)


class JSONFormatter:
    """Formats output as JSON."""

    def format(
        self,
        diff: DiffResult,
        classification: ClassificationResult,
        impact: ImpactResult,
    ) -> str:
        """Format complete summary as JSON."""
        data = {
            "summary": {
                "files_changed": diff.files_count,
                "lines_added": diff.total_added,
                "lines_deleted": diff.total_deleted,
                "total_changes": diff.total_changes,
            },
            "classification": {
                "primary_category": classification.primary_category.value,
                "confidence": round(classification.confidence, 3),
                "scope": classification.scope,
                "languages": classification.languages,
                "categories": {
                    k.value: round(v, 3)
                    for k, v in classification.categories.items()
                },
            },
            "impact": {
                "overall_risk": impact.overall_risk.value,
                "overall_score": round(impact.overall_score, 3),
                "affected_zones": [z.value for z in impact.affected_zones],
                "sensitive_files": impact.sensitive_files,
                "recommendations": impact.recommendations,
            },
            "files": [],
        }

        for fi in impact.files:
            f = fi.file
            data["files"].append({
                "path": f.display_path,
                "change_type": f.change_type.value,
                "added_lines": f.added_lines,
                "deleted_lines": f.deleted_lines,
                "total_changes": f.total_changes,
                "hunks": f.hunks_count,
                "language": classification.languages.get(
                    f.extension, f.extension.upper() if f.extension else "Unknown"
                ) if any(fc.file == f for fc in classification.files) else "",
                "risk_level": fi.risk_level.value,
                "risk_score": round(fi.risk_score, 3),
                "impact_zones": [z.value for z in fi.impact_zones],
                "is_sensitive": fi.is_sensitive,
                "binary": f.binary,
            })

        return json.dumps(data, indent=2, ensure_ascii=False)
