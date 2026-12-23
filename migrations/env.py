from alembic import context

import app.bookings.models
import app.rooms.models
import app.schedule.models  # noqa: F401
from app.db import Base, engine

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
