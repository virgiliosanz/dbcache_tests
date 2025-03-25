#!/usr/bin/env python3

import argparse
import logging

from shop import data, db, usecases


def main():
    args = command_line()

    logging.info(
        "Running for '%s' with initialize: %s verbose: %s for %d minutes",
        args.database,
        args.initialize,
        args.verbose,
        args.duration,
    )

    engine = db.engine(args.database, args.verbose)

    if args.initialize:
        logging.info("Recreating tables")
        db.drop(engine)
        db.create(engine)

        logging.info("Loading Fake data")
        data.load_data(engine)

    logging.info("Running real live simulation")
    usecases.simulate(engine, args.duration)


def command_line() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-i",
        "--initialize",
        required=False,
        help="Initialize the database with fake data.",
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
    fh = logging.FileHandler("simulate.log")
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
