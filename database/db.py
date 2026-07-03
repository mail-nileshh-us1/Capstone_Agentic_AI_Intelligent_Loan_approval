import os
from typing import Optional, Generator
from urllib.parse import quote_plus
from sqlalchemy import create_engine, Engine, event, text
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from sqlalchemy.pool import QueuePool
import logging

logger = logging.getLogger(__name__)

Base = declarative_base()


class DatabaseConfig:
    """Database configuration from environment variables."""

    def __init__(self) -> None:
        self.host: str = os.getenv("MYSQL_HOST", "localhost")
        self.port: int = int(os.getenv("MYSQL_PORT", "3306"))
        self.database: str = os.getenv("MYSQL_DATABASE", "ApplicantDB")
        self.username: str = os.getenv("MYSQL_USERNAME", "root")
        self.password: str = os.getenv("MYSQL_PASSWORD", "Tek@12345")

    def get_url(self) -> str:
        """Generate MySQL connection URL."""
        if self.password:
            encoded_password = quote_plus(self.password)
            return f"mysql+pymysql://{self.username}:{encoded_password}@{self.host}:{self.port}/{self.database}"
        return f"mysql+pymysql://{self.username}@{self.host}:{self.port}/{self.database}"


class DatabaseManager:
    """Manages database connections and session creation with connection pooling."""

    def __init__(self, config: Optional[DatabaseConfig] = None) -> None:
        self.config: DatabaseConfig = config or DatabaseConfig()
        self.engine: Optional[Engine] = None
        self.SessionLocal: Optional[sessionmaker] = None

    def init_db(self) -> Engine:
        """Initialize database engine with connection pooling."""
        try:
            db_url: str = self.config.get_url()

            self.engine = create_engine(
                db_url,
                poolclass=QueuePool,
                pool_size=20,
                max_overflow=40,
                pool_pre_ping=True,
                pool_recycle=3600,
                echo=False,
                connect_args={
                    "charset": "utf8mb4",
                    "connect_timeout": 30,
                },
            )

            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )

            self._test_connection()
            logger.info(
                f"Database connection initialized: {self.config.host}:{self.config.port}/{self.config.database}"
            )
            return self.engine

        except Exception as e:
            logger.error(f"Failed to initialize database: {str(e)}")
            raise

    def _test_connection(self) -> None:
        """Test database connectivity."""
        if not self.engine:
            raise RuntimeError("Engine not initialized")

        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Database connection test successful")
        except Exception as e:
            logger.error(f"Database connection test failed: {str(e)}")
            raise

    def get_session(self) -> Session:
        """Get a database session."""
        if not self.SessionLocal:
            raise RuntimeError("Database not initialized. Call init_db() first.")
        return self.SessionLocal()

    def close_db(self) -> None:
        """Close database connections and dispose of the pool."""
        if self.engine:
            self.engine.dispose()
            logger.info("Database connections closed")


_db_manager: Optional[DatabaseManager] = None


def init_db() -> DatabaseManager:
    """Initialize and return the global database manager."""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
        _db_manager.init_db()
    return _db_manager


def get_db() -> Generator[Session, None, None]:
    """Dependency for FastAPI to get database session."""
    db_manager: DatabaseManager = init_db()
    db: Session = db_manager.get_session()
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Database session error: {str(e)}")
        raise
    finally:
        db.close()


def get_engine() -> Engine:
    """Get the database engine."""
    db_manager: DatabaseManager = init_db()
    if not db_manager.engine:
        raise RuntimeError("Database not initialized")
    return db_manager.engine


def shutdown_db() -> None:
    """Shutdown database connections (call on application shutdown)."""
    global _db_manager
    if _db_manager:
        _db_manager.close_db()
        _db_manager = None
