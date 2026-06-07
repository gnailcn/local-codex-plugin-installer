---
name: local-codex-plugin-installer
description: Use when the user wants to install a Codex plugin from a GitHub URL or local plugin folder without using the Codex plugin marketplace, especially when the official plugin directory is unavailable because of proxy, relay, network, or account limitations. Verifies that the source is a Codex plugin by checking `.codex-plugin/plugin.json`, copies it into the local personal plugin directory, and updates the personal Codex marketplace file.
---

# Local Codex Plugin Installer

Install Codex plugins from GitHub or a local folder through a personal local marketplace.

Use this skill when the user gives a GitHub repo/tree URL and asks to install it as a Codex plugin, or when they say the plugin marketplace cannot be used. Do not use this for plain skills unless the source has no `.codex-plugin/plugin.json`; in that case explain that it is not a Codex plugin and route to skill installation instead.

## Target Layout

Default Windows layout:

```text
%USERPROFILE%\.codex\plugins\<plugin-name>
%USERPROFILE%\.agents\plugins\marketplace.json
```

The marketplace entry should use a path relative to `%USERPROFILE%`:

```json
"path": "./.codex/plugins/<plugin-name>"
```

Do not install by copying directly into `%USERPROFILE%\.codex\plugins\cache`. That directory is for Codex-managed installed plugin caches.

## Workflow

1. Get the source URL or local path.
2. Run `scripts/install_local_codex_plugin.py` with the URL or path.
3. If the script says no `.codex-plugin/plugin.json` was found, stop and report that the source is not a Codex plugin.
4. If the destination plugin already exists, do not overwrite unless the user asked to update/reinstall. For updates, pass `--force`.
5. After a successful install, tell the user:
   - restart Codex App completely,
   - open `Plugins`,
   - choose the `Personal` source,
   - install or enable the plugin,
   - start a new thread to test it.

## Commands

Install from a GitHub repository:

```powershell
python "%USERPROFILE%\.codex\skills\local-codex-plugin-installer\scripts\install_local_codex_plugin.py" "https://github.com/owner/repo"
```

Install from a GitHub tree/subdirectory:

```powershell
python "%USERPROFILE%\.codex\skills\local-codex-plugin-installer\scripts\install_local_codex_plugin.py" "https://github.com/owner/repo/tree/main/path/to/plugin"
```

Update an existing local plugin:

```powershell
python "%USERPROFILE%\.codex\skills\local-codex-plugin-installer\scripts\install_local_codex_plugin.py" "https://github.com/owner/repo" --force
```

Install from an already-cloned local plugin folder:

```powershell
python "%USERPROFILE%\.codex\skills\local-codex-plugin-installer\scripts\install_local_codex_plugin.py" "D:\path\to\plugin"
```

## Safety Checks

- Verify `.codex-plugin/plugin.json` exists before copying.
- Read `name`, `version`, and `skills` from the manifest and report them.
- Preserve unrelated existing entries in `marketplace.json`.
- Do not modify `config.toml` by default. Let Codex install/enable the plugin from the UI after restart.
- If the user wants CLI installation, use Codex commands only when `codex plugin` works in the environment. If WindowsApps denies execution, fall back to UI installation.

## Expected Success Message

After the script succeeds, summarize:

```text
Installed local Codex plugin:
- Plugin: <name>
- Version: <version>
- Plugin dir: C:\Users\...\ .codex\plugins\<name>
- Marketplace: C:\Users\...\ .agents\plugins\marketplace.json

Next: restart Codex, open Plugins, switch to Personal, install <name>, then start a new thread.
```
