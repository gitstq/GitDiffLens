"""
Core diff parsing engine - parses git diff output into structured data.
"""

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ChangeType(Enum):
    """Types of git changes."""
    ADDED = "added"
    MODIFIED = "modified"
    DELETED = "deleted"
    RENAMED = "renamed"
    COPIED = "copied"
    MODE_CHANGE = "mode_change"
    BINARY = "binary"
    UNMERGED = "unmerged"


class LineType(Enum):
    """Types of diff lines."""
    CONTEXT = "context"
    ADDITION = "addition"
    DELETION = "deletion"
    HUNK_HEADER = "hunk_header"
    FILE_HEADER = "file_header"
    NO_NEWLINE = "no_newline"


@dataclass
class DiffLine:
    """Represents a single line in a diff."""
    line_type: LineType
    content: str
    line_number_old: Optional[int] = None
    line_number_new: Optional[int] = None
    old_content: Optional[str] = None


@dataclass
class DiffHunk:
    """Represents a hunk in a diff."""
    old_start: int
    old_count: int
    new_start: int
    new_count: int
    header: str
    lines: list = field(default_factory=list)
    context_lines: int = 0
    added_lines: int = 0
    deleted_lines: int = 0

    @property
    def total_changes(self) -> int:
        return self.added_lines + self.deleted_lines

    @property
    def change_ratio(self) -> float:
        total = self.added_lines + self.deleted_lines + self.context_lines
        if total == 0:
            return 0.0
        return self.total_changes / total


@dataclass
class DiffFile:
    """Represents a changed file in a diff."""
    old_path: str = ""
    new_path: str = ""
    change_type: ChangeType = ChangeType.MODIFIED
    hunks: list = field(default_factory=list)
    old_mode: str = ""
    new_mode: str = ""
    similarity: int = 0
    binary: bool = False

    @property
    def added_lines(self) -> int:
        return sum(h.added_lines for h in self.hunks)

    @property
    def deleted_lines(self) -> int:
        return sum(h.deleted_lines for h in self.hunks)

    @property
    def total_changes(self) -> int:
        return self.added_lines + self.deleted_lines

    @property
    def context_lines(self) -> int:
        return sum(h.context_lines for h in self.hunks)

    @property
    def hunks_count(self) -> int:
        return len(self.hunks)

    @property
    def display_path(self) -> str:
        if self.change_type == ChangeType.RENAMED:
            return f"{self.old_path} -> {self.new_path}"
        return self.new_path or self.old_path

    @property
    def extension(self) -> str:
        path = self.new_path or self.old_path
        if "." in path:
            return path.rsplit(".", 1)[-1].lower()
        return ""


@dataclass
class DiffResult:
    """Complete parsed diff result."""
    files: list = field(default_factory=list)
    total_added: int = 0
    total_deleted: int = 0
    total_context: int = 0

    @property
    def total_changes(self) -> int:
        return self.total_added + self.total_deleted

    @property
    def files_count(self) -> int:
        return len(self.files)

    @property
    def added_files(self) -> list:
        return [f for f in self.files if f.change_type == ChangeType.ADDED]

    @property
    def modified_files(self) -> list:
        return [f for f in self.files if f.change_type == ChangeType.MODIFIED]

    @property
    def deleted_files(self) -> list:
        return [f for f in self.files if f.change_type == ChangeType.DELETED]

    @property
    def renamed_files(self) -> list:
        return [f for f in self.files if f.change_type == ChangeType.RENAMED]

    @property
    def binary_files(self) -> list:
        return [f for f in self.files if f.binary]


