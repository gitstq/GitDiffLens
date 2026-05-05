"""Tests for the diff parser module."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from gitdifflens.parser import DiffParser, DiffResult, ChangeType, LineType


SAMPLE_DIFF_SIMPLE = """diff --git a/hello.py b/hello.py
index 1234567..abcdefg 100644
--- a/hello.py
+++ b/hello.py
@@ -1,5 +1,7 @@
 import os
 
 def hello():
-    print("Hello")
+    name = input("Name: ")
+    print(f"Hello, {name}!")
 
 hello()
"""

SAMPLE_DIFF_MULTIFILE = """diff --git a/src/app.py b/src/app.py
index aaa..bbb 100644
--- a/src/app.py
+++ b/src/app.py
@@ -1,4 +1,5 @@
 import os
+import sys
 
 def main():
     pass
diff --git a/README.md b/README.md
new file mode 100644
index 0000000..ccc
--- /dev/null
+++ b/README.md
@@ -0,0 +1,3 @@
+# My Project
+
+A great project.
diff --git a/old_file.py b/old_file.py
deleted file mode 100644
index ddd..0000000
--- a/old_file.py
+++ /dev/null
@@ -1,3 +0,0 @@
-# Old file
-print("old")
-
diff --git a/src/utils.py b/src/utils.py
index eee..fff 100644
--- a/src/utils.py
+++ b/src/utils.py
@@ -1,5 +1,5 @@
 def helper():
-    return 1
+    return 2
 
 def another():
     pass
diff --git a/docs/guide.md b/docs/guide.md
new file mode 100644
index 0000000..ggg
--- /dev/null
+++ b/docs/guide.md
@@ -0,0 +1,5 @@
+# Guide
+
+## Getting Started
+
+Follow these steps.
"""

SAMPLE_DIFF_RENAME = """diff --git a/old_name.py b/new_name.py
similarity index 85%
rename from old_name.py
rename to new_name.py
index aaa..bbb 100644
--- a/old_name.py
+++ b/new_name.py
@@ -1,3 +1,4 @@
 # Module
+import os
 def func():
     pass
"""

SAMPLE_DIFF_BINARY = """diff --git a/image.png b/image.png
Binary files a/image.png and b/image.png differ
"""

SAMPLE_EMPTY_DIFF = ""


class TestDiffParser:
    """Test suite for DiffParser."""

    def setup_method(self):
        self.parser = DiffParser()

    def test_parse_simple_diff(self):
        """Test parsing a simple single-file diff."""
        result = self.parser.parse(SAMPLE_DIFF_SIMPLE)
        assert isinstance(result, DiffResult)
        assert result.files_count == 1
        assert result.total_added == 2
        assert result.total_deleted == 1

        f = result.files[0]
        assert f.old_path == "hello.py"
        assert f.new_path == "hello.py"
        assert f.change_type == ChangeType.MODIFIED
        assert f.hunks_count == 1
        assert f.added_lines == 2
        assert f.deleted_lines == 1

    def test_parse_multifile_diff(self):
        """Test parsing a multi-file diff."""
        result = self.parser.parse(SAMPLE_DIFF_MULTIFILE)
        assert result.files_count == 5
        assert result.total_added == 10
        assert result.total_deleted == 4

        # Check file types
        types = [f.change_type for f in result.files]
        assert ChangeType.ADDED in types
        assert ChangeType.DELETED in types
        assert ChangeType.MODIFIED in types

        # Check added file
        readme = result.added_files[0]
        assert "README.md" in readme.new_path

        # Check deleted file
        deleted = result.deleted_files[0]
        assert "old_file.py" in deleted.old_path

    def test_parse_rename(self):
        """Test parsing a renamed file diff."""
        result = self.parser.parse(SAMPLE_DIFF_RENAME)
        assert result.files_count == 1

        f = result.files[0]
        assert f.change_type == ChangeType.RENAMED
        assert f.old_path == "old_name.py"
        assert f.new_path == "new_name.py"
        assert f.similarity == 85
        assert f.added_lines == 1

    def test_parse_binary(self):
        """Test parsing a binary file diff."""
        result = self.parser.parse(SAMPLE_DIFF_BINARY)
        assert result.files_count == 1
        assert result.files[0].binary is True

    def test_parse_empty(self):
        """Test parsing empty diff."""
        result = self.parser.parse(SAMPLE_EMPTY_DIFF)
        assert result.files_count == 0
        assert result.total_added == 0
        assert result.total_deleted == 0

    def test_hunk_parsing(self):
        """Test hunk header parsing."""
        result = self.parser.parse(SAMPLE_DIFF_SIMPLE)
        hunk = result.files[0].hunks[0]
        assert hunk.old_start == 1
        assert hunk.old_count == 5
        assert hunk.new_start == 1
        assert hunk.new_count == 7
        assert hunk.added_lines == 2
        assert hunk.deleted_lines == 1

    def test_line_types(self):
        """Test line type classification."""
        result = self.parser.parse(SAMPLE_DIFF_SIMPLE)
        hunk = result.files[0].hunks[0]
        line_types = [l.line_type for l in hunk.lines]
        assert LineType.CONTEXT in line_types
        assert LineType.ADDITION in line_types
        assert LineType.DELETION in line_types

    def test_display_path(self):
        """Test display path for renamed files."""
        result = self.parser.parse(SAMPLE_DIFF_RENAME)
        assert "->" in result.files[0].display_path

    def test_file_extension(self):
        """Test file extension detection."""
        result = self.parser.parse(SAMPLE_DIFF_MULTIFILE)
        extensions = [f.extension for f in result.files]
        assert "py" in extensions
        assert "md" in extensions

    def test_change_ratio(self):
        """Test hunk change ratio calculation."""
        result = self.parser.parse(SAMPLE_DIFF_SIMPLE)
        hunk = result.files[0].hunks[0]
        # 2 added + 1 deleted = 3 changes, 2 context = 5 total
        assert 0 < hunk.change_ratio <= 1.0


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
