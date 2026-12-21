"""Update only the image of the gitops-lab container."""
import argparse
import re
from pathlib import Path

PATTERN = re.compile(
    r"(^[ \t]*-[ \t]+name:[ \t]+gitops-lab[ \t]*\n[ \t]*image:[ \t]*)[^\n]+",
    re.MULTILINE,
)
IMAGE = re.compile(r"[a-z0-9][a-z0-9._/:-]*:[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}")


def update(path: Path, image: str) -> bool:
    if not IMAGE.fullmatch(image):
        raise ValueError("Expected a tagged container image without whitespace")
    original = path.read_text(encoding="utf-8")
    updated, count = PATTERN.subn(lambda match: match.group(1) + image, original)
    if count != 1:
        raise ValueError(f"Expected exactly one gitops-lab container, found {count}")
    if updated != original:
        path.write_text(updated, encoding="utf-8")
    return updated != original


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", type=Path, default=Path("k8s/deployment.yaml"))
    parser.add_argument("--image", required=True)
    args = parser.parse_args()
    print("Manifest updated" if update(args.file, args.image) else "Manifest unchanged")
