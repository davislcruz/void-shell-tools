# Void Linux Shell Tools Setup 🐶

A Python script that installs and configures modern shell tools on Void Linux (musl).

## What it installs

| Tool | Replaces | Description |
|------|----------|-------------|
| **fd** | `find` | Fast, colorful file finder |
| **eza** | `ls` | Modern ls with icons & colors |
| **ripgrep** | `grep` | Blazing fast search with regex |
| **zoxide** | `cd` | Smart cd that remembers directories |
| **fzf** | - | Fuzzy finder for files, history, etc. |
| **bat** | `cat` | Cat with syntax highlighting & Git |

## Quick Start

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/void-shell-tools.git
cd void-shell-tools

# Run with sudo to install packages and configure
sudo ./void-shell-tools-setup.py
```

Then restart your terminal or run:
```bash
source ~/.bashrc
```

## Usage

```bash
# Full install (packages + config)
sudo void-shell-tools-setup.py

# Config only (skip package installation)
void-shell-tools-setup.py --config-only

# Help
void-shell-tools-setup.py --help
```

## Features

### Keybindings (fzf)
- `Ctrl+R` - Fuzzy search command history
- `Ctrl+T` - Fuzzy find files and paste path
- `Alt+C` - Fuzzy find directories and cd into them

### Aliases

**Eza (ls):**
- `ls` → eza (colored listing)
- `ll` → eza -lah (detailed + hidden)
- `lsa` → eza --all (show hidden files)
- `lt` → eza --tree --level=2 (tree view)
- `lta` → eza --tree --level=2 --all (tree + hidden)

**Ripgrep:**
- `rg` → rg --smart-case (smart search)
- `rgi` → rg -i (case-insensitive)

**fd:**
- `fdf` → fd --type f (files only)
- `fdd` → fd --type d (directories only)

**Bat:**
- `cat` → bat --paging=never (syntax highlighted)
- `batp` → bat --paging=always

**Fuzzy finders:**
- `ff` → fzf with bat preview

### Zoxide (smart cd)
Your `cd` command gets upgraded to remember directories. After visiting `~/Code/projects`, you can just run `cd proj` to jump back!

### Colorized man pages
Man pages are displayed with syntax highlighting via bat.

## Safety Features

- ✅ Creates timestamped backups of `.bashrc` before modifying
- ✅ Idempotent - run multiple times safely
- ✅ Only installs packages that aren't already installed
- ✅ Replaces its own config block on re-runs (no duplicates)

## Requirements

- Void Linux (musl or glibc)
- Python 3.6+
- `sudo` for package installation

## Author

Buddy the Code Puppy 🐶

## License

MIT
