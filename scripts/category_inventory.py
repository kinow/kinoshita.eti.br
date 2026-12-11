from pathlib import Path
from collections import Counter
import frontmatter

POSTS_DIR = Path("content/posts")

categories = Counter()
uncategorised = []

for file_path in sorted(POSTS_DIR.rglob("*.md")):
    if file_path.name == "_index.md":
        continue

    try:
        post = frontmatter.load(file_path)
        post_categories = post.get("categories", [])

        if isinstance(post_categories, str):
            post_categories = [post_categories]

        if not post_categories:
            uncategorised.append(file_path)
            continue

        for category in post_categories:
            categories[category] += 1

    except Exception as e:
        print(f"Error reading {file_path}: {e}")

print("EXISTING CATEGORIES")
print("-" * 40)

for category, count in categories.most_common():
    print(f"{category:<30} {count:>5}")

print()
print(f"Total categories: {len(categories)}")
print(f"Uncategorised posts: {len(uncategorised)}")
print(f"Total categorised posts: {sum(categories.values())}")
