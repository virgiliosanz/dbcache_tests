#!/usr/bin/env python3

import argparse
import logging
import subprocess
import sys

from shop import conf

procs = []


def signal_handler(sig, frame):
    for proc in procs:
        proc.terminate()
        proc.kill()

    sys.exit(0)


def main():
    args = command_line()

    logging.info(
        "Running simulation on '%s' with %s verbose for %d minutes with initizalation: %d",
        args.database,
        args.verbose,
        args.duration,
        args.initizalize,
    )

    verbose = ""
    if args.verbose:
        verbose = "-v"

    if args.initizalize:
        cmd = f"uv run simulate.py {verbose} -u init {args.database}"
        subprocess.run(cmd, shell=True)

    for _ in range(conf.navigating_procs):
        cmd = f"uv run simulate.py {verbose} -u navigate -d {args.duration} {args.database}"
        proc = subprocess.Popen(cmd, shell=True)
        procs.append(proc)

    for _ in range(conf.buying_procs):
        cmd = f"uv run simulate.py {verbose} -u buy -d {args.duration} {args.database}"
        proc = subprocess.Popen(cmd, shell=True)
        procs.append(proc)

    for _ in range(conf.review_procs):
        cmd = (
            f"uv run simulate.py {verbose} -u review -d {args.duration} {args.database}"
        )
        proc = subprocess.Popen(cmd, shell=True)
        procs.append(proc)

    for _ in range(conf.shipping_procs):
        cmd = f"uv run simulate.py {verbose} -u ship -d {args.duration} {args.database}"
        proc = subprocess.Popen(cmd, shell=True)
        procs.append(proc)

    for _ in range(conf.restocking_procs):
        cmd = f"uv run simulate.py {verbose} -u restock -d {args.duration} {args.database}"
        proc = subprocess.Popen(cmd, shell=True)
        procs.append(proc)

    for _ in range(conf.marketing_procs):
        cmd = f"uv run simulate.py {verbose} -u marketing -d {args.duration} {args.database}"
        proc = subprocess.Popen(cmd, shell=True)
        procs.append(proc)

    # wait for procceses
    exit_codes = [p.wait() for p in procs]
    print(len(exit_codes))


def command_line() -> argparse.Namespace:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "-i",
        "--initizalize",
        required=False,
        help="Load initial fake data to the database.",
        action="store_true",
    )

    parser.add_argument(
        "-v",
        "--verbose",
        required=False,
        help="Show SQL commands.",
        action="store_true",
    )

    parser.add_argument(
        "-d",
        "--duration",
        required=False,
        type=int,
        default=5,
        help="run the simulation for the number of minutes",
    )

    parser.add_argument(
        "database",
        type=str,
        default="postgresql",
        help="database config to connect. See conf.py",
    )  # option that takes a value

    return parser.parse_args()


if __name__ == "__main__":
    fh = logging.FileHandler("logs/run.log")
    fh.setLevel(logging.INFO)
    logging.basicConfig(
        encoding="utf-8",
        level=logging.INFO,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[fh],
        force=True,
    )
    main()
