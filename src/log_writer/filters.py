from logging import Filter, LogRecord, getLevelNamesMapping


class MaxLevelFilter(Filter):
    """
    A logging filter that allows only log records at or below a specified maximum level.

    This filter is useful for directing different log levels to different handlers,
    such as sending only DEBUG and INFO messages to stdout while sending
    WARNING, ERROR, and CRITICAL messages to stderr.
    """

    def __init__(self, max_level: str) -> None:
        """
        Initialize the filter with a maximum log level.

        Args:
            max_level: The maximum log level name (e.g., 'DEBUG', 'INFO', 'WARNING').
            Case-insensitive. Defaults to CRITICAL (50) if level name is invalid.
        """
        super().__init__()

        # Convert level name to numeric value for efficient comparison
        # Uses logging's internal mapping to get the numeric level value
        self.max_level = getLevelNamesMapping().get(max_level.upper(), 50)

    def filter(self, record: LogRecord) -> bool:
        """
        Determine if the specified record should be logged.

        Args:
            record: The LogRecord instance to be evaluated.

        Returns:
            bool: True if the record's level is at or below the maximum level,
                  False otherwise.

        Example:
            If max_level is 'INFO' (20), this filter will allow:
            - DEBUG (10) ✓
            - INFO (20) ✓
            - WARNING (30) ✗
            - ERROR (40) ✗
            - CRITICAL (50) ✗
        """
        return record.levelno <= self.max_level
