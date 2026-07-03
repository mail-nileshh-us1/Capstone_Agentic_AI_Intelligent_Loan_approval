import logging
import logging.handlers
import json
import os
from typing import Optional
from datetime import datetime


class StructuredFormatter(logging.Formatter):
    """Structured JSON formatter for logs."""

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        if hasattr(record, "extra_fields"):
            log_data.update(record.extra_fields)

        return json.dumps(log_data)


class ColoredFormatter(logging.Formatter):
    """Colored formatter for console output."""

    COLORS = {
        "DEBUG": "\033[36m",
        "INFO": "\033[32m",
        "WARNING": "\033[33m",
        "ERROR": "\033[31m",
        "CRITICAL": "\033[35m",
    }
    RESET = "\033[0m"

    def format(self, record: logging.LogRecord) -> str:
        """Format log record with colors."""
        level_color = self.COLORS.get(record.levelname, "")
        levelname = f"{level_color}{record.levelname}{self.RESET}"

        log_message = (
            f"[{datetime.utcnow().isoformat()}] "
            f"{levelname} "
            f"[{record.name}:{record.funcName}:{record.lineno}] "
            f"{record.getMessage()}"
        )

        if record.exc_info:
            log_message += f"\n{self.formatException(record.exc_info)}"

        return log_message


class LoggerConfig:
    """Logger configuration."""

    def __init__(
        self,
        name: str = "app",
        log_level: int = logging.INFO,
        log_dir: str = "logs",
        console_enabled: bool = True,
        file_enabled: bool = True,
        structured_format: bool = False,
        max_bytes: int = 10485760,
        backup_count: int = 5,
    ) -> None:
        self.name = name
        self.log_level = log_level
        self.log_dir = log_dir
        self.console_enabled = console_enabled
        self.file_enabled = file_enabled
        self.structured_format = structured_format
        self.max_bytes = max_bytes
        self.backup_count = backup_count


def setup_logger(
    name: str = "app",
    log_level: int = logging.INFO,
    log_dir: str = "logs",
    console_enabled: bool = True,
    file_enabled: bool = True,
    structured_format: bool = False,
    max_bytes: int = 10485760,
    backup_count: int = 5,
) -> logging.Logger:
    """
    Setup and configure logger with console and file handlers.

    Args:
        name: Logger name
        log_level: Logging level
        log_dir: Directory for log files
        console_enabled: Enable console output
        file_enabled: Enable file output
        structured_format: Use JSON structured format
        max_bytes: Max size for log file rotation
        backup_count: Number of backup log files to keep

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(log_level)

    if logger.hasHandlers():
        logger.handlers.clear()

    if file_enabled:
        os.makedirs(log_dir, exist_ok=True)

    if console_enabled:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(log_level)

        if structured_format:
            console_formatter = StructuredFormatter()
        else:
            console_formatter = ColoredFormatter()

        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

    if file_enabled:
        log_file = os.path.join(log_dir, f"{name}.log")

        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
        )
        file_handler.setLevel(log_level)

        if structured_format:
            file_formatter = StructuredFormatter()
        else:
            file_formatter = logging.Formatter(
                "[%(asctime)s] %(levelname)s [%(name)s:%(funcName)s:%(lineno)d] %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )

        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

    return logger


def get_logger(name: str = "app") -> logging.Logger:
    """
    Get or create logger instance.

    Args:
        name: Logger name

    Returns:
        Logger instance
    """
    return logging.getLogger(name)


class ContextualLogger:
    """Logger wrapper for contextual logging."""

    def __init__(self, logger: logging.Logger) -> None:
        self.logger = logger
        self.context = {}

    def set_context(self, key: str, value: str) -> None:
        """Set context field."""
        self.context[key] = value

    def clear_context(self) -> None:
        """Clear all context fields."""
        self.context.clear()

    def _log(self, level: int, message: str, extra_fields: Optional[dict] = None) -> None:
        """Internal logging method."""
        record = self.logger.makeRecord(
            name=self.logger.name,
            level=level,
            fn=self.logger.handlers[0].format.__code__.co_filename if self.logger.handlers else "",
            lno=0,
            msg=message,
            args=(),
            exc_info=None,
        )

        combined_fields = {**self.context}
        if extra_fields:
            combined_fields.update(extra_fields)

        if combined_fields:
            record.extra_fields = combined_fields

        self.logger.handle(record)

    def debug(self, message: str, **kwargs) -> None:
        """Log debug message."""
        self._log(logging.DEBUG, message, kwargs)

    def info(self, message: str, **kwargs) -> None:
        """Log info message."""
        self._log(logging.INFO, message, kwargs)

    def warning(self, message: str, **kwargs) -> None:
        """Log warning message."""
        self._log(logging.WARNING, message, kwargs)

    def error(self, message: str, **kwargs) -> None:
        """Log error message."""
        self._log(logging.ERROR, message, kwargs)

    def critical(self, message: str, **kwargs) -> None:
        """Log critical message."""
        self._log(logging.CRITICAL, message, kwargs)


def get_contextual_logger(name: str = "app") -> ContextualLogger:
    """
    Get contextual logger wrapper.

    Args:
        name: Logger name

    Returns:
        ContextualLogger instance
    """
    logger = get_logger(name)
    return ContextualLogger(logger)


if __name__ == "__main__":
    logger = setup_logger(
        name="test_app",
        log_level=logging.DEBUG,
        log_dir="./logs",
        console_enabled=True,
        file_enabled=True,
        structured_format=False,
    )

    logger.debug("Debug message")
    logger.info("Info message")
    logger.warning("Warning message")
    logger.error("Error message")
    logger.critical("Critical message")

    contextual_logger = get_contextual_logger("test_app")
    contextual_logger.set_context("user_id", "12345")
    contextual_logger.set_context("request_id", "req-001")

    contextual_logger.info("User action", action="loan_evaluation")
    contextual_logger.error("Processing failed", reason="network_error")

    try:
        1 / 0
    except Exception:
        logger.exception("Exception occurred")
