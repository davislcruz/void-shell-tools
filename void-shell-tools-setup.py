#!/usr/bin/env python3
"""
Void Linux Modern Shell Tools Setup Script
Installs and configures: fd, eza, ripgrep, zoxide, fzf, bat

Usage:
    sudo void-shell-tools-setup.py  # for package installation
    void-shell-tools-setup.py       # for user config only

Author: Buddy the Code Puppy 🐶
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from datetime import datetime


# =============================================================================
# CONFIGURATION
# =============================================================================

PACKAGES = [
    "fd",           # Modern find
    "eza",          # Modern ls
    "ripgrep",      # Modern grep
    "zoxide",       # Smart cd
    "fzf",          # Fuzzy finder
    "bat",          # Modern cat
]

BASHRC_CONFIG = '''# =============================================================================
# MODERN SHELL TOOLS - Auto-configured by void-shell-tools-setup.py
# =============================================================================

# =============================================================================
# EZA ALIASES (modern ls replacement)
# =============================================================================
alias ls='eza'
alias ll='eza -lah'
alias lt='eza --tree --level=2'
alias lsa='eza --all'
alias lta='eza --tree --level=2 --all'
alias tree='eza --tree'
alias tree2='eza --tree --level=2'
alias tree3='eza --tree --level=3'

# =============================================================================
# FUZZY FINDER (fzf)
# =============================================================================
# Use fd instead of find (faster, respects .gitignore, shows hidden files)
export FZF_DEFAULT_COMMAND="fd --type f --hidden --follow --exclude .git"
export FZF_CTRL_T_COMMAND="$FZF_DEFAULT_COMMAND"
export FZF_ALT_C_COMMAND="fd --type d --hidden --follow --exclude .git"

# FZF UI options (colors, layout, preview)
export FZF_DEFAULT_OPTS="
  --height 60%
  --layout=reverse
  --border rounded
  --preview-window=right:50%:wrap
  --color=fg:#c0caf5,bg:#1a1b26,hl:#bb9af7
  --color=fg+:#c0caf5,bg+:#292e42,hl+:#7dcfff
  --color=info:#7aa2f7,prompt:#7dcfff,pointer:#7dcfff
  --color=marker:#9ece6a,spinner:#9ece6a,header:#9ece6a
"

# Key bindings:
# Ctrl+R = fuzzy search command history
# Ctrl+T = fuzzy find files and paste path
# Alt+C  = fuzzy find directories and cd into them
if [ -f /usr/share/fzf/key-bindings.bash ]; then
    source /usr/share/fzf/key-bindings.bash
fi
if [ -f /usr/share/fzf/completion.bash ]; then
    source /usr/share/fzf/completion.bash
fi

# =============================================================================
# SMART CD (zoxide)
# =============================================================================
# This replaces cd with zoxide's smart version that remembers directories
# Usage: `cd proj` jumps to ~/Code/projects after you've been there once
if command -v zoxide &> /dev/null; then
    eval "$(zoxide init bash --cmd cd)"
fi

# =============================================================================
# RIPGREP ALIASES
# =============================================================================
alias rg='rg --smart-case --colors "match:fg:green" --colors "path:fg:blue"'
alias rgi='rg -i'  # case-insensitive

# =============================================================================
# FD ALIASES
# =============================================================================
alias fdf='fd --type f'  # files only
alias fdd='fd --type d'  # dirs only
alias fdh='fd --hidden'  # include hidden

# =============================================================================
# BAT ALIASES (modern cat with syntax highlighting)
# =============================================================================
alias cat='bat --paging=never'
alias batp='bat --paging=always'
export MANPAGER="sh -c 'col -bx | bat -l man -p'"  # colorized man pages

# =============================================================================
# FUZZY FINDER HELPERS
# =============================================================================
alias ff='fzf --preview "bat --style=numbers --color=always {} 2>/dev/null || cat {}"'
alias fb='fzf --preview "bat --style=numbers --color=always {}"'

# =============================================================================
# END MODERN SHELL TOOLS CONFIG
# =============================================================================
'''

# Marker to identify our config block
CONFIG_START_MARKER = "# =============================================================================\n# MODERN SHELL TOOLS - Auto-configured by void-shell-tools-setup.py"
CONFIG_END_MARKER = "# END MODERN SHELL TOOLS CONFIG"


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def run_cmd(cmd, check=True, capture=True):
    """Run a shell command and return output."""
    result = subprocess.run(
        cmd,
        shell=True,
        capture_output=capture,
        text=True
    )
    if check and result.returncode != 0:
        print(f"❌ Command failed: {cmd}")
        print(f"   stderr: {result.stderr}")
        sys.exit(1)
    return result


def is_void_linux():
    """Check if we're running on Void Linux."""
    os_release = Path("/etc/os-release")
    if os_release.exists():
        content = os_release.read_text()
        return "ID=\"void\"" in content or "ID=void" in content
    return False


