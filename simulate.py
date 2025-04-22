#!/usr/bin/env python3

import argparse
import logging
import os

from shop import data, db, usecases


def main():
    args = command_line()
    logging_conf(args.usecase)

    logging.info(
        "Running '%s' simulation on '%s' with %s verbose for %d minutes",
        args.usecase,
        args.database,
        args.verbose,
        args.duration,
    )
    engine = db.engine(args.database, args.verbose)

    if args.usecase == "init":
        logging.info("Recreating tables")
        db.drop(engine)
        db.create(engine)

        logging.info("Reset Redis")
        data.reset_redis()

        logging.info("Loading Fake data")
        data.load_data(engine)

    elif args.usecase == "navigate":
        usecases.navigate(engine, args.duration)

    elif args.usecase == "buy":
        usecases.buy(engine, args.duration)

    elif args.usecase == "review":
        usecases.review(engine, args.duration)

    elif args.usecase == "ship":
        usecases.ship(engine, args.duration)

    elif args.usecase == "restock":
        usecases.restock(engine, args.duration)

    elif args.usecase == "marketing":
        usecases.marketing(engine, args.duration)


def command_line() -> argparse.Namespace:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "-u",
        "--usecase",
        required=True,
        help="Select the use case to run. Choose init to load fake data in the database",
        choices=["init", "navigate", "buy", "review", "ship", "restock", "marketing"],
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


def logging_conf(usecase: str) -> None:
    fh = logging.FileHandler(f"logs/{usecase}_{os.getpid()}.log")
    fh.setLevel(logging.INFO)
    logging.basicConfig(
        encoding="utf-8",
        level=logging.INFO,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[fh],
        force=True,
    )


if __name__ == "__main__":
    main()
