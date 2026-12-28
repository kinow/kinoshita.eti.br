#!/usr/bin/env python3

import argparse
import csv
import getpass
import io
import json
import logging
import os
import re
import sys
import tempfile
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPCookieProcessor, Request, build_opener

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SOURCE_DIR = DATA_DIR / "sources" / "movies"

RATINGS_FILE = SOURCE_DIR / "movielens-ratings.csv"

GRAPH_DIR = DATA_DIR / "graphs"
MOVIES_GRAPH = GRAPH_DIR / "movies.ttl"

SOURCE_FILE = RATINGS_FILE
OUTPUT_FILE = MOVIES_GRAPH


class MovieLens:

    def __init__(self):
        self.base_url = "https://movielens.org/api"
        self.timeout = 30

        self.headers = {
            "Accept": "application/json, text/plain, */*",
            "Accept-Encoding": "gzip, deflate",
            "Accept-Language": "en-US,en;q=0.5",
            "Content-Type": "application/json;charset=utf-8",
            "User-Agent": "Mozilla/5.0"
        }

        self.cookies = CookieJar()
        self.opener = build_opener(
            HTTPCookieProcessor(self.cookies)
        )

    def request(self, url, data=None, headers=None):
        request_headers = self.headers.copy()

        if headers:
            request_headers.update(headers)

        request = Request(
            url,
            data=data,
            headers=request_headers
        )

        return self.opener.open(
            request,
            timeout=self.timeout
        )

    def login(self, username, password):
        if not username or not password:
            raise ValueError("Must provide non-empty credentials.")

        logger.info("Authenticating with MovieLens...")

        url = f"{self.base_url}/sessions"

        payload = json.dumps({
            "userName": username,
            "password": password
        }).encode("utf-8")

        with self.request(
                url,
                data=payload,
                headers={
                    "Referer": "https://movielens.org/login"
                }
        ) as response:
            if not self.cookies:
                raise RuntimeError(
                    "Authentication failed: no session cookie received."
                )

        logger.info("Successfully authenticated.")

    def download_ratings(self):
        logger.info("Downloading MovieLens ratings...")

        url = f"{self.base_url}/users/me/movielens-ratings.csv"

        with self.request(url) as response:
            content = response.read()

        # Validate the downloaded CSV before saving it.
        decoded = content.decode("utf-8-sig")
        reader = csv.reader(io.StringIO(decoded))

        header = next(reader, None)

        if not header or len(header) < 6:
            raise ValueError("Unexpected MovieLens CSV format.")

        rows = list(reader)

        if any(len(row) < 6 for row in rows):
            raise ValueError("Malformed row in MovieLens CSV.")

        logger.info("Downloaded %d rated movies.", len(rows))

        return content

    def fetch(self, username, password):
        self.login(username, password)
        return self.download_ratings()


def fetch(args):
    username = os.environ.get("MOVIELENS_USER")
    password = os.environ.get("MOVIELENS_PASS")

    if not username:
        raise RuntimeError("MOVIELENS_USER environment variable is required.")

    if not password:
        if not sys.stdin.isatty():
            raise RuntimeError(
                "MOVIELENS_PASS environment variable is required "
                "when running non-interactively."
            )

        password = getpass.getpass("MovieLens password: ")

    ml = MovieLens()
    content = ml.fetch(username, password)

    SOURCE_DIR.mkdir(parents=True, exist_ok=True)

    # Write atomically to avoid corrupting an existing file.
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
                mode="wb",
                dir=SOURCE_DIR,
                delete=False
        ) as temp_file:
            temp_path = Path(temp_file.name)
            temp_file.write(content)

        temp_path.replace(RATINGS_FILE)

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()

    logger.info("Saved MovieLens ratings to %s", RATINGS_FILE)


def _turtle_literal(value):
    """Escape a Python string as a Turtle string literal."""
    value = str(value)
    value = value.replace("\\", "\\\\")
    value = value.replace('"', '\\"')
    value = value.replace("\n", "\\n")
    value = value.replace("\r", "\\r")
    return f'"{value}"'


