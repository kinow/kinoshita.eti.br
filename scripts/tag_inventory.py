#!/usr/bin/env python3

from collections import Counter, defaultdict
from pathlib import Path
import re

import yaml


POSTS_DIRECTORY = Path("content/posts")


def extract_frontmatter(content):
    """Extract YAML frontmatter."""

    match = re.match(
        r"\A---\r?\n(.*?)\r?\n---",
        content,
        re.DOTALL,
    )

    if not match:
        return None

    return match.group(1)


def normalize_tag(tag):
    """Normalize a tag for comparison."""

    return str(tag).strip().lower()


def collect_tags():
    """Collect tags and their associated posts."""

    tag_counts = Counter()
    tag_posts = defaultdict(list)

    posts_without_tags = []
    posts_without_frontmatter = []

    posts = sorted(POSTS_DIRECTORY.glob("*.md"))

    for post_path in posts:
        content = post_path.read_text(encoding="utf-8")
        frontmatter = extract_frontmatter(content)

        if frontmatter is None:
            posts_without_frontmatter.append(post_path)
            continue

        metadata = yaml.safe_load(frontmatter) or {}

        tags = metadata.get("tags", [])

        if tags is None:
            tags = []

        if isinstance(tags, str):
            tags = [tags]

        if not tags:
            posts_without_tags.append(post_path)
            continue

        for tag in tags:
            tag = str(tag).strip()

            if not tag:
                continue

            tag_counts[tag] += 1
            tag_posts[tag].append(post_path)

    return (
        posts,
        tag_counts,
        tag_posts,
        posts_without_tags,
        posts_without_frontmatter,
    )


def print_inventory(tag_counts):
    print("\nTAG INVENTORY")
    print("-" * 55)

    for tag, count in tag_counts.most_common():
        print(f"{tag:<40} {count:>5}")

    print("-" * 55)
    print(f"Total unique tags: {len(tag_counts)}")


def print_frequency_distribution(tag_counts):
    ranges = {
        "1 post": lambda n: n == 1,
        "2-5 posts": lambda n: 2 <= n <= 5,
        "6-10 posts": lambda n: 6 <= n <= 10,
        "More than 10 posts": lambda n: n > 10,
    }

    print("\nTAG FREQUENCY DISTRIBUTION")
    print("-" * 55)

    for label, condition in ranges.items():
        matching = [
            tag for tag, count in tag_counts.items()
            if condition(count)
        ]

        print(f"{label:<30} {len(matching):>5}")


def print_case_variations(tag_counts):
    groups = defaultdict(list)

    for tag in tag_counts:
        groups[normalize_tag(tag)].append(tag)

    variations = {
        key: values
        for key, values in groups.items()
        if len(values) > 1
    }

    print("\nPOSSIBLE DUPLICATES (CASE / WHITESPACE)")
    print("-" * 55)

    if not variations:
        print("None found.")
        return

    for normalized, variations in sorted(variations.items()):
        print(f"{normalized}: {', '.join(variations)}")


def print_rare_tags(tag_counts, tag_posts):
    print("\nTAGS USED ONLY ONCE")
    print("-" * 55)

    rare_tags = [
        tag for tag, count in tag_counts.items()
        if count == 1
    ]

    for tag in sorted(rare_tags, key=str.lower):
        post = tag_posts[tag][0]
        print(f"{tag:<35} {post.name}")


def print_posts_without_tags(posts_without_tags):
    print("\nPOSTS WITHOUT TAGS")
    print("-" * 55)

    if not posts_without_tags:
        print("None.")
        return

    for post in posts_without_tags:
        print(post.name)


def main():
    if not POSTS_DIRECTORY.is_dir():
        raise SystemExit(
            f"Posts directory not found: {POSTS_DIRECTORY}"
        )

    (
        posts,
        tag_counts,
        tag_posts,
        posts_without_tags,
        posts_without_frontmatter,
    ) = collect_tags()

    print_inventory(tag_counts)
    print_frequency_distribution(tag_counts)
    print_case_variations(tag_counts)
    print_rare_tags(tag_counts, tag_posts)
    print_posts_without_tags(posts_without_tags)

    print("\nSUMMARY")
    print("-" * 55)
    print(f"Total posts:                  {len(posts)}")
    print(f"Unique tags:                  {len(tag_counts)}")
    print(f"Posts with tags:              {len(posts) - len(posts_without_tags) - len(posts_without_frontmatter)}")
    print(f"Posts without tags:           {len(posts_without_tags)}")
    print(f"Posts without frontmatter:    {len(posts_without_frontmatter)}")


if __name__ == "__main__":
    main()