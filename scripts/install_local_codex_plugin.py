#!/usr/bin/env python3
"""Install a Codex plugin from GitHub or a local folder into the personal marketplace."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse


def run(cmd: list[str], cwd: Path | None = None) -> None:
    proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None)
    if proc.returncode != 0:
        raise SystemExit(f"Command failed ({proc.returncode}): {' '.join(cmd)}")


def normalize_plugin_name(name: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "-", name.strip().lower())
    value = re.sub(r"-+", "-", value).strip("-")
    if not value:
        raise SystemExit("Unable to derive a plugin name.")
    return value[:64]


def parse_github_url(url: str) -> tuple[str, str, str | None, str | None]:
    parsed = urlparse(url)
    if parsed.netloc.lower() != "github.com":
        raise SystemExit(f"Not a GitHub URL: {url}")

    parts = [p for p in parsed.path.strip("/").split("/") if p]
    if len(parts) < 2:
        raise SystemExit(f"GitHub URL must include owner and repo: {url}")

    owner, repo = parts[0], parts[1]
    if repo.endswith(".git"):
        repo = repo[:-4]

    ref = None
    subdir = None
    if len(parts) >= 4 and parts[2] in {"tree", "blob"}:
        ref = parts[3]
        if len(parts) > 4:
            subdir = "/".join(parts[4:])

    return owner, repo, ref, subdir


def clone_github(url: str, work_root: Path) -> Path:
    owner, repo, ref, subdir = parse_github_url(url)
    clone_url = f"https://github.com/{owner}/{repo}.git"
    checkout = work_root / repo

    cmd = ["git", "clone", "--depth", "1"]
    if ref:
        cmd += ["--branch", ref]
    cmd += [clone_url, str(checkout)]
    run(cmd)

    source = checkout / subdir if subdir else checkout
    if not source.exists():
        raise SystemExit(f"GitHub subdirectory does not exist after clone: {subdir}")
    return source


def locate_plugin_root(source: Path) -> Path:
    direct = source / ".codex-plugin" / "plugin.json"
    if direct.exists():
        return source

    matches = list(source.glob("**/.codex-plugin/plugin.json"))
    if not matches:
        raise SystemExit(
            "No .codex-plugin/plugin.json found. This source does not look like a Codex plugin."
        )
    if len(matches) > 1:
        rels = [str(m.parent.parent.relative_to(source)) for m in matches]
        raise SystemExit(
            "Multiple Codex plugins found. Use a GitHub /tree/ URL or local subdirectory for one plugin:\n"
            + "\n".join(f"- {r}" for r in rels)
        )
    return matches[0].parent.parent


def load_manifest(plugin_root: Path) -> dict:
    manifest_path = plugin_root / ".codex-plugin" / "plugin.json"
    try:
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"Unable to read plugin manifest {manifest_path}: {exc}") from exc

    if not isinstance(payload, dict):
        raise SystemExit("plugin.json must contain a JSON object.")
    if not isinstance(payload.get("name"), str) or not payload["name"].strip():
        raise SystemExit("plugin.json must contain a non-empty string field: name")
    return payload


def copy_plugin(plugin_root: Path, dest_root: Path, plugin_name: str, force: bool) -> Path:
    dest = dest_root / plugin_name
    if dest.exists():
        if not force:
            raise SystemExit(f"Destination already exists: {dest}. Re-run with --force to replace it.")
        shutil.rmtree(dest)

    ignore = shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", "node_modules")
    shutil.copytree(plugin_root, dest, ignore=ignore)
    return dest


def default_marketplace() -> dict:
    return {
        "name": "personal",
        "interface": {"displayName": "Personal"},
        "plugins": [],
    }


def update_marketplace(marketplace_path: Path, plugin_name: str, category: str) -> None:
    if marketplace_path.exists():
        payload = json.loads(marketplace_path.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            raise SystemExit(f"{marketplace_path} must contain a JSON object.")
    else:
        payload = default_marketplace()

    payload.setdefault("name", "personal")
    payload.setdefault("interface", {"displayName": "Personal"})
    plugins = payload.setdefault("plugins", [])
    if not isinstance(plugins, list):
        raise SystemExit("marketplace.json field 'plugins' must be an array.")

    entry = {
        "name": plugin_name,
        "source": {
            "source": "local",
            "path": f"./.codex/plugins/{plugin_name}",
        },
        "policy": {
            "installation": "AVAILABLE",
            "authentication": "ON_INSTALL",
            "products": ["CODEX"],
        },
        "category": category,
    }

    for i, item in enumerate(plugins):
        if isinstance(item, dict) and item.get("name") == plugin_name:
            plugins[i] = entry
            break
    else:
        plugins.append(entry)

    marketplace_path.parent.mkdir(parents=True, exist_ok=True)
    marketplace_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def is_url(value: str) -> bool:
    return value.startswith("https://") or value.startswith("http://")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="GitHub URL or local plugin directory")
    parser.add_argument("--force", action="store_true", help="Replace an existing local plugin directory")
    parser.add_argument("--dest-root", default=str(Path.home() / ".codex" / "plugins"))
    parser.add_argument("--marketplace", default=str(Path.home() / ".agents" / "plugins" / "marketplace.json"))
    args = parser.parse_args()

    source_arg = args.source.strip()
    with tempfile.TemporaryDirectory(prefix="codex-plugin-") as tmp:
        if is_url(source_arg):
            source = clone_github(source_arg, Path(tmp))
        else:
            source = Path(source_arg).expanduser().resolve()
            if not source.exists():
                raise SystemExit(f"Local source does not exist: {source}")

        plugin_root = locate_plugin_root(source)
        manifest = load_manifest(plugin_root)
        manifest_name = normalize_plugin_name(manifest["name"])
        category = "Developer Tools"
        interface = manifest.get("interface")
        if isinstance(interface, dict) and isinstance(interface.get("category"), str):
            category = interface["category"]

        dest = copy_plugin(plugin_root, Path(args.dest_root).expanduser(), manifest_name, args.force)
        update_marketplace(Path(args.marketplace).expanduser(), manifest_name, category)

        print("Installed local Codex plugin:")
        print(f"- Plugin: {manifest_name}")
        print(f"- Version: {manifest.get('version', '(unknown)')}")
        print(f"- Plugin dir: {dest}")
        print(f"- Marketplace: {Path(args.marketplace).expanduser()}")
        print("")
        print("Next: restart Codex, open Plugins, switch to Personal, install the plugin, then start a new thread.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
