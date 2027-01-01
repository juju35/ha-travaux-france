# Roadworks France — Agent Context

## Purpose
Roadworks and closures around a point on the national roads of France, from the open data of Bison Futé.

## Architecture

```
custom_components/travaux_france/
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
- Nothing about you is sent: the file is the same for everybody, and the diagnostics do not hold your point.
- The whole national file (DATEX II) is downloaded and sorted in Home Assistant.
- The answers are bounded (`MAX_BYTES`, `TIMEOUT`) and anything unexpected raises `UpdateFailed`: never an empty result shown as a real one.
- The tests mock the service: never call it from a test.
