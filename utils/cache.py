"""Simple TTL-based caching utilities."""

import time
import logging
from typing import Any, Optional, Callable, Dict
from dataclasses import dataclass
import threading

logger = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    """Cache entry with TTL."""

    value: Any
    created_at: float
    ttl: int  # Time to live in seconds

    def is_expired(self) -> bool:
        """Check if entry has expired."""
        return time.time() - self.created_at > self.ttl


class SimpleCache:
    """Simple in-memory cache with TTL and basic eviction."""

    def __init__(self, max_size: int = 1000) -> None:
        """
        Initialize cache.

        Args:
            max_size: Maximum number of entries before eviction
        """
        self.max_size = max_size
        self.cache: Dict[str, CacheEntry] = {}
        self.lock = threading.RLock()
        self.hits = 0
        self.misses = 0

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        with self.lock:
            if key not in self.cache:
                self.misses += 1
                return None

            entry = self.cache[key]
            if entry.is_expired():
                del self.cache[key]
                self.misses += 1
                return None

            self.hits += 1
            return entry.value

    def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        """Set value in cache."""
        with self.lock:
            # Evict oldest entry if at max size
            if len(self.cache) >= self.max_size and key not in self.cache:
                oldest_key = min(
                    self.cache.keys(),
                    key=lambda k: self.cache[k].created_at,
                )
                del self.cache[oldest_key]
                logger.debug(f"Cache evicted entry: {oldest_key}")

            self.cache[key] = CacheEntry(
                value=value,
                created_at=time.time(),
                ttl=ttl,
            )

    def delete(self, key: str) -> bool:
        """Delete entry from cache."""
        with self.lock:
            if key in self.cache:
                del self.cache[key]
                return True
            return False

    def clear(self) -> None:
        """Clear all entries."""
        with self.lock:
            self.cache.clear()

    def cleanup_expired(self) -> int:
        """Remove expired entries and return count removed."""
        with self.lock:
            expired_keys = [
                key for key, entry in self.cache.items() if entry.is_expired()
            ]
            for key in expired_keys:
                del self.cache[key]
            return len(expired_keys)

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        with self.lock:
            total_requests = self.hits + self.misses
            hit_rate = (
                self.hits / total_requests if total_requests > 0 else 0
            )
            return {
                "size": len(self.cache),
                "max_size": self.max_size,
                "hits": self.hits,
                "misses": self.misses,
                "hit_rate": hit_rate,
                "total_requests": total_requests,
            }


class CachedFunction:
    """Decorator for caching function results."""

    def __init__(self, ttl: int = 3600, max_size: int = 1000) -> None:
        """
        Initialize cached function decorator.

        Args:
            ttl: Time to live for cached results in seconds
            max_size: Maximum cache size
        """
        self.ttl = ttl
        self.cache = SimpleCache(max_size=max_size)

    def __call__(self, func: Callable) -> Callable:
        """Decorate function with caching."""

        def wrapper(*args: Any, **kwargs: Any) -> Any:
            # Generate cache key from function name and arguments
            cache_key = f"{func.__name__}:{args}:{kwargs}"

            # Try to get from cache
            cached_value = self.cache.get(cache_key)
            if cached_value is not None:
                return cached_value

            # Call function and cache result
            result = func(*args, **kwargs)
            self.cache.set(cache_key, result, ttl=self.ttl)
            return result

        # Add cache stats access
        wrapper.cache_stats = self.cache.get_stats
        wrapper.cache_clear = self.cache.clear

        return wrapper


class CacheableDict:
    """Dictionary with TTL values."""

    def __init__(self) -> None:
        """Initialize cacheable dict."""
        self.data: Dict[str, CacheEntry] = {}
        self.lock = threading.RLock()

    def get(self, key: str, default: Any = None) -> Any:
        """Get value with TTL check."""
        with self.lock:
            if key not in self.data:
                return default

            entry = self.data[key]
            if entry.is_expired():
                del self.data[key]
                return default

            return entry.value

    def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        """Set value with TTL."""
        with self.lock:
            self.data[key] = CacheEntry(
                value=value,
                created_at=time.time(),
                ttl=ttl,
            )

    def delete(self, key: str) -> None:
        """Delete key."""
        with self.lock:
            if key in self.data:
                del self.data[key]

    def clear(self) -> None:
        """Clear all."""
        with self.lock:
            self.data.clear()

    def cleanup_expired(self) -> int:
        """Remove expired entries."""
        with self.lock:
            expired_keys = [
                key for key, entry in self.data.items() if entry.is_expired()
            ]
            for key in expired_keys:
                del self.data[key]
            return len(expired_keys)

    def size(self) -> int:
        """Get number of valid entries."""
        with self.lock:
            return len([k for k, v in self.data.items() if not v.is_expired()])


# Global caches for common use cases
_applicant_cache = SimpleCache(max_size=500)  # Applicant profile cache
_risk_rules_cache = SimpleCache(max_size=100)  # Risk rules cache


def get_applicant_cache() -> SimpleCache:
    """Get applicant profile cache."""
    return _applicant_cache


def get_risk_rules_cache() -> SimpleCache:
    """Get risk rules cache."""
    return _risk_rules_cache
