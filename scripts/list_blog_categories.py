from pathlib import Path
import frontmatter

POSTS_DIR = Path("content/posts")

for file_path in sorted(POSTS_DIR.rglob("*.md")):
    if file_path.name == "_index.md":
        continue

    try:
        post = frontmatter.load(file_path)

        print(f"Title: {post.get('title', '(No title)')}")
        print(f"File:  {file_path}")
        print("Frontmatter:")

        for key, value in post.metadata.items():
            print(f"  {key}: {value}")

        print()

    except Exception as e:
        print(f"Error reading {file_path}: {e}\n")