def check_sudo():
    """Check if we have sudo/root privileges."""
    return os.geteuid() == 0 or shutil.which("sudo") is not None


def get_installed_packages():
    """Get list of installed packages on Void Linux."""
    result = run_cmd("xbps-query -m", check=False)
    if result.returncode == 0:
        return set(result.stdout.strip().split('\n'))
    return set()


def install_packages(packages):
    """Install packages using xbps-install."""
    if os.geteuid() != 0:
        print("🔐 Need root privileges to install packages...")
        # Use sudo
        pkg_list = " ".join(packages)
        cmd = f"sudo xbps-install -S {pkg_list}"
        print(f"📦 Running: {cmd}")
        os.system(cmd)
    else:
        pkg_list = " ".join(packages)
        cmd = f"xbps-install -S {pkg_list}"
        print(f"📦 Running: {cmd}")
        run_cmd(cmd, capture=False)


def backup_file(filepath):
    """Create a timestamped backup of a file."""
    if not filepath.exists():
        return None
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = filepath.with_suffix(f".backup.{timestamp}")
    shutil.copy(filepath, backup_path)
    return backup_path


def remove_old_config(bashrc_content):
    """Remove existing auto-configured block if present."""
    lines = bashrc_content.split('\n')
    new_lines = []
    skip = False
    
    for line in lines:
        if CONFIG_START_MARKER.split('\n')[0] in line:
            skip = True
            continue
        if skip and CONFIG_END_MARKER in line:
            skip = False
            continue
        if not skip:
            new_lines.append(line)
    
    return '\n'.join(new_lines)


def configure_bashrc():
    """Configure .bashrc with modern shell tools."""
    bashrc = Path.home() / ".bashrc"
    
    # Create .bashrc if it doesn't exist
    if not bashrc.exists():
        print(f"📝 Creating new {bashrc}")
        bashrc.write_text("# ~/.bashrc\n\n")
    
    # Backup existing file
    backup = backup_file(bashrc)
    if backup:
        print(f"📋 Backed up existing .bashrc to: {backup}")
    
    # Read existing content
    content = bashrc.read_text()
    
    # Remove old auto-config if present
    content = remove_old_config(content)
    
    # Ensure file ends with newline
    content = content.rstrip() + '\n'
    
    # Append our configuration
    new_content = content + '\n' + BASHRC_CONFIG
    
    # Write updated content
    bashrc.write_text(new_content)
    print(f"✅ Updated {bashrc} with modern shell tools configuration")


def verify_installation():
    """Verify all tools are installed and working."""
    print("\n🔍 Verifying installation...")
    
    tools = {
        'fd': 'fd --version',
        'eza': 'eza --version',
        'rg': 'rg --version',
        'zoxide': 'zoxide --version',
        'fzf': 'fzf --version',
        'bat': 'bat --version',
    }
    
    all_good = True
    for tool, cmd in tools.items():
        result = run_cmd(cmd, check=False, capture=True)
        if result.returncode == 0:
            version = result.stdout.strip().split('\n')[0]
            print(f"  ✅ {tool}: {version}")
        else:
            print(f"  ❌ {tool}: NOT INSTALLED")
            all_good = False
    
    return all_good


