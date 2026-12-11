from pathlib import Path
import frontmatter

POSTS_DIR = Path("content/posts")

for file_path in sorted(POSTS_DIR.rglob("*.md")):
    if file_path.name == "_index.md":
        continue

    try:
        post = frontmatter.load(file_path)
        categories = post.get("categories", [])

        if isinstance(categories, str):
            categories = [categories]

        if "blog" in categories:
            print(f"{post.get('title', '(No title)')}")
            print(f"  File: {file_path}")
            print(f"  Tags: {post.get('tags', [])}")
            print()

    except Exception as e:
        print(f"Error reading {file_path}: {e}")
