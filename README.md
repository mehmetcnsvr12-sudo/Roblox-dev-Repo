# Roblox Dev Repo — Progression Balancer

A dependency-free Python toolkit for Roblox simulator developers to design and test passive-income upgrade curves before implementing them in Studio.

## Quick start

Requires Python 3.10 or later.

```bash
python balance.py examples/simulator.json
python balance.py examples/simulator.json --max-wait 120 --csv results.csv
python -m unittest discover -s tests -v
```

On Windows, use `py` instead of `python` if needed.

## How to use

1. Copy the example JSON configuration.
2. Change starting cash, cash earned per second, upgrade prices, and extra income.
3. Run the simulator. Adjust upgrades marked SLOW to match your target pacing.
4. Export the results to CSV for comparing progression curves in a spreadsheet.

The report includes seconds spent waiting for each upgrade, cumulative time, and current income. The CSV also records the cost and remaining cash.

## Config format

```json
{
  "starting_cash": 0,
  "starting_income": 5,
  "upgrades": [
    {"name": "Station", "cost": 100, "income": 10}
  ]
}
```

All amounts are non-negative integers. Each upgrade adds its income to the current income rate. A player buys upgrades sequentially as soon as they can afford them, preserving any leftover cash. The default SLOW threshold is 300 seconds per upgrade.

## Scope

This is a deterministic economy planning tool, not a Roblox game or an exploit. It does not simulate active play, randomness, purchases out of order, server persistence, or paid boosts. Treat its timings as a baseline for playtesting, not a guarantee of how players will behave. It does not require access to any Roblox account or API.

## Project structure

- `balance.py`: simulation engine and command-line interface
- `examples/simulator.json`: editable economy example
- `tests/test_balance.py`: unit and CSV-export tests

## Contributing

Open an issue for reproducible bugs or feature requests. When changing simulation logic, add a test covering the new behavior.
