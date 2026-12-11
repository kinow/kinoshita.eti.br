#!/usr/bin/env python3

"""
Move technology-related posts from Writing to Technology.

Usage:
    python3 scripts/reclassify_categories.py --dry-run
    python3 scripts/reclassify_categories.py --apply
"""

import argparse
import re
import shutil
from pathlib import Path

import yaml


POSTS_DIR = Path("content/posts")
BACKUP_DIR = Path("content/posts-category-backup")

SOURCE_CATEGORY = "writing"
TARGET_CATEGORY = "technology"

# Posts containing any of these tags are considered technological.
TECHNOLOGY_TAGS = {
    # Software development
    "software development",
    "programming",
    "functional programming",
    "java",
    "python",
    "javascript",
    "c++",
    "php",
    "r",
    "visual basic",
    "r shiny",

    # Open source
    "open source",
    "opensource",

    # Software testing
    "software testing",
    "software quality",
    "testlink",
    "security",
    "fuzzing",

    # DevOps
    "devops",
    "jenkins",
    "docker",
    "containers",
    "monitoring",

    # Scientific computing
    "scientific computing",
    "bioinformatics",
    "hpc",
    "data",
    "data engineering",
    "natural language processing",

    # Semantic web and data technologies
    "semantic web",
    "jena",
    "skosmos",
    "sparql",
    "sensor web",
    "gis",

    # Other technology
    "shell script",
    "linux",
    "aws",
    "maven",
    "graphql",
    "database",
    "sqlite",
    "web crawling",
    "image processing",
    "stream processing",
    "big data",
    "git",
    "github",
    "github actions",

    "jena",
    "Open Source",
    "Software Development",
    "Scientific Computing"
}


def split_frontmatter(content):
    match = re.match(
        r"\A(---\s*\n)(.*?)(\n---\s*\n?)(.*)\Z",
        content,
        re.DOTALL,
    )

    if not match:
        raise ValueError("Invalid or missing YAML frontmatter")

    return match.groups()


def normalize(value):
    return str(value).strip().lower()


def process_post(path):
    content = path.read_text(encoding="utf-8")

    opening, frontmatter, closing, body = split_frontmatter(content)

    metadata = yaml.safe_load(frontmatter) or {}

    categories = metadata.get("categories", [])
    tags = metadata.get("tags", [])

    if isinstance(categories, str):
        categories = [categories]

    if not isinstance(categories, list):
        return None

    if not isinstance(tags, list):
        tags = []

    normalized_categories = {
        normalize(category)
        for category in categories
    }

    if SOURCE_CATEGORY not in normalized_categories:
        return None

    matching_tags = [
        tag for tag in tags
        if isinstance(tag, str)
           and normalize(tag) in TECHNOLOGY_TAGS
    ]

    if not matching_tags:
        return None

    new_categories = [
        category
        for category in categories
        if normalize(category) != SOURCE_CATEGORY
    ]

    if TARGET_CATEGORY not in {
        normalize(category)
        for category in new_categories
    }:
        new_categories.append("Technology")

    metadata["categories"] = new_categories

    updated_frontmatter = yaml.safe_dump(
        metadata,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    )

    updated_content = (
            opening
            + updated_frontmatter.rstrip()
            + closing
            + body
    )

    return categories, new_categories, matching_tags, updated_content


def main():
    parser = argparse.ArgumentParser(
        description="Reclassify technology posts."
    )

    group = parser.add_mutually_exclusive_group(required=True)

    group.add_argument("--dry-run", action="store_true")
    group.add_argument("--apply", action="store_true")

    args = parser.parse_args()

    posts = sorted(POSTS_DIR.glob("*.md"))

    changes = []

    for path in posts:
        try:
            result = process_post(path)

            if result:
                changes.append((path, *result))

        except Exception as error:
            print(f"ERROR: {path.name}: {error}")

    print("\nCATEGORY RECLASSIFICATION")
    print("=" * 65)
    print(f"Posts inspected: {len(posts)}")
    print(f"Posts to reclassify: {len(changes)}")

    if not changes:
        print("\nNothing to do.")
        return

    print("\nPROPOSED CHANGES")
    print("-" * 65)

    for path, old, new, tags, _ in changes:
        print(f"\n{path.name}")
        print(f"  Categories: {old} -> {new}")
        print(f"  Matching tags: {', '.join(tags)}")

    if args.dry_run:
        print("\nDry run complete. No files modified.")
        return

    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    print("\nAPPLYING CHANGES")
    print("-" * 65)

    for path, old, new, tags, updated_content in changes:
        backup_path = BACKUP_DIR / path.name

        shutil.copy2(path, backup_path)

        path.write_text(
            updated_content,
            encoding="utf-8",
        )

        print(f"Updated: {path.name}")

    print(f"\nUpdated {len(changes)} posts.")
    print(f"Backups saved in: {BACKUP_DIR}")


if __name__ == "__main__":
    main()
