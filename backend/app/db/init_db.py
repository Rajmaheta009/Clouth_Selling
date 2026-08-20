"""Automatic Database & Schema Initializer.

Ensures the PostgreSQL/SQLite database and all relational tables
are created automatically upon first run on any device.
"""
import logging
from urllib.parse import urlparse

from sqlalchemy import create_engine, select, text
from sqlalchemy.engine.url import make_url

import app.models  # noqa: F401 - ensure all ORM models are registered in Base
from app.core.config import settings
from app.db.base import Base
from app.db.seed import seed_database
from app.db.session import SessionLocal, engine
from app.models.catalog import Product

logger = logging.getLogger("friends_brand.init_db")


def create_postgres_database_if_not_exists() -> None:
    """Connect to default 'postgres' database and create target database if absent."""
    db_url_str = settings.database_url
    if "sqlite" in db_url_str:
        return

    try:
        parsed_url = make_url(db_url_str)
        target_db = parsed_url.database
        if not target_db or target_db == "postgres":
            return

        # Maintenance connection to 'postgres' system db
        maintenance_url = parsed_url.set(database="postgres")
        temp_engine = create_engine(maintenance_url, isolation_level="AUTOCOMMIT")

        with temp_engine.connect() as conn:
            check_sql = text("SELECT 1 FROM pg_database WHERE datname = :target_db")
            result = conn.execute(check_sql, {"target_db": target_db}).scalar()
            if not result:
                logger.info(f"[DB INIT] Target database '{target_db}' not found. Creating database...")
                conn.execute(text(f'CREATE DATABASE "{target_db}"'))
                logger.info(f"[DB INIT] Target database '{target_db}' created successfully.")
            else:
                logger.info(f"[DB INIT] Database '{target_db}' already exists.")

        temp_engine.dispose()
    except Exception as exc:
        logger.warning(f"[DB INIT] Note: PostgreSQL database creation check skipped or handled: {exc}")


def init_db_and_tables(auto_seed: bool = True) -> None:
    """Create all missing tables and seed initial catalog/users if empty."""
    create_postgres_database_if_not_exists()

    logger.info("[DB INIT] Creating database tables from metadata...")
    Base.metadata.create_all(bind=engine)
    logger.info("[DB INIT] Database tables verified.")

    if auto_seed:
        try:
            with SessionLocal() as db:
                has_products = db.scalar(select(Product.id).limit(1))
                if not has_products:
                    logger.info("[DB INIT] Fresh database detected. Seeding initial catalog and accounts...")
                    seed_database()
        except Exception as exc:
            logger.warning(f"[DB INIT] Auto-seeding notice: {exc}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_db_and_tables(auto_seed=True)
