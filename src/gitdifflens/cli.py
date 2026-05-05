"""
GitDiffLens CLI - Main entry point.

Lightweight Git Diff Intelligent Summary & Impact Analysis CLI Tool.
Zero external dependencies - pure Python standard library.
"""

import argparse
import sys
import os

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gitdifflens import __version__
from gitdifflens.parser import DiffParser
from gitdifflens.classifier import ChangeClassifier
from gitdifflens.analyzer import ImpactAnalyzer
from gitdifflens.formatter import TerminalFormatter, MarkdownFormatter, JSONFormatter
from gitdifflens.git_helper import GitHelper


def create_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="gitdifflens",
        description="🔍 GitDiffLens - Lightweight Git Diff Intelligent Summary & Impact Analysis CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                        Analyze unstaged changes
  %(prog)s --staged               Analyze staged changes
  %(prog)s main..feature          Compare two branches
  %(prog)s HEAD~3..HEAD           Analyze last 3 commits
  %(prog)s --format markdown      Output as Markdown
  %(prog)s --format json          Output as JSON
  %(prog)s --stat                 Show quick stats only
  echo "$diff" | %(prog)s --stdin Analyze piped diff input
  %(prog)s --path /repo           Analyze a specific repository

Output Formats:
  terminal  (default)  Rich terminal output with colors and ASCII charts
  markdown             GitHub/GitLab compatible Markdown format
  json                 Structured JSON for CI/CD integration

Risk Levels:
  LOW       Minor changes, low impact
  MEDIUM    Moderate changes, some risk areas
  HIGH      Significant changes, review recommended
  CRITICAL  High-impact changes, thorough review required
        """,
    )

    parser.add_argument(
        "refs",
        nargs="*",
        help="Git references to compare (e.g., main..feature, HEAD~3..HEAD)",
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    parser.add_argument(
        "-s", "--staged",
        action="store_true",
        help="Analyze staged changes (git diff --cached)",
    )

    parser.add_argument(
        "-f", "--format",
        choices=["terminal", "markdown", "json"],
        default="terminal",
        help="Output format (default: terminal)",
    )

    parser.add_argument(
        "--stat",
        action="store_true",
        help="Show quick statistics only",
    )

    parser.add_argument(
        "--stdin",
        action="store_true",
        help="Read diff from stdin instead of git",
    )

    parser.add_argument(
        "-p", "--path",
        default=".",
        help="Path to git repository (default: current directory)",
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )

    parser.add_argument(
        "--risk-only",
        action="store_true",
        help="Show only risk assessment",
    )

    parser.add_argument(
        "--files-only",
        action="store_true",
        help="Show only file list with classification",
    )

    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Suppress non-essential output",
    )

    return parser


def get_diff_text(args: argparse.Namespace) -> str:
    """Get diff text based on CLI arguments."""
    if args.stdin:
        return sys.stdin.read()

    if not GitHelper.is_git_repo(args.path):
        print(f"Error: Not a git repository: {args.path}", file=sys.stderr)
        sys.exit(1)

    ref1 = args.refs[0] if len(args.refs) >= 1 else None
    ref2 = args.refs[1] if len(args.refs) >= 2 else None

    return GitHelper.get_diff(
        ref1=ref1,
        ref2=ref2,
        staged=args.staged,
        path=args.path,
        stat_only=args.stat,
    )


def main():
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args()

    # Get diff text
    diff_text = get_diff_text(args)

    if not diff_text or not diff_text.strip():
        if args.stat:
            print("No changes detected.")
        else:
            print("No changes to analyze.", file=sys.stderr)
            sys.exit(0)
        return

    # Parse diff
    diff_parser = DiffParser()
    diff_result = diff_parser.parse(diff_text)

    if not diff_result.files:
        print("No parseable changes found in diff.", file=sys.stderr)
        sys.exit(0)

    # Quick stats mode
    if args.stat:
        print(f"Files: {diff_result.files_count} | "
              f"+{diff_result.total_added} -{diff_result.total_deleted} | "
              f"Total: {diff_result.total_changes}")
        return

    # Classify changes
    classifier = ChangeClassifier()
    classification = classifier.classify(diff_result)

    # Analyze impact
    analyzer = ImpactAnalyzer()
    impact = analyzer.analyze(diff_result, classification)

    # Format and output
    if args.format == "terminal":
        formatter = TerminalFormatter(no_color=args.no_color)
        if args.risk_only:
            # Risk-only output
            risk_color = {"low": "green", "medium": "yellow", "high": "red", "critical": "bg_red"}
            c = TerminalFormatter.COLORS if not args.no_color else {k: "" for k in TerminalFormatter.COLORS}
            color = risk_color.get(impact.overall_risk.value, "white")
            reset = c.get("reset", "")
            bold = c.get("bold", "")
            print(f"\n  Risk: {bold}{c.get(color, '')}{impact.overall_risk.value.upper()}{reset} "
                  f"(score: {impact.overall_score:.1f})")
            if impact.recommendations:
                for rec in impact.recommendations:
                    print(f"  ⚠ {rec}")
        elif args.files_only:
            for fi in impact.files:
                f = fi.file
                ct = f.change_type.value[0].upper()
                print(f"  [{ct}] {f.display_path:<50} +{f.added_lines}/-{f.deleted_lines}  "
                      f"({fi.risk_level.value})")
        else:
            output = formatter.format_summary(diff_result, classification, impact)
            print(output)

    elif args.format == "markdown":
        formatter = MarkdownFormatter()
        output = formatter.format(diff_result, classification, impact)
        print(output)

    elif args.format == "json":
        formatter = JSONFormatter()
        output = formatter.format(diff_result, classification, impact)
        print(output)


if __name__ == "__main__":
    main()
