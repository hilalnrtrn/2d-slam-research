"""Offline presentation checks; never execute experiments or write scientific data."""
from __future__ import annotations

import ast
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
REQUIRED_DOCS = (
    "PROJECT_OVERVIEW", "GETTING_STARTED", "ARCHITECTURE", "SIMULATOR",
    "SENSORS", "ALGORITHMS", "EXPERIMENTS", "RESULTS", "RESEARCH_FINDINGS",
    "LIMITATIONS", "REPRODUCIBILITY", "PROJECT_STRUCTURE", "ROADMAP", "FAQ",
    "GLOSSARY", "REPOSITORY_AUDIT", "FIGURE_INDEX", "GITHUB_REPOSITORY_SETUP",
    "GITHUB_RELEASE_CHECKLIST", "FILE_SIZE_AUDIT", "SCIENTIFIC_ACCURACY_AUDIT",
)


def main() -> int:
    errors: list[str] = []
    required = [f"docs/{name}.md" for name in REQUIRED_DOCS]
    required += ["README.md", "README.tr.md", "README_EN.md", "CONTRIBUTING.md", "SECURITY.md",
                 "CODE_OF_CONDUCT.md", "CHANGELOG.md", "requirements.txt", "constraints-reference.txt",
                 ".gitignore", ".github/workflows/ci.yml",
                 ".github/PULL_REQUEST_TEMPLATE.md", "docs/assets/manifest.csv"]
    for name in required:
        if not (ROOT / name).is_file():
            errors.append(f"Missing required presentation file: {name}")
    # CI uses YAML's JSON-compatible syntax so validation needs no YAML package.
    workflow = json.loads((ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8"))
    if set(workflow["on"]) != {"push", "pull_request", "workflow_dispatch"}:
        errors.append("Unexpected CI triggers")
    if workflow.get("permissions") != {"contents": "read"}:
        errors.append("CI permissions must be read-only")
    steps = workflow["jobs"]["checks"]["steps"]
    for step in steps:
        command = step.get("run", "")
        if re.search(r"experiments\.exp_|--suite|--report-only", command):
            errors.append("Scientific experiment/report command present in CI")
    sources = [ROOT / "main.py", ROOT / "demo.py", Path(__file__)]
    for directory in ("simulator", "algorithms", "experiments", "tools"):
        sources.extend((ROOT / directory).glob("*.py"))
    for source in sources:
        try:
            ast.parse(source.read_text(encoding="utf-8-sig"), filename=str(source))
        except SyntaxError as exc:
            errors.append(f"Syntax: {source.relative_to(ROOT)}: {exc}")
    markdown = list(ROOT.glob("*.md")) + list((ROOT / "docs").glob("*.md"))
    markdown += list((ROOT / ".github").rglob("*.md"))
    links = 0
    remote = 0
    mermaid = 0
    directory_names: dict[Path, set[str]] = {}
    for source in markdown:
        text = source.read_text(encoding="utf-8")
        # Check documentation we maintain; historical research records are immutable.
        for diagram in re.findall(r"```mermaid\s*\n(.*?)```", text, re.S):
            mermaid += 1
            if not diagram.strip().startswith("flowchart "):
                errors.append(f"Unsupported Mermaid header: {source.name}")
            if diagram.count('"') % 2:
                errors.append(f"Unbalanced Mermaid quotes: {source.name}")
            declared = set(re.findall(r'\b([A-Za-z][A-Za-z0-9_]*)\["', diagram))
            used = set()
            for left, right in re.findall(r"\b([A-Za-z][A-Za-z0-9_]*)\s*-->\s*([A-Za-z][A-Za-z0-9_]*)\b", diagram):
                used.update((left, right))
            if used - declared:
                errors.append(f"Undeclared Mermaid nodes: {source.name}: {used-declared}")
        # Exclude shell/template examples from link parsing.
        body = re.sub(r"```.*?```", "", text, flags=re.S)
        for match in re.finditer(r"!?\[[^\]\n]*\]\(([^)\n]+)\)", body):
            target = match.group(1).strip().strip("<>")
            if urlsplit(target).scheme in ("https", "http", "mailto"):
                remote += 1
                continue
            target_path, _, anchor = target.partition("#")
            dest = (source.parent / unquote(target_path)).resolve() if target_path else source
            links += 1
            if not dest.is_relative_to(ROOT) or not dest.exists():
                errors.append(f"Missing/local escape: {source.relative_to(ROOT)} -> {target}")
                continue
            # Windows existence is case-insensitive; check exact component spelling for Linux/GitHub.
            cursor = ROOT
            for part in dest.relative_to(ROOT).parts:
                if cursor not in directory_names:
                    directory_names[cursor] = {child.name for child in cursor.iterdir()}
                names = directory_names[cursor]
                if part not in names:
                    errors.append(f"Path case mismatch: {source.name} -> {target}")
                    break
                cursor /= part
            if anchor and dest.suffix == ".md" and dest.parent.name == "docs":
                content = dest.read_text(encoding="utf-8")
                if f'id="{anchor}"' not in content:
                    errors.append(f"Unknown explicit anchor: {source.name} -> {target}")
    asset_manifest = ROOT / "docs/assets/manifest.csv"
    if asset_manifest.exists():
        with asset_manifest.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                dest = ROOT / row["copy_path"]
                if not dest.is_file() or hashlib.sha256(dest.read_bytes()).hexdigest() != row["sha256"]:
                    errors.append(f"Asset checksum mismatch: {row['copy_path']}")
                original = ROOT / row["original_path"]
                # Curated publication clones may keep only the presentation copy.
                if original.exists() and hashlib.sha256(original.read_bytes()).hexdigest() != row["sha256"]:
                    errors.append(f"Original asset mismatch: {row['original_path']}")
    data_manifest = ROOT / "docs/PUBLICATION_DATA_MANIFEST.csv"
    if data_manifest.is_file():
        with data_manifest.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                path = ROOT / row["path"]
                if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                    errors.append(f"Publication data checksum mismatch: {row['path']}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(json.dumps({"result": "PASS", "python_sources": len(sources),
                      "markdown_files": len(markdown), "local_links": links,
                      "external_links_not_requested": remote, "mermaid_static_checks": mermaid,
                      "scope": "Offline links, case, AST, workflow JSON/YAML, asset hashes; no renderer or hosted CI claim"}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
