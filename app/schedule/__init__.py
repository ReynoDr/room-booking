"""Schedule module. Other modules may use only the names listed in __all__."""

from app.schedule.service import get_slot, list_slots

__all__ = ["get_slot", "list_slots"]
