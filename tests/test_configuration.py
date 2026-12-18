"""Configuration and logging checks."""
import importlib
import logging
import os
from unittest import TestCase
from unittest.mock import patch

from service import config
from service.common.log_handlers import init_logging
from flask import Flask


class TestConfiguration(TestCase):
    """Check alternate environment settings and formatter setup."""

    def test_database_components(self):
        """Compose a database URL only when a full URL is absent."""
        try:
            with patch.dict(os.environ, {
                "DATABASE_USER": "test_user",
                "DATABASE_PASSWORD": "test_password",
                "DATABASE_NAME": "test_db",
                "DATABASE_HOST": "test_host",
            }, clear=True):
                importlib.reload(config)
                self.assertEqual(config.SQLALCHEMY_DATABASE_URI,
                                 "postgresql://test_user:test_password@test_host:5432/test_db")
        finally:
            importlib.reload(config)

    def test_logger_formatter(self):
        """Set a consistent formatter for each configured logging handler."""
        test_app = Flask("temporary-test")
        logger = logging.getLogger("temporary-test-logger")
        handler = logging.NullHandler()
        logger.addHandler(handler)
        try:
            init_logging(test_app, logger.name)
            self.assertIsNotNone(handler.formatter)
        finally:
            logger.removeHandler(handler)
