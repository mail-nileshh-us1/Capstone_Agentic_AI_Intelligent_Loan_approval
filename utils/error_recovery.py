"""Error recovery utilities including retry logic and circuit breaker patterns."""

import logging
import time
from functools import wraps
from typing import Callable, Any, Optional, Type, Tuple
from enum import Enum
import asyncio

logger = logging.getLogger(__name__)


class CircuitBreakerState(Enum):
    """Circuit breaker states."""
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    """Circuit breaker pattern for handling failing services."""

    def __init__(
        self,
        failure_threshold: int = 5,
        recovery_timeout: int = 60,
        name: str = "CircuitBreaker",
    ) -> None:
        """
        Initialize circuit breaker.

        Args:
            failure_threshold: Number of failures before opening circuit
            recovery_timeout: Seconds to wait before attempting recovery
            name: Name for logging
        """
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.name = name
        self.failure_count = 0
        self.last_failure_time: Optional[float] = None
        self.state = CircuitBreakerState.CLOSED

    def call(self, func: Callable, *args: Any, **kwargs: Any) -> Any:
        """Execute function with circuit breaker protection."""
        if self.state == CircuitBreakerState.OPEN:
            if self._should_attempt_reset():
                self.state = CircuitBreakerState.HALF_OPEN
                logger.info(f"[{self.name}] Circuit breaker entering HALF_OPEN state")
            else:
                raise Exception(f"Circuit breaker {self.name} is OPEN")

        try:
            result = func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as e:
            self._on_failure()
            raise

    def _on_success(self) -> None:
        """Handle successful call."""
        if self.state == CircuitBreakerState.HALF_OPEN:
            self.state = CircuitBreakerState.CLOSED
            self.failure_count = 0
            logger.info(f"[{self.name}] Circuit breaker CLOSED (recovered)")

    def _on_failure(self) -> None:
        """Handle failed call."""
        self.failure_count += 1
        self.last_failure_time = time.time()

        if self.failure_count >= self.failure_threshold:
            self.state = CircuitBreakerState.OPEN
            logger.warning(
                f"[{self.name}] Circuit breaker OPEN after {self.failure_count} failures"
            )

    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt recovery."""
        if self.last_failure_time is None:
            return False
        return time.time() - self.last_failure_time >= self.recovery_timeout

    def get_state(self) -> str:
        """Get current circuit breaker state."""
        return self.state.value


def retry(
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    retryable_exceptions: Tuple[Type[Exception], ...] = (Exception,),
    on_retry: Optional[Callable] = None,
) -> Callable:
    """
    Decorator for retrying function calls with exponential backoff.

    Args:
        max_attempts: Maximum number of attempts
        initial_delay: Initial delay between retries (seconds)
        max_delay: Maximum delay between retries (seconds)
        exponential_base: Base for exponential backoff
        retryable_exceptions: Tuple of exception types to retry on
        on_retry: Optional callback called on each retry with (attempt, delay, exception)
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            attempt = 0
            delay = initial_delay

            while attempt < max_attempts:
                try:
                    return func(*args, **kwargs)
                except retryable_exceptions as e:
                    attempt += 1

                    if attempt >= max_attempts:
                        logger.error(
                            f"Retry failed for {func.__name__} after {attempt} attempts: {str(e)}"
                        )
                        raise

                    # Calculate delay with exponential backoff and jitter
                    delay = min(delay * exponential_base, max_delay)
                    logger.warning(
                        f"Retry attempt {attempt}/{max_attempts} for {func.__name__} "
                        f"after {delay:.1f}s due to: {str(e)}"
                    )

                    if on_retry:
                        on_retry(attempt, delay, e)

                    time.sleep(delay)

        return wrapper

    return decorator


def async_retry(
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    retryable_exceptions: Tuple[Type[Exception], ...] = (Exception,),
    on_retry: Optional[Callable] = None,
) -> Callable:
    """Async version of retry decorator."""

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            attempt = 0
            delay = initial_delay

            while attempt < max_attempts:
                try:
                    return await func(*args, **kwargs)
                except retryable_exceptions as e:
                    attempt += 1

                    if attempt >= max_attempts:
                        logger.error(
                            f"Async retry failed for {func.__name__} after {attempt} attempts: {str(e)}"
                        )
                        raise

                    delay = min(delay * exponential_base, max_delay)
                    logger.warning(
                        f"Async retry attempt {attempt}/{max_attempts} for {func.__name__} "
                        f"after {delay:.1f}s due to: {str(e)}"
                    )

                    if on_retry:
                        if asyncio.iscoroutinefunction(on_retry):
                            await on_retry(attempt, delay, e)
                        else:
                            on_retry(attempt, delay, e)

                    await asyncio.sleep(delay)

        return wrapper

    return decorator


class ErrorContext:
    """Context for aggregating error information across operations."""

    def __init__(self, operation_name: str = "unknown") -> None:
        """Initialize error context."""
        self.operation_name = operation_name
        self.errors: list[dict] = []
        self.warnings: list[dict] = []

    def add_error(
        self, step: str, message: str, exception: Optional[Exception] = None
    ) -> None:
        """Add error to context."""
        error_info = {
            "step": step,
            "message": message,
            "timestamp": time.time(),
            "exception_type": type(exception).__name__ if exception else None,
            "exception_message": str(exception) if exception else None,
        }
        self.errors.append(error_info)
        logger.error(f"[{self.operation_name}] {step}: {message}", exc_info=exception)

    def add_warning(self, step: str, message: str) -> None:
        """Add warning to context."""
        warning_info = {
            "step": step,
            "message": message,
            "timestamp": time.time(),
        }
        self.warnings.append(warning_info)
        logger.warning(f"[{self.operation_name}] {step}: {message}")

    def has_errors(self) -> bool:
        """Check if any errors recorded."""
        return len(self.errors) > 0

    def get_summary(self) -> dict:
        """Get error context summary."""
        return {
            "operation": self.operation_name,
            "error_count": len(self.errors),
            "warning_count": len(self.warnings),
            "errors": self.errors,
            "warnings": self.warnings,
        }

    def as_exception(self) -> Exception:
        """Convert to exception for raising."""
        summary = self.get_summary()
        return Exception(f"Operation {self.operation_name} failed: {summary}")


def handle_gracefully(
    default_value: Any = None,
    log_error: bool = True,
) -> Callable:
    """
    Decorator for graceful error handling with default fallback.

    Args:
        default_value: Value to return on error
        log_error: Whether to log the error
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if log_error:
                    logger.error(
                        f"Graceful error in {func.__name__}: {str(e)}",
                        exc_info=True,
                    )
                return default_value

        return wrapper

    return decorator
