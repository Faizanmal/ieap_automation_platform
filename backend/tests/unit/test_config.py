"""
Unit tests for the configuration module.
"""

import os
from unittest.mock import patch


class TestSettings:
    """Tests for configuration settings."""

    def test_default_settings(self):
        """Test default settings are loaded."""
        with patch.dict(os.environ, {}, clear=True):
            # Set required env vars
            os.environ["DATABASE_URL"] = "postgresql://test:test@localhost/test"
            os.environ["JWT_SECRET_KEY"] = "test-secret"

            from config.settings import Settings
            settings = Settings(_env_file=None)

            assert settings.app_name == "Intelligent Enterprise Automation Platform"
            assert settings.debug is False

    def test_environment_override(self):
        """Test environment variables override defaults."""
        with patch.dict(os.environ, {
            "ENVIRONMENT": "testing",
            "DEBUG": "true",
            "DATABASE_URL": "postgresql://test:test@localhost/test",
            "JWT_SECRET_KEY": "test-secret"
        }):
            from config.settings import Environment, Settings
            settings = Settings(_env_file=None)

            assert settings.environment == Environment.TESTING
            assert settings.debug is True


class TestFeatureFlags:
    """Tests for feature flags."""

    def test_feature_flag_enabled(self):
        """Test checking enabled feature flag."""
        from config.feature_flags import FeatureFlag, FeatureFlags, FeatureState

        flags = FeatureFlags()
        flags.flags = {
            "test_feature": FeatureFlag(
                name="test_feature",
                description="Test feature",
                state=FeatureState.ENABLED,
            )
        }

        assert flags.is_enabled("test_feature") is True

    def test_feature_flag_disabled(self):
        """Test checking disabled feature flag."""
        from config.feature_flags import FeatureFlag, FeatureFlags, FeatureState

        flags = FeatureFlags()
        flags.flags = {
            "test_feature": FeatureFlag(
                name="test_feature",
                description="Test feature",
                state=FeatureState.DISABLED,
            )
        }

        assert flags.is_enabled("test_feature") is False

    def test_feature_flag_missing(self):
        """Test checking missing feature flag returns default."""
        from config.feature_flags import FeatureFlags

        flags = FeatureFlags()
        flags.flags = {}

        assert flags.is_enabled("nonexistent", default=True) is True
        assert flags.is_enabled("nonexistent", default=False) is False

    def test_percentage_rollout(self):
        """Test percentage-based rollout."""
        from config.feature_flags import (
            FeatureCondition,
            FeatureFlag,
            FeatureFlags,
            FeatureState,
        )

        flags = FeatureFlags()
        flags.flags = {
            "rollout_feature": FeatureFlag(
                name="rollout_feature",
                description="Percentage rollout feature",
                state=FeatureState.PERCENTAGE,
                conditions=[FeatureCondition(type="percentage", value=50)],
            )
        }

        # With 50% rollout, some should be enabled, some disabled
        results = [
            flags.is_enabled("rollout_feature", context={"user_id": f"user{i}"})
            for i in range(100)
        ]

        enabled_count = sum(results)
        # Should be roughly 50%, with some variance
        assert 30 <= enabled_count <= 70