def generate(args):
    logger.info("Generating movies RDF...")

    source = Path(args.source) if args.source else SOURCE_FILE
    output = Path(args.output) if args.output else OUTPUT_FILE

    if not source.exists():
        raise FileNotFoundError(
            f"Movie source file not found: {source}"
        )

    logger.info("Generating movies RDF from %s", source)

    output.parent.mkdir(parents=True, exist_ok=True)

    count = 0

    with source.open("r", encoding="utf-8-sig", newline="") as infile:
        reader = csv.DictReader(infile)

        with output.open("w", encoding="utf-8") as outfile:
            outfile.write(
                '@prefix movies: <https://kinoshita.eti.br/movies#> .\n'
                '@prefix schema: <https://schema.org/> .\n'
                '@prefix dcterms: <http://purl.org/dc/terms/> .\n\n'
            )

            for row in reader:
                movie_id = row["movie_id"].strip()

                if not movie_id:
                    continue

                outfile.write(
                    f'movies:movie_{movie_id} a schema:Movie ;\n'
                )

                outfile.write(
                    f'    dcterms:identifier {_turtle_literal(movie_id)}'
                )

                title = row.get("title", "").strip()

                if title:
                    outfile.write(
                        f' ;\n    schema:name {_turtle_literal(title)}'
                    )

                outfile.write(" .\n\n")

                count += 1

    logger.info("Generated %d movies in %s", count, output)


def validate(args):
    logger.info("Validating movies RDF...")

    output = Path(args.output) if args.output else OUTPUT_FILE

    if not output.exists():
        raise FileNotFoundError(
            f"Movies RDF file not found: {output}"
        )

    if output.stat().st_size == 0:
        raise ValueError("Movies RDF file is empty.")

    content = output.read_text(encoding="utf-8")

    # Check required prefixes.
    required_prefixes = [
        "@prefix movies:",
        "@prefix schema:",
        "@prefix dcterms:",
    ]

    for prefix in required_prefixes:
        if prefix not in content:
            raise ValueError(f"Missing RDF prefix: {prefix}")

    # Find movie declarations.
    movie_subjects = re.findall(
        r"^movies:movie_(\S+) a schema:Movie ;$",
        content,
        re.MULTILINE
    )

    if not movie_subjects:
        raise ValueError("No movies found in RDF.")

    # Check for duplicate MovieLens identifiers.
    if len(movie_subjects) != len(set(movie_subjects)):
        raise ValueError("Duplicate movie identifiers found.")

    # Check that every movie has a dcterms:identifier.
    movie_blocks = re.split(
        r"(?=^movies:movie_\S+ a schema:Movie ;$)",
        content,
        flags=re.MULTILINE
    )

    for block in movie_blocks:
        if not block.startswith("movies:movie_"):
            continue

        if "dcterms:identifier" not in block:
            raise ValueError(
                "Movie without dcterms:identifier found."
            )

    logger.info(
        "Successfully validated %d movies in %s",
        len(movie_subjects),
        output
    )


def configure_parser(parser):
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Fetch movie data from external sources."
    )

    parser.add_argument(
        "--generate",
        action="store_true",
        help="Generate RDF from source data."
    )

    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate generated RDF."
    )

    parser.add_argument(
        "--source",
        help="Path to the source CSV file."
    )

    parser.add_argument(
        "--output",
        help="Path to the generated Turtle file."
    )

    parser.set_defaults(func=run)


def run(args):
    if args.fetch:
        fetch(args)

    if args.generate:
        generate(args)

    if args.validate:
        validate(args)


def main():
    parser = argparse.ArgumentParser(
        description="Manage movie data."
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable debug logging."
    )

    configure_parser(parser)

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s"
    )

    try:
        args.func(args)
    except (HTTPError, URLError, RuntimeError, ValueError) as exc:
        logger.error("%s", exc)
        sys.exit(1)


if __name__ == "__main__":
    main()
