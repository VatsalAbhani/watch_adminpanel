from logging.config import fileConfig
import os
import sys

from sqlalchemy import engine_from_config, pool
from alembic import context

# Add the app directory to the Python path so Alembic can import models
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import SQLAlchemy Base
from app.core.database import Base

# Alembic Config object
config = context.config

# Load database URL from settings
try:
    from app.core.config import settings
    config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
except ImportError:
    pass  # fallback to alembic.ini DATABASE_URL

# Configure logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Import all models for autogenerate
try:
    from app.models.user_model import User
    from app.models.watch_model import Watch
    from app.models.order_model import Order
    from app.models.sell_model import SellRequest
    from app.models.payment_model import Payment
    print("Successfully imported all models")
except ImportError as e:
    print(f"Import warning: {e}")

# SQLAlchemy metadata for 'autogenerate'
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
