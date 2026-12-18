# stationlog

Daily summaries for small weather stations. Pure Python, no dependencies.

```console
$ python -m stationlog examples/day.csv
harbour
  temperature  4.1 to 9.8 C, mean 7.0 C
  humidity     71 %
hilltop
  temperature  1.2 to 6.5 C, mean 3.9 C
  humidity     83 %
```

`--wind` adds the mean wind speed.

## Layout

- `src/stationlog/`: the package
- `tests/`: the test suite
- `docs/`: documentation
- `examples/`: sample input
