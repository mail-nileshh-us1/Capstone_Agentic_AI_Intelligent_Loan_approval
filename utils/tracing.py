"""Distributed tracing and correlation ID utilities."""

import logging
import time
import uuid
from contextvars import ContextVar
from typing import Optional, Dict, Any
from dataclasses import dataclass, asdict
from datetime import datetime

logger = logging.getLogger(__name__)

# Context variables for correlation tracking
_correlation_id: ContextVar[str] = ContextVar("correlation_id", default="")
_request_id: ContextVar[str] = ContextVar("request_id", default="")
_trace_context: ContextVar[Dict[str, Any]] = ContextVar("trace_context", default={})


@dataclass
class ExecutionMetrics:
    """Execution timing and metrics."""

    step_name: str
    start_time: float
    end_time: Optional[float] = None
    duration_ms: Optional[float] = None
    status: str = "pending"
    error: Optional[str] = None

    def complete(self, status: str = "success", error: Optional[str] = None) -> None:
        """Mark execution as complete."""
        self.end_time = time.time()
        self.duration_ms = (self.end_time - self.start_time) * 1000
        self.status = status
        self.error = error

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)


class TraceContext:
    """Context manager for distributed tracing."""

    def __init__(
        self,
        correlation_id: Optional[str] = None,
        request_id: Optional[str] = None,
    ) -> None:
        """
        Initialize trace context.

        Args:
            correlation_id: Optional correlation ID (generated if not provided)
            request_id: Optional request ID (generated if not provided)
        """
        self.correlation_id = correlation_id or self._generate_id()
        self.request_id = request_id or self._generate_id()
        self.metrics: list[ExecutionMetrics] = []
        self.start_time = time.time()

    @staticmethod
    def _generate_id() -> str:
        """Generate UUID-based ID."""
        return str(uuid.uuid4())

    def set_correlation_id(self, correlation_id: str) -> None:
        """Set correlation ID."""
        self.correlation_id = correlation_id
        _correlation_id.set(correlation_id)

    def set_request_id(self, request_id: str) -> None:
        """Set request ID."""
        self.request_id = request_id
        _request_id.set(request_id)

    def start_step(self, step_name: str) -> ExecutionMetrics:
        """Start execution of a step."""
        metrics = ExecutionMetrics(
            step_name=step_name,
            start_time=time.time(),
        )
        self.metrics.append(metrics)
        return metrics

    def complete_step(
        self,
        metrics: ExecutionMetrics,
        status: str = "success",
        error: Optional[str] = None,
    ) -> None:
        """Mark step as complete."""
        metrics.complete(status=status, error=error)

    def get_elapsed_ms(self) -> float:
        """Get total elapsed time in milliseconds."""
        return (time.time() - self.start_time) * 1000

    def get_trace_summary(self) -> Dict[str, Any]:
        """Get trace summary."""
        total_duration = self.get_elapsed_ms()
        return {
            "correlation_id": self.correlation_id,
            "request_id": self.request_id,
            "total_duration_ms": total_duration,
            "timestamp": datetime.utcnow().isoformat(),
            "steps": [m.to_dict() for m in self.metrics],
        }

    def to_headers(self) -> Dict[str, str]:
        """Convert to HTTP headers for propagation."""
        return {
            "X-Correlation-ID": self.correlation_id,
            "X-Request-ID": self.request_id,
            "X-Trace-Start": str(self.start_time),
        }


def get_correlation_id() -> str:
    """Get current correlation ID."""
    return _correlation_id.get() or ""


def get_request_id() -> str:
    """Get current request ID."""
    return _request_id.get() or ""


def set_correlation_id(correlation_id: str) -> None:
    """Set correlation ID in context."""
    _correlation_id.set(correlation_id)


def set_request_id(request_id: str) -> None:
    """Set request ID in context."""
    _request_id.set(request_id)


def extract_from_headers(headers: Dict[str, str]) -> tuple[Optional[str], Optional[str]]:
    """Extract correlation and request IDs from HTTP headers."""
    correlation_id = None
    request_id = None

    # Try common header variations
    for key in headers:
        lower_key = key.lower()
        if "correlation" in lower_key:
            correlation_id = headers[key]
        elif "x-request-id" in lower_key or "request-id" in lower_key:
            request_id = headers[key]

    return correlation_id, request_id


class StructuredLogger:
    """Helper for structured logging with correlation context."""

    def __init__(self, name: str) -> None:
        """Initialize structured logger."""
        self.logger = logging.getLogger(name)
        self.name = name

    def _add_context(self, extra: Optional[Dict] = None) -> Dict[str, Any]:
        """Add correlation/request context to log."""
        context = {
            "correlation_id": get_correlation_id(),
            "request_id": get_request_id(),
            "module": self.name,
        }
        if extra:
            context.update(extra)
        return context

    def info(self, message: str, **kwargs: Any) -> None:
        """Log info level."""
        context = self._add_context(kwargs)
        self.logger.info(message, extra=context)

    def warning(self, message: str, **kwargs: Any) -> None:
        """Log warning level."""
        context = self._add_context(kwargs)
        self.logger.warning(message, extra=context)

    def error(self, message: str, exc_info: bool = False, **kwargs: Any) -> None:
        """Log error level."""
        context = self._add_context(kwargs)
        self.logger.error(message, extra=context, exc_info=exc_info)

    def debug(self, message: str, **kwargs: Any) -> None:
        """Log debug level."""
        context = self._add_context(kwargs)
        self.logger.debug(message, extra=context)


def format_trace_for_log(trace: TraceContext) -> str:
    """Format trace as human-readable string for logging."""
    summary = trace.get_trace_summary()
    lines = [
        f"Trace Summary [Correlation: {summary['correlation_id']}]",
        f"  Total Duration: {summary['total_duration_ms']:.2f}ms",
    ]

    for step in summary["steps"]:
        status_indicator = "✓" if step["status"] == "success" else "✗"
        duration = f"{step['duration_ms']:.1f}ms" if step["duration_ms"] else "pending"
        lines.append(
            f"  {status_indicator} {step['step_name']}: {duration} ({step['status']})"
        )
        if step["error"]:
            lines.append(f"     Error: {step['error']}")

    return "\n".join(lines)
