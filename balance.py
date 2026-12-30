"""Model passive-income progression and upgrade pacing in whole seconds."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Upgrade:
    name: str
    cost: int
    income: int  # additional cash per second


@dataclass(frozen=True)
class Step:
    name: str
    cost: int
    wait: int
    elapsed: int
    cash: int
    rate: int


def integer(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return value


def simulate(start_cash: int, start_rate: int, upgrades: list[Upgrade]) -> list[Step]:
    """Buy upgrades in order immediately when affordable; preserve leftover cash."""
    cash = integer(start_cash, "starting_cash")
    rate = integer(start_rate, "starting_income")
    elapsed = 0
    steps = []
    for upgrade in upgrades:
        cost = integer(upgrade.cost, f"{upgrade.name} cost")
        extra = integer(upgrade.income, f"{upgrade.name} income")
        deficit = max(0, cost - cash)
        if deficit and rate == 0:
            raise ValueError(f"Unreachable upgrade: {upgrade.name} (no income)")
        wait = (deficit + rate - 1) // rate if deficit else 0
        elapsed += wait
        cash += wait * rate - cost
        rate += extra
        steps.append(Step(upgrade.name, cost, wait, elapsed, cash, rate))
    return steps


def load_config(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("upgrades"), list):
        raise ValueError("Config must be an object with an upgrades list")
    upgrades = []
    names = set()
    for item in data["upgrades"]:
        if not isinstance(item, dict):
            raise ValueError("Each upgrade must be an object")
        name = item.get("name")
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("Upgrade names must be nonempty and unique")
        names.add(name)
        upgrades.append(Upgrade(name, integer(item.get("cost"), f"{name} cost"),
                                integer(item.get("income"), f"{name} income")))
    return integer(data.get("starting_cash"), "starting_cash"), integer(
        data.get("starting_income"), "starting_income"), upgrades


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--max-wait", type=int, default=300,
                        help="Flag upgrades taking longer than this many seconds")
    parser.add_argument("--csv", type=Path, help="Export results to CSV")
    args = parser.parse_args(argv)
    try:
        integer(args.max_wait, "max wait")
        steps = simulate(*load_config(args.config))
        print(f"{'Upgrade':24} {'Wait(s)':>10} {'Total(s)':>10} {'Rate/s':>10} Status")
        for step in steps:
            status = "SLOW" if step.wait > args.max_wait else "OK"
            print(f"{step.name:24} {step.wait:10} {step.elapsed:10} {step.rate:10} {status}")
        if args.csv:
            with args.csv.open("w", encoding="utf-8", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["upgrade", "cost", "wait_seconds", "elapsed_seconds",
                                 "cash_remaining", "income_per_second", "status"])
                for step in steps:
                    writer.writerow([step.name, step.cost, step.wait, step.elapsed, step.cash,
                                     step.rate, "SLOW" if step.wait > args.max_wait else "OK"])
        return 0
    except (OSError, ValueError, TypeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
