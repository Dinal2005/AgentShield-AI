"""Resolve migration credentials from the local environment."""

from alembic import context

from backend.database.config import DatabaseSettings
from backend.database.models import metadata

if context.is_offline_mode():
    context.configure(dialect_name="postgresql", target_metadata=metadata)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = DatabaseSettings().engine(administrative=True)
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=metadata)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()
