"""Add the five daily slots"""

from datetime import time

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"

SLOTS = [
    (1, time(8, 30), time(9, 50)),
    (2, time(10, 5), time(11, 25)),
    (3, time(11, 40), time(13, 0)),
    (4, time(13, 30), time(14, 50)),
    (5, time(15, 5), time(16, 25)),
]


def upgrade() -> None:
    slots = sa.table(
        "slots",
        sa.column("id", sa.Integer),
        sa.column("starts_at", sa.Time),
        sa.column("ends_at", sa.Time),
    )
    op.bulk_insert(slots, [{"id": i, "starts_at": s, "ends_at": e} for i, s, e in SLOTS])


def downgrade() -> None:
    # Bookings point to slots, so they have to go first.
    op.execute("DELETE FROM bookings")
    op.execute("DELETE FROM slots WHERE id BETWEEN 1 AND 5")
