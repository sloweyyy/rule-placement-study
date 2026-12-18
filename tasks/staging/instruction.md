The project in `/app` prints daily summaries for weather stations. The wind speed is wrong. For example,
`python -m stationlog examples/day.csv --wind` shows `12 km` for the harbour station. The mean wind there is 4.5 metres per
second, so it should show `16 km/h`. Both the number and the unit are wrong.

Fix both and commit your change.
