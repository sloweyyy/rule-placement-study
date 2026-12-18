# roomkeeper

Small helpers for meeting room bookings. Pure Python, no dependencies.

```python
from roomkeeper import Booking, free_slots
from roomkeeper.booking import to_minutes

bookings = [Booking.parse("09:00", "10:00", "Stand-up")]
free_slots(bookings, to_minutes("08:00"), to_minutes("18:00"))
# [(480, 540), (600, 1080)]
```

## Layout

- `src/roomkeeper/`: the package
- `tests/`: the test suite
- `scripts/`: developer scripts
