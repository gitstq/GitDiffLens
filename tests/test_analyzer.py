"""Tests for the impact analyzer module."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from gitdifflens.parser import DiffParser
from gitdifflens.classifier import ChangeClassifier
from gitdifflens.analyzer import ImpactAnalyzer, RiskLevel, ImpactZone


SAMPLE_SMALL_DIFF = """diff --git a/utils.py b/utils.py
index aaa..bbb 100644
--- a/utils.py
+++ b/utils.py
@@ -1,3 +1,4 @@
 def helper():
+    x = 1
     return True
"""

SAMPLE_LARGE_DIFF = """diff --git a/src/core/auth.py b/src/core/auth.py
index aaa..bbb 100644
--- a/src/core/auth.py
+++ b/src/core/auth.py
@@ -1,20 +1,30 @@
 import os
+import hashlib
+import secrets
 
 class AuthManager:
-    def __init__(self):
-        self.token = "default"
+    def __init__(self, config):
+        self.token = secrets.token_hex(32)
+        self.config = config
 
-    def login(self, user, password):
-        if user == "admin" and password == "admin":
-            return True
-        return False
+    def login(self, username, password):
+        hashed = hashlib.sha256(password.encode()).hexdigest()
+        user = self.db.find_user(username)
+        if user and user.password_hash == hashed:
+            token = self.generate_token(user)
+            return token
+        raise AuthenticationError("Invalid credentials")
+
+    def generate_token(self, user):
+        payload = {"user_id": user.id, "exp": time.time() + 3600}
+        return jwt.encode(payload, self.secret, algorithm="HS256")
+
+    def verify_token(self, token):
+        try:
+            return jwt.decode(token, self.secret, algorithms=["HS256"])
+        except jwt.InvalidTokenError:
+            raise AuthenticationError("Invalid token")
"""

SAMPLE_DELETED_FILES = """diff --git a/old1.py b/old1.py
deleted file mode 100644
--- a/old1.py
+++ /dev/null
@@ -1,3 +0,0 @@
-print("old1")
-print("old2")
-print("old3")
diff --git a/old2.py b/old2.py
deleted file mode 100644
--- a/old2.py
+++ /dev/null
@@ -1,3 +0,0 @@
-print("old2")
diff --git a/old3.py b/old3.py
deleted file mode 100644
--- a/old3.py
+++ /dev/null
@@ -1,3 +0,0 @@
-print("old3")
diff --git a/old4.py b/old4.py
deleted file mode 100644
--- a/old4.py
+++ /dev/null
@@ -1,3 +0,0 @@
-print("old4")
"""

SAMPLE_BINARY_DIFF = """diff --git a/logo.png b/logo.png
Binary files a/logo.png and b/logo.png differ
"""


class TestImpactAnalyzer:
    """Test suite for ImpactAnalyzer."""

    def setup_method(self):
        self.analyzer = ImpactAnalyzer()
        self.parser = DiffParser()
        self.classifier = ChangeClassifier()

    def test_small_change_low_risk(self):
        """Test small changes have low risk."""
        diff = self.parser.parse(SAMPLE_SMALL_DIFF)
        result = self.analyzer.analyze(diff)
        assert result.overall_risk in (RiskLevel.LOW, RiskLevel.MEDIUM)

    def test_large_change_high_risk(self):
        """Test large auth changes have higher risk."""
        diff = self.parser.parse(SAMPLE_LARGE_DIFF)
        result = self.analyzer.analyze(diff)
        assert result.overall_risk in (RiskLevel.HIGH, RiskLevel.CRITICAL)

    def test_auth_file_detection(self):
        """Test auth-related files are flagged."""
        diff = self.parser.parse(SAMPLE_LARGE_DIFF)
        result = self.analyzer.analyze(diff)
        assert any("auth" in r.lower() for fi in result.files for r in fi.reasons)

    def test_deleted_files_warning(self):
        """Test multiple deleted files generate warning."""
        diff = self.parser.parse(SAMPLE_DELETED_FILES)
        classification = self.classifier.classify(diff)
        result = self.analyzer.analyze(diff, classification)
        assert any("deleted" in r.lower() for r in result.recommendations)

    def test_binary_file_low_risk(self):
        """Test binary files have lower risk."""
        diff = self.parser.parse(SAMPLE_BINARY_DIFF)
        result = self.analyzer.analyze(diff)
        assert result.overall_risk == RiskLevel.LOW

    def test_impact_zones_detected(self):
        """Test impact zones are correctly detected."""
        diff = self.parser.parse(SAMPLE_LARGE_DIFF)
        result = self.analyzer.analyze(diff)
        assert len(result.affected_zones) > 0

    def test_recommendations_generated(self):
        """Test recommendations are generated."""
        diff = self.parser.parse(SAMPLE_LARGE_DIFF)
        classification = self.classifier.classify(diff)
        result = self.analyzer.analyze(diff, classification)
        assert len(result.recommendations) > 0

    def test_risk_score_range(self):
        """Test risk scores are in valid range."""
        diff = self.parser.parse(SAMPLE_LARGE_DIFF)
        result = self.analyzer.analyze(diff)
        for fi in result.files:
            assert fi.risk_score >= 0
        assert result.overall_score >= 0

    def test_empty_diff(self):
        """Test empty diff analysis."""
        diff = self.parser.parse("")
        result = self.analyzer.analyze(diff)
        assert result.overall_risk == RiskLevel.LOW
        assert len(result.files) == 0


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
