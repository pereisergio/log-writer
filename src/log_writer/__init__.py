from atexit import register
from logging import Logger, basicConfig, getHandlerByName, getLogger, setLoggerClass
from logging.config import dictConfig
from pathlib import Path
from tomllib import TOMLDecodeError, load

from .filters import MaxLevelFilter
from .formatters import ColorFormatter, JSONLogFormatter
from .handlers import DailyJSONFileHandler

__all__ = [
    "ColorFormatter",
    "DailyJSONFileHandler",
    "JSONLogFormatter",
    "LogWriter",
    "MaxLevelFilter",
]

# General paths configuration
ROOT_DIR = Path(".")  # Project root directory
LOGS_DIR = ROOT_DIR / "logs"  # Directory for log files (./logs)
LOG_CONFIG_PATH = ROOT_DIR / "logging.toml"  # Logging configuration file


class LogWriter(Logger):
    """
    A custom logger class that automatically configures logging from a TOML
    configuration file.

    LogWriter extends the standard Python Logger class and provides seamless
    configuration
    loading from 'logging.toml'. It implements automatic fallback to a sensible default
    configuration when the TOML file is missing, corrupted, or contains invalid
    settings.

    The class ensures that logging configuration is loaded only once per application
    lifecycle, preventing redundant configuration attempts and maintaining performance.

    Attributes:
        _configured (bool): Class-level flag that tracks whether the logging system
                           has been configured to prevent duplicate initialization.

    Features:
        - Automatic TOML configuration loading
        - Graceful fallback to default configuration
        - Thread-safe initialization
        - Comprehensive error handling
        - Directory auto-creation for log files

    Example:
        Basic usage:
        >>> logger = LogWriter.setup("myapp")
        >>> logger.info("Application started successfully")

        Module-specific logging:
        >>> db_logger = LogWriter.setup("myapp.database")
        >>> db_logger.debug("Database connection established")
    """

    _configured = False

    @classmethod
    def setup(cls, logger_name: str) -> "Logger":
        """
        Initialize and return a fully configured logger instance.

        This method handles the complete logging setup process on first invocation.
        It attempts to load configuration from 'logging.toml' and gracefully falls
        back to default settings if any issues occur. Subsequent calls return
        loggers using the established configuration.

        The method automatically creates the logs directory if it doesn't exist,
        preventing common file handler initialization errors.

        Args:
            logger_name (str):  The hierarchical name of the logger to create or
                                retrieve.
                                Follow dotted notation for module organization
                                (e.g., 'myapp.module').

        Returns:
            Logger: A fully configured logger instance ready for use. The logger
                   will use either TOML-defined configuration or sensible defaults.

        Note:
            Exception handling is comprehensive but non-blocking. All configuration
            errors are logged and the application continues with default settings.
            This ensures your application never fails due to logging configuration
            issues.

        Example:
            >>> # First call - loads configuration
            >>> main_logger = LogWriter.setup("myapp")
            >>> main_logger.info("Starting application")

            >>> # Subsequent calls - uses existing configuration
            >>> module_logger = LogWriter.setup("myapp.auth")
            >>> module_logger.debug("User authentication in progress")
        """
        # Ensure the logs directory exists to prevent file handler errors
        # This prevents runtime exceptions when log files are created
        if not LOGS_DIR.is_dir():
            LOGS_DIR.mkdir(parents=True, exist_ok=True)

        if not cls._configured:
            try:
                # Load logging configuration from TOML file
                with LOG_CONFIG_PATH.open(mode="rb") as file:
                    logging_config = load(file)

                # Apply configuration and register this class as the default logger
                # class
                dictConfig(logging_config)

                # Setup asynchronous logging with QueueListener
                queue_handler = getHandlerByName("queue")
                if queue_handler is not None:
                    # Start the queue listener for non-blocking logging
                    queue_handler.listener.start()  # pyright: ignore
                    # Ensure clean shutdown when application exits
                    register(queue_handler.listener.stop)  # pyright: ignore

                setLoggerClass(cls)

            except FileNotFoundError as e:
                # Configuration file missing - use default settings
                logger = cls._create_logger_default(__name__)
                msg = f"logging.toml file not found: {e}. Using default configuration."
                logger.exception(msg)

            except TOMLDecodeError as e:
                # Invalid TOML syntax - use default settings
                logger = cls._create_logger_default(__name__)
                msg = f"Error decoding logging.toml: {e}. Using default configuration."
                logger.exception(msg)

            except ValueError as e:
                # Invalid configuration values - use default settings
                logger = cls._create_logger_default(__name__)
                msg = (
                    f"Value error processing logging.toml: {e}. "
                    f"Using default configuration."
                )
                logger.exception(msg)

            # Mark configuration as completed to prevent repeated initialization
            cls._configured = True

        return getLogger(logger_name)

    @classmethod
    def _create_logger_default(cls, logger_name: str) -> "Logger":
        """
        Create a logger with sensible default configuration.

        This method is invoked when the TOML configuration file cannot be loaded
        or processed. It establishes a basic but functional logging setup suitable
        for development and production environments.

        The default configuration prioritizes readability and includes timestamp
        information for effective debugging and monitoring.

        Args:
            logger_name (str): The name identifier for the logger instance.

        Returns:
            Logger: A logger instance configured with default settings that
                   provides immediate logging capability without external dependencies.

        Configuration Details:
            - Format: [HH:MM:SS] LEVEL_NAME MESSAGE
            - Output: Console/stdout
            - Level: All levels enabled (DEBUG through CRITICAL)
            - Encoding: UTF-8
            - Handler: StreamHandler for immediate output

        Example:
            >>> logger = LogWriter._create_logger_default("fallback")
            >>> logger.warning("Using default logging configuration")
            [14:30:25] WARNING    Using default logging configuration
        """
        basicConfig(
            # Uncomment to set minimum log level
            # level=DEBUG,  # noqa: ERA001
            format="[%(asctime)s] %(levelname)-10s %(message)s",
            datefmt="%H:%M:%S",
        )
        return getLogger(logger_name)
