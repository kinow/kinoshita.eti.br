#!/usr/bin/env python3

import argparse
import re
from pathlib import Path

import yaml


CATEGORY_MAPPING = {
    # Writing
    "blog": "writing",
    "writing": "writing",

    # Technology
    "programming": "technology",
    "opensource": "technology",
    "languages": "technology",

    # Art
    "art": "art",
    "drawing": "art",
    "painting": "art",
    "editorial illustration": "art",
    "digital illustration": "art",
    "low poly": "art",
}

POSTS_DIRECTORY = Path("content/posts")


def extract_frontmatter(content):
    """Extract YAML frontmatter and its surrounding content."""

    match = re.match(
        r"\A(---\r?\n)(.*?)(\r?\n---)(.*)\Z",
        content,
        re.DOTALL,
    )

    if not match:
        return None

    return match.groups()


def migrate_categories(categories):
    """Map existing categories to the new taxonomy."""

    if categories is None:
        return []

    if isinstance(categories, str):
        categories = [categories]

    migrated = []

    for category in categories:
        category = str(category).strip().lower()

        if category not in CATEGORY_MAPPING:
            raise ValueError(
                f"Unknown category: '{category}'"
            )

        new_category = CATEGORY_MAPPING[category]

        if new_category not in migrated:
            migrated.append(new_category)

    return migrated


def process_post(post_path, dry_run=False):
    """Migrate categories in a single post."""

    content = post_path.read_text(encoding="utf-8")
    parts = extract_frontmatter(content)

    if parts is None:
        print(f"SKIP: {post_path} (no frontmatter)")
        return False

    opening, frontmatter, closing, body = parts

    metadata = yaml.safe_load(frontmatter) or {}

    old_categories = metadata.get("categories", [])
    new_categories = migrate_categories(old_categories)

    if old_categories == new_categories:
        return False

    metadata["categories"] = new_categories

    new_frontmatter = yaml.safe_dump(
        metadata,
        allow_unicode=True,
        sort_keys=False,
        default_flow_style=False,
    ).rstrip()

    updated_content = (
            opening
            + new_frontmatter
            + closing
            + body
    )

    print(f"{'WOULD UPDATE' if dry_run else 'UPDATED'}: {post_path}")
    print(f"  {old_categories} -> {new_categories}")

    if not dry_run:
        post_path.write_text(
            updated_content,
            encoding="utf-8",
        )

    return True


def main():
    parser = argparse.ArgumentParser(
        description="Migrate blog categories to art, technology and writing."
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show changes without modifying files.",
    )

    args = parser.parse_args()

    if not POSTS_DIRECTORY.is_dir():
        raise SystemExit(
            f"Posts directory not found: {POSTS_DIRECTORY}"
        )

    posts = sorted(POSTS_DIRECTORY.glob("*.md"))

    updated = 0
    skipped = 0

    for post in posts:
        try:
            if process_post(post, args.dry_run):
                updated += 1
            else:
                skipped += 1

        except Exception as error:
            print(f"ERROR: {post}: {error}")
            raise

    print()
    print("=" * 50)
    print(f"Total posts: {len(posts)}")
    print(f"Updated:     {updated}")
    print(f"Unchanged:   {skipped}")
    print(f"Dry run:     {args.dry_run}")


if __name__ == "__main__":
    main()