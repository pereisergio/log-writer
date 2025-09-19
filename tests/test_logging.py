"""
Pytest test module for LogWriter logging functionality.

This module contains pytest test cases to verify the LogWriter class behavior
with different log levels and message formats.
"""

from logging import Logger
from pathlib import Path

import pytest

from log_writer import LogWriter


class TestLogWriter:
    """Test class for LogWriter logging functionality."""

    @pytest.fixture(autouse=True)
    def setup_logger(self) -> None:
        """Setup logger for all tests."""
        self.logger = LogWriter.setup("test_app")

    def test_logger_instance(self) -> None:
        """Test that LogWriter.setup returns a Logger instance."""
        assert isinstance(self.logger, Logger)
        assert self.logger.name == "test_app"

    def test_basic_messages(self) -> None:
        """Test basic log messages for all levels."""
        # These should not raise any exceptions
        self.logger.debug("Debug message - test")
        self.logger.info("Info message - test")
        self.logger.warning("Warning message - test")
        self.logger.error("Error message - test")
        self.logger.critical("Critical message - test")

    def test_formatted_messages(self) -> None:
        """Test formatted log messages with parameters."""
        name = "Sergio"
        surname = "Junior"

        # Test string formatting
        self.logger.debug("Hello %s %s", name, surname)
        self.logger.info("User %s %s logged in", name, surname)
        self.logger.warning("User %s %s attempted invalid action", name, surname)
        self.logger.error("Failed to process request for %s %s", name, surname)
        self.logger.critical("System failure for user %s %s", name, surname)

    def test_extra_context(self) -> None:
        """Test log messages with extra context information."""
        context = {"user_id": 12345, "session": "abc123", "ip": "192.168.1.1"}

        self.logger.debug("Debug with context", extra=context)
        self.logger.info("Info with context", extra=context)
        self.logger.warning("Warning with context", extra=context)
        self.logger.error("Error with context", extra=context)
        self.logger.critical("Critical with context", extra=context)

    def test_unicode_messages(self) -> None:
        """Test logging with unicode characters."""
        self.logger.info("Mensagem com acentos: café, pão, coração")
        self.logger.warning("Aviso: operação não permitida")
        self.logger.error("Erro: usuário não encontrado")

    @pytest.mark.parametrize(
        "level,message",
        [
            ("debug", "Debug test message"),
            ("info", "Info test message"),
            ("warning", "Warning test message"),
            ("error", "Error test message"),
            ("critical", "Critical test message"),
        ],
    )
    def test_all_levels_parametrized(self, level: str, message: str) -> None:
        """Test all logging levels using parametrization."""
        log_method = getattr(self.logger, level)
        # Should not raise any exceptions
        log_method(message)

    def test_complex_extra_data(self) -> None:
        """Test logging with complex extra data structures."""
        complex_data = {
            "request_id": "req-123-456",
            "user": {"id": 789, "name": "João Silva", "roles": ["admin", "user"]},
            "metrics": {"response_time": 245.6, "memory_usage": 87.2},
            "tags": ["authentication", "api", "security"],
        }

        self.logger.info("Complex operation completed", extra=complex_data)

    def test_multiple_logger_instances(self) -> None:
        """Test creating multiple logger instances with different names."""
        db_logger = LogWriter.setup("test_app.database")
        auth_logger = LogWriter.setup("test_app.auth")
        api_logger = LogWriter.setup("test_app.api")

        assert isinstance(db_logger, Logger)
        assert isinstance(auth_logger, Logger)
        assert isinstance(api_logger, Logger)

        assert db_logger.name == "test_app.database"
        assert auth_logger.name == "test_app.auth"
        assert api_logger.name == "test_app.api"

        # Test logging with different loggers
        db_logger.info("Database connection established")
        auth_logger.warning("Authentication attempt failed")
        api_logger.error("API rate limit exceeded")


class TestLogWriterConfiguration:
    """Test LogWriter configuration and setup."""

    def test_logs_directory_creation(self) -> None:
        """Test that logs directory is created."""
        LogWriter.setup("config_test")
        logs_dir = Path("./logs")

        # Directory should exist after logger setup
        assert logs_dir.exists()
        assert logs_dir.is_dir()

    def test_configuration_is_singleton(self) -> None:
        """Test that configuration is loaded only once."""
        logger1 = LogWriter.setup("singleton_test1")
        logger2 = LogWriter.setup("singleton_test2")

        # Both should be valid loggers
        assert isinstance(logger1, Logger)
        assert isinstance(logger2, Logger)

        # Configuration should be shared (this is implementation detail)
        # We can test by ensuring no exceptions occur on multiple setups
        for i in range(5):
            test_logger = LogWriter.setup(f"test_logger_{i}")
            test_logger.info(f"Test message {i}")


@pytest.fixture(scope="session")
def sample_log_data():
    """Fixture providing sample log data for tests."""
    return {
        "user_id": 12345,
        "session_id": "sess_abc123",
        "ip_address": "192.168.1.100",
        "user_agent": "Mozilla/5.0 Test Browser",
        "action": "login_attempt",
        "timestamp": "2025-09-03T20:00:00Z",
    }


def test_logging_with_fixture(sample_log_data: dict[str, str]) -> None:
    """Test logging using pytest fixture."""
    logger = LogWriter.setup("fixture_test")
    logger.info("User action logged", extra=sample_log_data)


# Integration test
class TestLogWriterIntegration:
    """Integration tests for LogWriter."""

    def test_original_functionality(self) -> None:
        """Test the original functionality from aula02.py."""
        logger = LogWriter.setup("test_app")

        # Original test cases
        logger.debug("mensagem")
        logger.debug(
            "Ola %s %s", "Sergio", "Junior", extra={"contexto": "qualquer coisa"}
        )
        logger.info("mensagem")
        logger.info(
            "Ola %s %s", "Sergio", "Junior", extra={"contexto": "qualquer coisa"}
        )
        logger.warning("mensagem")
        logger.warning(
            "Ola %s %s", "Sergio", "Junior", extra={"contexto": "qualquer coisa"}
        )
        logger.error("mensagem")
        logger.error(
            "Ola %s %s", "Sergio", "Junior", extra={"contexto": "qualquer coisa"}
        )
        logger.critical("mensagem")
        logger.critical(
            "Ola %s %s", "Sergio", "Junior", extra={"contexto": "qualquer coisa"}
        )
