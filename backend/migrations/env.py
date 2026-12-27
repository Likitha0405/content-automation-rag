from alembic import context
from sqlalchemy import create_engine, pool

import app.models  # noqa: F401  (registers all the tables)
from app.core.config import get_settings
from app.core.database import Base

# Migrations use Neon's direct address instead of the pooled one
url = get_settings().database_url.get_secret_value().replace("-pooler.", ".")


def run_migrations_online() -> None:
    engine = create_engine(url, poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=Base.metadata)
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()