def print_summary():
    """Print a summary of configured aliases and features."""
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    🐶 MODERN SHELL TOOLS INSTALLED!                          ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  TOOL       │  REPLACES  │  DESCRIPTION                                     ║
╠═════════════╪════════════╪══════════════════════════════════════════════════╣
║  fd         │  find      │  Fast, colorful file finder                      ║
║  eza        │  ls        │  Modern ls with icons & colors                   ║
║  ripgrep    │  grep      │  Blazing fast search with regex                  ║
║  zoxide     │  cd        │  Smart cd that remembers directories             ║
║  fzf        │  -         │  Fuzzy finder for files, history, etc.           ║
║  bat        │  cat       │  Cat with syntax highlighting & Git              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  KEYBINDINGS (fzf)                                                           ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  Ctrl+R     │  Fuzzy search command history                                 ║
║  Ctrl+T     │  Fuzzy find files and paste path                              ║
║  Alt+C      │  Fuzzy find directories and cd into them                      ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  USEFUL ALIASES                                                              ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  ls         │  eza (colored listing)                                        ║
║  ll         │  eza -lah (detailed + hidden)                                 ║
║  lsa        │  eza --all (show hidden files)                                ║
║  lt         │  eza --tree --level=2 (tree view)                             ║
║  lta        │  eza --tree --level=2 --all (tree + hidden)                   ║
║  cat        │  bat --paging=never (syntax highlighted)                      ║
║  rg         │  rg --smart-case (smart search)                               ║
║  rgi        │  rg -i (case-insensitive)                                     ║
║  ff         │  fzf with bat preview                                         ║
║  fdf        │  fd --type f (files only)                                     ║
║  fdd        │  fd --type d (directories only)                               ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  ZOXIDE (smart cd)                                                           ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  cd <dir>   │  Works normally, but remembers where you go                   ║
║  cd partial │  After visiting ~/Code/projects, 'cd proj' jumps there        ║
╚══════════════════════════════════════════════════════════════════════════════╝

🚀 To activate: Restart your terminal or run: source ~/.bashrc
""")


# =============================================================================
# MAIN
# =============================================================================

def main():
    """Main entry point."""
    print("🐶 Void Linux Modern Shell Tools Setup")
    print("=" * 50)
    
    # Check for Void Linux
    if not is_void_linux():
        print("⚠️  Warning: This script is designed for Void Linux")
        response = input("Continue anyway? [y/N]: ")
        if response.lower() != 'y':
            sys.exit(1)
    
    # Parse arguments
    install_pkgs = True
    config_only = '--config-only' in sys.argv or '-c' in sys.argv
    
    if config_only:
        install_pkgs = False
    
    # Install packages
    if install_pkgs:
        print(f"\n📦 Checking installed packages...")
        installed = get_installed_packages()
        
        # Check which packages need to be installed
        to_install = []
        for pkg in PACKAGES:
            # xbps-query returns package-version, so check prefix
            pkg_installed = any(p.startswith(f"{pkg}-") for p in installed)
            if pkg_installed:
                print(f"  ✅ {pkg} already installed")
            else:
                print(f"  ⏳ {pkg} needs to be installed")
                to_install.append(pkg)
        
        if to_install:
            print(f"\n📦 Installing: {', '.join(to_install)}")
            install_packages(to_install)
        else:
            print("\n✅ All packages already installed!")
    
    # Configure .bashrc
    print("\n📝 Configuring .bashrc...")
    configure_bashrc()
    
    # Verify installation
    verify_installation()
    
    # Print summary
    print_summary()


if __name__ == "__main__":
    if '--help' in sys.argv or '-h' in sys.argv:
        print(__doc__)
        print("""
Options:
    -c, --config-only    Only configure .bashrc, skip package installation
    -h, --help           Show this help message

Examples:
    sudo void-shell-tools-setup.py       # Install packages and configure
    void-shell-tools-setup.py --config-only  # Configure .bashrc only
""")
        sys.exit(0)
    
    main()
