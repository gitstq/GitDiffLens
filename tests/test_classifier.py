"""Tests for the change classifier module."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from gitdifflens.parser import DiffParser, ChangeType
from gitdifflens.classifier import ChangeClassifier, CommitCategory


SAMPLE_DOCS_DIFF = """diff --git a/README.md b/README.md
index aaa..bbb 100644
--- a/README.md
+++ b/README.md
@@ -1,3 +1,5 @@
 # Project
+Updated documentation.
+A new section added.
 
 Description here.
"""

SAMPLE_TEST_DIFF = """diff --git a/tests/test_app.py b/tests/test_app.py
index aaa..bbb 100644
--- a/tests/test_app.py
+++ b/tests/test_app.py
@@ -1,3 +1,5 @@
 import unittest
+def test_new_feature():
+    assert True
 
 class TestApp(unittest.TestCase):
"""

SAMPLE_FIX_DIFF = """diff --git a/src/app.py b/src/app.py
index aaa..bbb 100644
--- a/src/app.py
+++ b/src/app.py
@@ -1,5 +1,5 @@
 def process():
-    result = data / 0  # bug
+    result = data / max(1, divisor)  # fix division by zero
     return result
"""

SAMPLE_FEATURE_DIFF = """diff --git a/src/calculator.py b/src/calculator.py
index aaa..bbb 100644
--- a/src/calculator.py
+++ b/src/calculator.py
@@ -1,3 +1,8 @@
 class Calculator:
     def add(self, a, b):
         return a + b
+
+    def multiply(self, a, b):
+        # Implement new multiply feature
+        return a * b
+
"""

SAMPLE_CI_DIFF = """diff --git a/.github/workflows/test.yml b/.github/workflows/test.yml
index aaa..bbb 100644
--- a/.github/workflows/test.yml
+++ b/.github/workflows/test.yml
@@ -1,3 +1,5 @@
 name: test
+on: [push, pull_request]
+
 jobs:
"""

SAMPLE_MIXED_DIFF = """diff --git a/src/core.py b/src/core.py
index aaa..bbb 100644
--- a/src/core.py
+++ b/src/core.py
@@ -1,3 +1,5 @@
 # Core module
+def new_feature():
+    pass
diff --git a/tests/test_core.py b/tests/test_core.py
new file mode 100644
--- /dev/null
+++ b/tests/test_core.py
@@ -0,0 +1,3 @@
+import unittest
+class TestCore(unittest.TestCase):
+    pass
diff --git a/README.md b/README.md
index aaa..bbb 100644
--- a/README.md
+++ b/README.md
@@ -1,2 +1,3 @@
 # Project
+Updated docs.
"""


class TestChangeClassifier:
    """Test suite for ChangeClassifier."""

    def setup_method(self):
        self.classifier = ChangeClassifier()
        self.parser = DiffParser()

    def test_docs_classification(self):
        """Test documentation change classification."""
        diff = self.parser.parse(SAMPLE_DOCS_DIFF)
        result = self.classifier.classify(diff)
        assert result.primary_category == CommitCategory.DOCS

    def test_test_classification(self):
        """Test file change classification."""
        diff = self.parser.parse(SAMPLE_TEST_DIFF)
        result = self.classifier.classify(diff)
        assert result.primary_category == CommitCategory.TEST

    def test_fix_classification(self):
        """Test bug fix classification."""
        diff = self.parser.parse(SAMPLE_FIX_DIFF)
        result = self.classifier.classify(diff)
        assert result.primary_category == CommitCategory.FIX

    def test_feature_classification(self):
        """Test new feature classification."""
        diff = self.parser.parse(SAMPLE_FEATURE_DIFF)
        result = self.classifier.classify(diff)
        assert result.primary_category == CommitCategory.FEAT

    def test_ci_classification(self):
        """Test CI configuration classification."""
        diff = self.parser.parse(SAMPLE_CI_DIFF)
        result = self.classifier.classify(diff)
        assert result.primary_category == CommitCategory.CI

    def test_mixed_classification(self):
        """Test mixed changes classification."""
        diff = self.parser.parse(SAMPLE_MIXED_DIFF)
        result = self.classifier.classify(diff)
        assert result.primary_category in (CommitCategory.FEAT, CommitCategory.TEST, CommitCategory.DOCS)
        assert len(result.files) == 3

    def test_language_detection(self):
        """Test programming language detection."""
        diff = self.parser.parse(SAMPLE_FEATURE_DIFF)
        result = self.classifier.classify(diff)
        assert "Python" in result.languages

    def test_scope_detection(self):
        """Test scope detection."""
        diff = self.parser.parse(SAMPLE_MIXED_DIFF)
        result = self.classifier.classify(diff)
        # Files are in different directories, scope should be empty or minimal
        assert isinstance(result.scope, str)

    def test_confidence_range(self):
        """Test confidence is in valid range."""
        diff = self.parser.parse(SAMPLE_FEATURE_DIFF)
        result = self.classifier.classify(diff)
        assert 0.0 <= result.confidence <= 1.0

    def test_empty_diff(self):
        """Test classification of empty diff."""
        diff = self.parser.parse("")
        result = self.classifier.classify(diff)
        assert result.primary_category == CommitCategory.UNKNOWN


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
