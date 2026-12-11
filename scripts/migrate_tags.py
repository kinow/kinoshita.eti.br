#!/usr/bin/env python3

"""
Consolidate blog post tags.

Usage:
    python3 scripts/migrate_tags.py --dry-run
    python3 scripts/migrate_tags.py --report
    python3 scripts/migrate_tags.py --apply

The script:
- Consolidates tags according to TAG_MAPPING.
- Removes deprecated tags.
- Deduplicates tags.
- Preserves unmapped tags.
- Creates backups before modifying files.
"""

import argparse
import re
import shutil
from collections import Counter
from pathlib import Path

import yaml

POSTS_DIR = Path("content/posts")

# Tags mapped to None are removed.
TAG_MAPPING = {
    # Open source
    "opensource": "open source",
    "apache software foundation": "open source",
    "open source": "open source",

    # Semantic web
    "apache jena": "jena",

    # Software development
    "java": "software development",
    "python": "software development",
    "c++": "software development",
    "javascript": "software development",
    "php": "software development",
    "go": "software development",
    "perl": "software development",
    "groovy": "software development",
    "functional programming": "software development",

    # Software testing
    "software quality": "software testing",
    "testlink": "software testing",
    "test anything protocol": "software testing",
    "coverage": "software testing",
    "fuzzing": "software testing",

    # DevOps
    "jenkins": "devops",
    "docker": "devops",
    "containers": "devops",
    "saltstack": "devops",
    "tomcat": "devops",

    # Scientific computing
    "cylc": "scientific computing",
    "workflows": "scientific computing",
    "hpc": "scientific computing",
    "big data": "scientific computing",

    # Art
    "life drawing": "drawing",
    "figurative drawing": "drawing",
    "babies drawing": "drawing",
    "animal drawing": "drawing",
    "natural history drawing": "drawing",
    "sciart": "science illustration",

    "gouache": "painting",

    "vector art": "digital art",
    "low poly": "digital art",
    "inkscape": "digital art",

    # Deprecated generic tags
    "programming": None,
    "writing": None,
    "articles": None,
    "presentations": None,
    "illustrations": None,
    "arts": None,
    "languages": None,

    # Semantic web
    "jena": "semantic web",
    "sparql": "semantic web",
    "skosmos": "semantic web",
    "vocabulary server": "semantic web",
    "apache jena": "semantic web",
    "semantic web": "semantic web",

    # Software development
    "shell script": "software development",
    "linux": "software development",
    "git": "software development",
    "eclipse": "software development",
    "maven": "software development",
    "vuejs": "software development",
    "r": "software development",
    "aws": "software development",
    "jupyter": "software development",
    "graphql": "software development",
    "groovy": "software development",
    "pandas": "software development",
    "zmq": "software development",

    # Data
    "database": "data",
    "sqlite": "data",
    "graphs": "data",
    "graph": "data",
    "cytoscape": "data",

    # Data engineering
    "web crawling": "data engineering",
    "stream processing": "data engineering",

    # Artificial intelligence
    "fuzzy logic": "artificial intelligence",
    "fuzzy sets": "artificial intelligence",

    # DevOps
    "github": "devops",
    "github actions": "devops",

    # Art
    "editorial illustration": "illustration",
    "science illustration": "illustration",
    "colored pencils": "drawing",
    "ink pen": "drawing",
    "sculpting": "sculpture",

    # Writing and languages
    "english": "languages",
    "portuguese": "languages",
    "chinese": "languages",
    "japanese": "languages",
    "language": "languages",
    "translation": "languages",
    "etymology": "languages",

    # Literature
    "science fiction": "literature",
    "books": "literature",

}

BACKUP_DIR = Path("content/posts-tag-backup")


def split_frontmatter(content):
    match = re.match(
        r"\A(---\s*\n)(.*?)(\n---\s*\n?)(.*)\Z",
        content,
        re.DOTALL,
    )

    if not match:
        raise ValueError("Invalid or missing YAML frontmatter")

    return match.groups()


def normalize_tags(tags):
    if not isinstance(tags, list):
        return []

    result = []
    seen = set()

    for tag in tags:
        if not isinstance(tag, str):
            continue

        original = tag.strip()
        normalized = original.lower()

        mapped = TAG_MAPPING.get(normalized, original)

        if mapped is None:
            continue

        mapped = mapped.strip()

        if not mapped:
            continue

        key = mapped.lower()

        if key not in seen:
            result.append(mapped)
            seen.add(key)

    return result


def process_post(path):
    content = path.read_text(encoding="utf-8")

    opening, frontmatter, closing, body = split_frontmatter(content)

    metadata = yaml.safe_load(frontmatter) or {}

    old_tags = metadata.get("tags", [])
    new_tags = normalize_tags(old_tags)

    if old_tags != new_tags:
        metadata["tags"] = new_tags

        # Preserve the original YAML formatting as much as possible.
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

        return old_tags, new_tags, updated_content

    return old_tags, new_tags, None


def collect_posts():
    return sorted(POSTS_DIR.glob("*.md"))


def main():
    parser = argparse.ArgumentParser(
        description="Consolidate blog post tags."
    )

    group = parser.add_mutually_exclusive_group(required=True)

    group.add_argument("--dry-run", action="store_true")
    group.add_argument("--report", action="store_true")
    group.add_argument("--apply", action="store_true")

    args = parser.parse_args()

    posts = collect_posts()

    changes = []
    inventory = Counter()
    untagged = []

    for path in posts:
        old_tags, new_tags, updated_content = process_post(path)

        inventory.update(new_tags)

        if not new_tags:
            untagged.append(path.name)

        if updated_content is not None:
            changes.append(
                (path, old_tags, new_tags, updated_content)
            )

    print("\nTAG MIGRATION")
    print("=" * 65)
    print(f"Posts inspected: {len(posts)}")
    print(f"Posts requiring changes: {len(changes)}")
    print(f"Unique resulting tags: {len(inventory)}")

    if args.report:
        print("\nRESULTING TAG INVENTORY")
        print("-" * 65)

        for tag, count in inventory.most_common():
            print(f"{tag:40} {count:5}")

        print("\nPOSTS WITHOUT TAGS")
        print("-" * 65)

        for name in untagged:
            print(name)

        return

        if args.dry_run:
            print("\nPROPOSED CHANGES")
        print("-" * 65)

        for path, old_tags, new_tags, _ in changes:
            print(f"\n{path.name}")
            print(f"  Before: {old_tags}")
            print(f"  After:  {new_tags}")

        return

    if args.apply:
        if not changes:
            print("\nNo changes required.")
            return

        print("\nApplying changes...")
        print("-" * 65)

        for path, old_tags, new_tags, updated_content in changes:
            backup_path = path.with_suffix(path.suffix + ".bak")

            shutil.copy2(path, backup_path)
            path.write_text(updated_content, encoding="utf-8")

            print(f"Updated: {path.name}")

        print(f"\nMigration complete: {len(changes)} files updated.")
        print("Backups created with .md.bak extension.")


if __name__ == "__main__":
    main()
