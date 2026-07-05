"""Logging configuration with structured logging and correlation ID support."""

import logging
import json
import sys
from logging import LogRecord
from typing import Any, Dict
from utils.tracing import get_correlation_id, get_request_id


class ContextFilter(logging.Filter):
    """Add correlation and request IDs to log records."""

    def filter(self, record: LogRecord) -> bool:
        """Add context to log record."""
        record.correlation_id = get_correlation_id()
        record.request_id = get_request_id()
        return True


class StructuredFormatter(logging.Formatter):
    """JSON-formatted structured logging."""

    def format(self, record: LogRecord) -> str:
        """Format log record as JSON."""
        log_data: Dict[str, Any] = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Add correlation/request IDs if present
        if hasattr(record, "correlation_id") and record.correlation_id:
            log_data["correlation_id"] = record.correlation_id
        if hasattr(record, "request_id") and record.request_id:
            log_data["request_id"] = record.request_id

        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        # Add any extra fields from extra dict
        if hasattr(record, "__dict__"):
            for key, value in record.__dict__.items():
                if key not in (
                    "name",
                    "msg",
                    "args",
                    "created",
                    "filename",
                    "funcName",
                    "levelname",
                    "levelno",
                    "lineno",
                    "module",
                    "msecs",
                    "message",
                    "pathname",
                    "process",
                    "processName",
                    "relativeCreated",
                    "thread",
                    "threadName",
                    "exc_info",
                    "exc_text",
                    "stack_info",
                    "correlation_id",
                    "request_id",
                ):
                    if not key.startswith("_"):
                        log_data[key] = str(value)

        return json.dumps(log_data)


class PlainFormatter(logging.Formatter):
    """Plain text formatter with context."""

    FORMAT = (
        "%(asctime)s - [%(levelname)s] - %(name)s - "
        "%(message)s"
    )

    def format(self, record: LogRecord) -> str:
        """Format log record as plain text."""
        # Add correlation ID if present
        if hasattr(record, "correlation_id") and record.correlation_id:
            record.msg = f"[{record.correlation_id}] {record.getMessage()}"
        return super().format(record)


def configure_logging(
    level: str = "INFO",
    use_json: bool = False,
    log_file: str = None,
) -> None:
    """
    Configure application logging.

    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
        use_json: Use JSON structured logging
        log_file: Optional log file path
    """
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level.upper())

    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # Choose formatter
    formatter_class = StructuredFormatter if use_json else PlainFormatter

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level.upper())
    console_handler.setFormatter(formatter_class())
    console_handler.addFilter(ContextFilter())
    root_logger.addHandler(console_handler)

    # File handler (if specified)
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level.upper())
        file_handler.setFormatter(formatter_class())
        file_handler.addFilter(ContextFilter())
        root_logger.addHandler(file_handler)

    # Configure specific loggers
    logging.getLogger("database.db").setLevel(logging.INFO)
    logging.getLogger("orchestrator.loan_graph").setLevel(logging.DEBUG)
    logging.getLogger("agents").setLevel(logging.DEBUG)
    logging.getLogger("services").setLevel(logging.INFO)

    root_logger.info(f"Logging configured: level={level}, json={use_json}")


def get_logger(name: str) -> logging.Logger:
    """Get logger instance with context filter."""
    logger = logging.getLogger(name)

    # Ensure context filter is added
    if not any(isinstance(f, ContextFilter) for f in logger.filters):
        logger.addFilter(ContextFilter())

    return logger
