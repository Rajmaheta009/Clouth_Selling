"""Root script to initialize database and tables directly."""
import logging
from app.db.init_db import init_db_and_tables

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_db_and_tables(auto_seed=True)
