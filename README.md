# Local Codex Plugin Installer

中文 | [English](#english)

## 中文

这是一个 Codex 技能，用来在无法使用官方插件市场时，从 GitHub 或本地目录安装 Codex 插件。

典型场景：

- 你的 Codex 走中转站，插件市场不可用或看不到插件。
- 你拿到了一个 GitHub 插件仓库链接，想本地安装。
- 你想先确认一个仓库到底是不是 Codex 插件。
- 你想把插件接入个人本地 marketplace，而不是手动复制到 `cache` 目录。

这个技能会检查插件源中是否存在：

```text
.codex-plugin/plugin.json
```

如果存在，它会把插件复制到：

```text
%USERPROFILE%\.codex\plugins\<plugin-name>
```

并更新个人插件市场：

```text
%USERPROFILE%\.agents\plugins\marketplace.json
```

这样重启 Codex 后，你可以在 `Plugins` 页面切换到 `Personal` 来源，安装或启用这个插件。

## 安装这个技能

Codex 的个人技能目录通常是：

```text
Windows: %USERPROFILE%\.codex\skills
macOS/Linux: ~/.codex/skills
```

安装后，本技能应位于：

```text
%USERPROFILE%\.codex\skills\local-codex-plugin-installer
```

### 方式一：让 Codex 帮你安装

如果你已经有能安装 GitHub skill 的 Codex 技能或助手，可以直接对 Codex 说：

```text
请把这个技能安装到我的 Codex 个人技能目录：
https://github.com/gnailcn/local-codex-plugin-installer
```

安装完成后，重启 Codex 或新开线程，让 Codex 重新加载技能列表。

### 方式二：手动安装

在 PowerShell 中运行：

```powershell
git clone https://github.com/gnailcn/local-codex-plugin-installer.git "$env:USERPROFILE\.codex\skills\local-codex-plugin-installer"
```

如果目录已经存在，先备份或删除旧目录，再重新 clone。

安装完成后，重启 Codex 或新开线程，让 Codex 重新加载技能列表。

## 使用方法

在 Codex 中直接说：

```text
帮我用 local-codex-plugin-installer 安装这个 Codex 插件：https://github.com/owner/repo
```

如果插件在仓库子目录里，可以给出 GitHub tree 链接：

```text
帮我用 local-codex-plugin-installer 安装这个 Codex 插件：https://github.com/owner/repo/tree/main/path/to/plugin
```

### 高级用法：直接运行脚本

通常不需要手动运行 Python 脚本；这是给自动化、排错或不通过 Codex 对话时使用的。

```powershell
python "$env:USERPROFILE\.codex\skills\local-codex-plugin-installer\scripts\install_local_codex_plugin.py" "https://github.com/owner/repo"
```

如果插件在仓库子目录里：

```powershell
python "$env:USERPROFILE\.codex\skills\local-codex-plugin-installer\scripts\install_local_codex_plugin.py" "https://github.com/owner/repo/tree/main/path/to/plugin"
```

如果要覆盖已存在的本地插件：

```powershell
python "$env:USERPROFILE\.codex\skills\local-codex-plugin-installer\scripts\install_local_codex_plugin.py" "https://github.com/owner/repo" --force
```

## 安装插件后的下一步

脚本执行成功后：

1. 完全重启 Codex。
2. 打开 `Plugins`。
3. 切换到 `Personal` 来源。
4. 找到插件并点击安装或启用。
5. 新开线程测试插件是否生效。

## 注意事项

- 这个技能安装的是 Codex 插件，不是普通 skill。
- 如果仓库里没有 `.codex-plugin/plugin.json`，脚本会停止并提示它不是 Codex 插件。
- 不要把插件手动复制到 `%USERPROFILE%\.codex\plugins\cache`；那是 Codex 管理的缓存目录。
- 默认不会修改 `config.toml`，安装和启用动作交给 Codex 插件页面处理。

---

## English

This is a Codex skill for installing Codex plugins from GitHub or a local folder when the official plugin marketplace is unavailable.

Common use cases:

- Your Codex setup uses a relay or proxy and the plugin marketplace is unavailable.
- You have a GitHub plugin repository URL and want to install it locally.
- You want to confirm whether a repository is actually a Codex plugin.
- You want to wire a plugin into a personal local marketplace instead of copying files into the Codex cache.

The skill checks whether the source contains:

```text
.codex-plugin/plugin.json
```

If it does, the script copies the plugin into:

```text
%USERPROFILE%\.codex\plugins\<plugin-name>
```

and updates the personal plugin marketplace:

```text
%USERPROFILE%\.agents\plugins\marketplace.json
```

After restarting Codex, open `Plugins`, switch to the `Personal` source, then install or enable the plugin.

## Install This Skill

The personal Codex skills directory is usually:

```text
Windows: %USERPROFILE%\.codex\skills
macOS/Linux: ~/.codex/skills
```

After installation, this skill should live at:

```text
%USERPROFILE%\.codex\skills\local-codex-plugin-installer
```

### Option 1: Ask Codex To Install It

If you already have a Codex helper or skill that can install GitHub skills, ask Codex:

```text
Please install this skill into my personal Codex skills directory:
https://github.com/gnailcn/local-codex-plugin-installer
```

Restart Codex or start a new thread so Codex can reload the skill list.

### Option 2: Manual Install

Run this in PowerShell:

```powershell
git clone https://github.com/gnailcn/local-codex-plugin-installer.git "$env:USERPROFILE\.codex\skills\local-codex-plugin-installer"
```

If the target directory already exists, back it up or remove it before cloning again.

Restart Codex or start a new thread so Codex can reload the skill list.

## Usage

In Codex, ask:

```text
Use local-codex-plugin-installer to install this Codex plugin: https://github.com/owner/repo
```

For a plugin in a repository subdirectory, provide the GitHub tree URL:

```text
Use local-codex-plugin-installer to install this Codex plugin: https://github.com/owner/repo/tree/main/path/to/plugin
```

### Advanced Usage: Run The Script Directly

Most users do not need to run the Python script manually. It is included for automation, troubleshooting, or use outside a Codex conversation.

```powershell
python "$env:USERPROFILE\.codex\skills\local-codex-plugin-installer\scripts\install_local_codex_plugin.py" "https://github.com/owner/repo"
```

For a plugin in a repository subdirectory:

```powershell
python "$env:USERPROFILE\.codex\skills\local-codex-plugin-installer\scripts\install_local_codex_plugin.py" "https://github.com/owner/repo/tree/main/path/to/plugin"
```

To replace an existing local plugin:

```powershell
python "$env:USERPROFILE\.codex\skills\local-codex-plugin-installer\scripts\install_local_codex_plugin.py" "https://github.com/owner/repo" --force
```

## After Installing A Plugin

After the script succeeds:

1. Fully restart Codex.
2. Open `Plugins`.
3. Switch to the `Personal` source.
4. Install or enable the plugin.
5. Start a new thread to test it.

## Notes

- This skill installs Codex plugins, not plain skills.
- If the source has no `.codex-plugin/plugin.json`, the script stops and reports that it is not a Codex plugin.
- Do not manually copy plugins into `%USERPROFILE%\.codex\plugins\cache`; that directory is managed by Codex.
- The script does not modify `config.toml` by default. Installation and enabling should happen through the Codex plugin UI.
