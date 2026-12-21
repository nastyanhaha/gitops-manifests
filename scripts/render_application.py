"""Render the Argo CD Application for the chosen public Git repository."""
import argparse
import json
import re
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--repo-url", required=True)
parser.add_argument("--revision", default="main")
parser.add_argument("--output", type=Path, required=True)
args = parser.parse_args()
if not re.fullmatch(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:\.git)?", args.repo_url):
    parser.error("--repo-url must be a GitHub HTTPS repository URL")
if not re.fullmatch(r"[A-Za-z0-9_./-]+", args.revision):
    parser.error("--revision must be a Git revision name")
template = Path(__file__).resolve().parents[1] / "infra" / "argocd-application.yaml"
text = template.read_text(encoding="utf-8")
text = text.replace('"REPOSITORY_URL"', json.dumps(args.repo_url))
text = text.replace('"REVISION"', json.dumps(args.revision))
args.output.parent.mkdir(parents=True, exist_ok=True)
args.output.write_text(text, encoding="utf-8")
print(f"Created {args.output}")