class DiffParser:
    """Parses raw git diff output into structured DiffResult."""

    # Regex patterns for diff parsing
    DIFF_HEADER = re.compile(r"^diff --git a/(.*) b/(.*)$")
    OLD_FILE = re.compile(r"^--- (?:a/(.*)|/dev/null)$")
    NEW_FILE = re.compile(r"^\+\+\+ (?:b/(.*)|/dev/null)$")
    HUNK_HEADER = re.compile(
        r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(.*)$"
    )
    RENAME_FROM = re.compile(r"^rename from (.*)$")
    RENAME_TO = re.compile(r"^rename to (.*)$")
    COPY_FROM = re.compile(r"^copy from (.*)$")
    COPY_TO = re.compile(r"^copy to (.*)$")
    OLD_MODE = re.compile(r"^old mode (\d+)$")
    NEW_MODE = re.compile(r"^new mode (\d+)$")
    NEW_FILE_MODE = re.compile(r"^new file mode (\d+)$")
    DELETED_FILE_MODE = re.compile(r"^deleted file mode (\d+)$")
    SIMILARITY = re.compile(r"^similarity index (\d+)%$")
    BINARY_FILES = re.compile(r"^Binary files (.*) and (.*) differ$")
    NO_NEWLINE = re.compile(r"^\\ No newline at end of file$")

    def parse(self, diff_text: str) -> DiffResult:
        """Parse raw diff text into structured result."""
        result = DiffResult()
        if not diff_text or not diff_text.strip():
            return result

        lines = diff_text.split("\n")
        current_file = None
        current_hunk = None

        for line in lines:
            # File header
            header_match = self.DIFF_HEADER.match(line)
            if header_match:
                if current_file and current_hunk:
                    current_file.hunks.append(current_hunk)
                    current_hunk = None
                if current_file:
                    result.files.append(current_file)
                current_file = DiffFile(
                    old_path=header_match.group(1),
                    new_path=header_match.group(2),
                )
                continue

            if current_file is None:
                continue

            # Binary files
            if self.BINARY_FILES.match(line):
                current_file.binary = True
                continue

            # Similarity index (for renames/copies)
            sim_match = self.SIMILARITY.match(line)
            if sim_match:
                current_file.similarity = int(sim_match.group(1))
                continue

            # Rename
            rename_from = self.RENAME_FROM.match(line)
            if rename_from:
                current_file.old_path = rename_from.group(1)
                current_file.change_type = ChangeType.RENAMED
                continue

            rename_to = self.RENAME_TO.match(line)
            if rename_to:
                current_file.new_path = rename_to.group(1)
                continue

            # Copy
            copy_from = self.COPY_FROM.match(line)
            if copy_from:
                current_file.old_path = copy_from.group(1)
                current_file.change_type = ChangeType.COPIED
                continue

            copy_to = self.COPY_TO.match(line)
            if copy_to:
                current_file.new_path = copy_to.group(1)
                continue

            # Mode changes
            old_mode = self.OLD_MODE.match(line)
            if old_mode:
                current_file.old_mode = old_mode.group(1)
                continue

            new_mode = self.NEW_MODE.match(line)
            if new_mode:
                current_file.new_mode = new_mode.group(1)
                if current_file.change_type == ChangeType.MODIFIED:
                    current_file.change_type = ChangeType.MODE_CHANGE
                continue

            new_file_mode = self.NEW_FILE_MODE.match(line)
            if new_file_mode:
                current_file.change_type = ChangeType.ADDED
                current_file.new_mode = new_file_mode.group(1)
                continue

            deleted_file_mode = self.DELETED_FILE_MODE.match(line)
            if deleted_file_mode:
                current_file.change_type = ChangeType.DELETED
                current_file.old_mode = deleted_file_mode.group(1)
                continue

            # Old file path
            old_match = self.OLD_FILE.match(line)
            if old_match:
                path = old_match.group(1)
                if path:
                    current_file.old_path = path
                if path == "/dev/null":
                    current_file.change_type = ChangeType.ADDED
                continue

            # New file path
            new_match = self.NEW_FILE.match(line)
            if new_match:
                path = new_match.group(1)
                if path:
                    current_file.new_path = path
                if path == "/dev/null":
                    current_file.change_type = ChangeType.DELETED
                continue

            # Hunk header
            hunk_match = self.HUNK_HEADER.match(line)
            if hunk_match:
                if current_hunk:
                    current_file.hunks.append(current_hunk)
                current_hunk = DiffHunk(
                    old_start=int(hunk_match.group(1)),
                    old_count=int(hunk_match.group(2)) if hunk_match.group(2) else 1,
                    new_start=int(hunk_match.group(3)),
                    new_count=int(hunk_match.group(4)) if hunk_match.group(4) else 1,
                    header=line,
                )
                continue

            # No newline marker
            if self.NO_NEWLINE.match(line):
                continue

            # Diff content lines
            if current_hunk is not None:
                if line.startswith("+"):
                    current_hunk.added_lines += 1
                    current_hunk.lines.append(DiffLine(
                        line_type=LineType.ADDITION,
                        content=line[1:],
                    ))
                elif line.startswith("-"):
                    current_hunk.deleted_lines += 1
                    current_hunk.lines.append(DiffLine(
                        line_type=LineType.DELETION,
                        content=line[1:],
                        old_content=line[1:],
                    ))
                elif line.startswith(" "):
                    current_hunk.context_lines += 1
                    current_hunk.lines.append(DiffLine(
                        line_type=LineType.CONTEXT,
                        content=line[1:],
                    ))

        # Append last hunk and file
        if current_hunk and current_file:
            current_file.hunks.append(current_hunk)
        if current_file:
            result.files.append(current_file)

        # Calculate totals
        for f in result.files:
            result.total_added += f.added_lines
            result.total_deleted += f.deleted_lines
            result.total_context += f.context_lines

        return result
