# Property Sales France — Agent Context

## Purpose
Property sales around a point in France, from the DVF open data: median price per m², number of sales, average surface and latest sale.

## Architecture

```
custom_components/dvf_france/
├── __init__.py       # Setup, unload
├── client.py         # What is asked to the service, and the reading of its answer (pure functions)
├── coordinator.py    # Polling; the reader in `entry.runtime_data`
├── config_flow.py    # Setup
├── sensor.py         # The sensors
├── diagnostics.py    # Counts only, nothing personal
├── const.py          # Constants, VERSION
└── icons.json        # Icons of the sensors
```

## Rules
- Read the root `CLAUDE.md` first.
- The square that holds your area is sent to the Cerema; the diagnostics hold neither the point nor the sales.
- The integration asks for the sales of the square around your circle, then keeps those whose parcel is inside the circle. A sale without a built surface or a price is left out. The service answers for squares of 0.02° at most, hence the limit of the radius.
- The answers are bounded (`MAX_BYTES`, `TIMEOUT`) and anything unexpected raises `UpdateFailed`: never an empty result shown as a real one.
- The tests mock the service: never call it from a test.
