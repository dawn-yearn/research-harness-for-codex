"""Cooperative single-host admission ledger. Units belong to the campaign."""
import argparse
import json
import sqlite3
import sys
from pathlib import Path


def positive(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init")
    init.add_argument("campaign")
    init.add_argument("limit", type=positive)
    reserve = commands.add_parser("reserve")
    reserve.add_argument("campaign")
    reserve.add_argument("job")
    reserve.add_argument("device")
    reserve.add_argument("units", type=positive)
    reserve.add_argument(
        "--dispatch-once", choices=("persistent", "legacy-goal", "manual"), metavar="DRIVER",
        help="Exit 0 only for a fresh reservation, 3 for an active replay. "
             "DRIVER labels this receipt only (persistent, legacy-goal, manual). No job is started.",
    )
    finish = commands.add_parser("finish")
    finish.add_argument("campaign")
    finish.add_argument("job")
    finish.add_argument("used", type=int)
    commands.add_parser("status")
    return parser.parse_args()


def update(db, args):
    if args.command == "init":
        db.execute("CREATE TABLE IF NOT EXISTS budgets (campaign TEXT PRIMARY KEY, cap INTEGER NOT NULL)")
        db.execute("""CREATE TABLE IF NOT EXISTS jobs
                   (campaign TEXT, job TEXT, device TEXT, units INTEGER, used INTEGER,
                    PRIMARY KEY (campaign, job))""")
        db.execute("CREATE UNIQUE INDEX IF NOT EXISTS active_device ON jobs(device) WHERE used IS NULL")
        db.execute("INSERT OR IGNORE INTO budgets VALUES (?, ?)", (args.campaign, args.limit))
        cap, = db.execute("SELECT cap FROM budgets WHERE campaign=?", (args.campaign,)).fetchone()
        if cap != args.limit:
            raise ValueError("existing budget differs; reconcile with its owner")
        return {"campaign": args.campaign, "limit": cap}

    key = (args.campaign, args.job)
    previous = db.execute("SELECT device,units,used FROM jobs WHERE campaign=? AND job=?", key).fetchone()
    if args.command == "finish":
        if not previous or args.used < 0:
            raise ValueError("unknown job or negative usage")
        if previous[2] is not None and previous[2] != args.used:
            raise ValueError("recorded usage differs")
        db.execute("UPDATE jobs SET used=? WHERE campaign=? AND job=?", (args.used, *key))
        return {"used": args.used, "over_reservation": args.used > previous[1]}

    if previous:
        if previous == (args.device, args.units, None):
            return {"reservation": "already active", "job": args.job}
        raise ValueError("job already closed or reservation differs")
    budget = db.execute("SELECT cap FROM budgets WHERE campaign=?", (args.campaign,)).fetchone()
    if not budget:
        raise ValueError("unknown campaign")
    committed, = db.execute("SELECT COALESCE(SUM(COALESCE(used,units)),0) FROM jobs WHERE campaign=?",
                            (args.campaign,)).fetchone()
    if committed + args.units > budget[0]:
        raise ValueError("insufficient budget")
    occupied = db.execute("SELECT campaign,job FROM jobs WHERE device=? AND used IS NULL",
                          (args.device,)).fetchone()
    if occupied:
        raise ValueError(f"device reserved by {occupied[0]}/{occupied[1]}")
    db.execute("INSERT INTO jobs VALUES (?,?,?,?,NULL)", (*key, args.device, args.units))
    return {"reservation": "new", "job": args.job}


def main():
    args = arguments()
    mode = {"init": "rwc", "status": "ro"}.get(args.command, "rw")
    uri = args.database.resolve().as_uri() + "?mode=" + mode
    db = sqlite3.connect(uri, uri=True, timeout=10)
    try:
        if args.command == "status":
            db.row_factory = sqlite3.Row
            db.execute("BEGIN")
            result = {table: [dict(row) for row in db.execute("SELECT * FROM " + table)]
                      for table in ("budgets", "jobs")}
        else:
            db.execute("BEGIN IMMEDIATE")
            result = update(db, args)
            db.commit()
        if args.command == "reserve" and args.dispatch_once:
            # Changing continuation mode never changes the (campaign, job) key.
            # Publish a positive decision only after the transaction commits.
            result["driver"] = args.dispatch_once
            result["dispatch"] = result["reservation"] == "new"
        print(json.dumps(result))
        if result.get("dispatch") is False:
            sys.exit(3)
    finally:
        db.close()


if __name__ == "__main__":
    try:
        main()
    except (ValueError, sqlite3.Error) as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
