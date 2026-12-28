#!/usr/bin/env python3

import argparse
import logging

# import books
import movies
# import plays
# import cv
# import hardware
# import software


def main():
    parser = argparse.ArgumentParser(
        description="Manage personal knowledge data."
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging."
    )

    subparsers = parser.add_subparsers(
        dest="domain",
        required=True
    )

    movies.configure_parser(
        subparsers.add_parser("movies", help="Manage movies.")
    )

    # books.configure_parser(
    #     subparsers.add_parser("books", help="Manage books.")
    # )
    #
    # plays.configure_parser(
    #     subparsers.add_parser("plays", help="Manage plays.")
    # )
    #
    # cv.configure_parser(
    #     subparsers.add_parser("cv", help="Manage CV data.")
    # )
    #
    # hardware.configure_parser(
    #     subparsers.add_parser("hardware", help="Manage hardware.")
    # )
    #
    # software.configure_parser(
    #     subparsers.add_parser("software", help="Manage software.")
    # )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s"
    )

    args.func(args)


if __name__ == "__main__":
    main()
