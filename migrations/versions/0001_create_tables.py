"""Create rooms, slots and bookings"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None


def upgrade() -> None:
    op.create_table(
        "rooms",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(50), nullable=False, unique=True),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column("capacity", sa.Integer, nullable=False),
        sa.CheckConstraint("capacity > 0", name="ck_rooms_capacity"),
        sa.CheckConstraint("kind IN ('classroom', 'lab')", name="ck_rooms_kind"),
    )
    op.create_table(
        "slots",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("starts_at", sa.Time, nullable=False, unique=True),
        sa.Column("ends_at", sa.Time, nullable=False),
        sa.CheckConstraint("starts_at < ends_at", name="ck_slots_order"),
    )
    op.create_table(
        "bookings",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("room_id", sa.Integer, sa.ForeignKey("rooms.id"), nullable=False),
        sa.Column("slot_id", sa.Integer, sa.ForeignKey("slots.id"), nullable=False),
        sa.Column("day", sa.Date, nullable=False),
        sa.Column("booked_by", sa.String(50), nullable=False),
        sa.Column("attendees", sa.Integer, nullable=False),
        sa.Column("status", sa.String(10), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint("attendees > 0", name="ck_bookings_attendees"),
        sa.CheckConstraint("status IN ('active', 'cancelled')", name="ck_bookings_status"),
    )
    op.create_index(
        "uq_active_booking",
        "bookings",
        ["room_id", "day", "slot_id"],
        unique=True,
        postgresql_where=sa.text("status = 'active'"),
    )


def downgrade() -> None:
    op.drop_table("bookings")
    op.drop_table("slots")
    op.drop_table("rooms")
