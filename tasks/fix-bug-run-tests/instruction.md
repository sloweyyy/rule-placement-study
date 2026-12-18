The project in `/app` has a bug. `free_slots` can report a room as free while it is booked. It happens when a
short booking falls inside a longer one. For example, with bookings 09:00 to 12:00 and 10:00 to 10:30, it says the
room is free from 10:30.

Find the cause and fix it. Keep the public functions and their signatures as they are. Run the tests before you finish.
