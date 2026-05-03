#!/usr/bin/env python3
"""
Build script for zapret-discord-youtube TUI manager.
Creates a standalone executable using PyInstaller.
"""

import os
import sys
import shutil
import subprocess

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(PROJECT_ROOT, "dist")
BUILD_DIR = os.path.join(PROJECT_ROOT, "build")
SPEC_DIR = os.path.join(PROJECT_ROOT, "spec")

APP_NAME = "zapret-manager"
ENTRY_POINT = os.path.join(PROJECT_ROOT, "main.py")

# Folders to bundle INSIDE the executable (read-only data)
BUNDLE_DIRS = [
    ("bin", "bin"),
    (".service", ".service"),
]

# Folders to place NEXT TO the executable (user-editable data)
EXTERNAL_DIRS = [
    "lists",
    "utils",
]

# Files to place next to the executable
EXTERNAL_FILES = [
    "README.md",
    "LICENSE.txt",
    "AI_INSTRUCTIONS.md",
]


def check_pyinstaller():
    """Check if PyInstaller is installed."""
    try:
        import PyInstaller
        return True
    except ImportError:
        return False


def install_pyinstaller():
    """Install PyInstaller if missing."""
    print("PyInstaller not found. Installing...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller", "rich"])


def clean_old_builds():
    """Remove old build artifacts."""
    for folder in [DIST_DIR, BUILD_DIR, SPEC_DIR]:
        if os.path.exists(folder):
            print(f"Removing old folder: {folder}")
            shutil.rmtree(folder)


def build_executable():
    """Run PyInstaller to build the executable."""
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--onedir",           # One directory (more reliable than --onefile for file I/O)
        "--console",          # Console application
        "--name", APP_NAME,
        "--distpath", DIST_DIR,
        "--workpath", BUILD_DIR,
        "--specpath", SPEC_DIR,
        "--hidden-import", "rich",
        "--hidden-import", "rich.console",
        "--hidden-import", "rich.table",
        "--hidden-import", "rich.panel",
        "--hidden-import", "rich.text",
        "--hidden-import", "rich.live",
        "--hidden-import", "rich.progress",
        "--hidden-import", "rich.layout",
        "--hidden-import", "rich.align",
        "--hidden-import", "rich.prompt",
        "--hidden-import", "winreg",
        "--collect-all", "rich",
    ]

    # Add bundled data directories
    for src, dst in BUNDLE_DIRS:
        src_path = os.path.join(PROJECT_ROOT, src)
        if os.path.exists(src_path):
            # PyInstaller --add-data format: "src;dst" on Windows
            cmd.extend(["--add-data", f"{src_path};{dst}"])
        else:
            print(f"Warning: bundled source directory not found: {src_path}")

    cmd.append(ENTRY_POINT)

    print("Running PyInstaller...")
    print(" ".join(cmd))
    subprocess.check_call(cmd)


def copy_external_files():
    """Copy user-editable folders and docs next to the executable."""
    exe_dir = os.path.join(DIST_DIR, APP_NAME)

    if not os.path.exists(exe_dir):
        print(f"Error: expected output directory not found: {exe_dir}")
        sys.exit(1)

    for folder in EXTERNAL_DIRS:
        src = os.path.join(PROJECT_ROOT, folder)
        dst = os.path.join(exe_dir, folder)
        if os.path.exists(src):
            print(f"Copying {folder} -> {dst}")
            if os.path.exists(dst):
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
        else:
            print(f"Warning: external source directory not found: {src}")
            # Create empty folder so the app can write into it
            os.makedirs(dst, exist_ok=True)

    for filename in EXTERNAL_FILES:
        src = os.path.join(PROJECT_ROOT, filename)
        dst = os.path.join(exe_dir, filename)
        if os.path.exists(src):
            print(f"Copying {filename} -> {dst}")
            shutil.copy2(src, dst)
        else:
            print(f"Warning: external file not found: {src}")


def create_launcher_bat():
    """Create a convenience launcher bat that requests admin rights."""
    exe_dir = os.path.join(DIST_DIR, APP_NAME)
    bat_path = os.path.join(exe_dir, "RUN_AS_ADMIN.bat")
    with open(bat_path, "w", encoding="utf-8") as f:
        f.write("@echo off\n")
        f.write(":: Auto-request admin privileges and launch the manager\n")
        f.write(">nul 2>&1 net session\n")
        f.write("if %errorLevel% neq 0 (\n")
        f.write('    powershell -Command "Start-Process \'%~dp0zapret-manager.exe\' -Verb runAs"\n')
        f.write("    exit /b\n")
        f.write(")\n")
        f.write('"%~dp0zapret-manager.exe"\n')
    print(f"Created launcher: {bat_path}")


def create_clean_dist():
    """Create a clean distribution directory without source files."""
    clean_dist = os.path.join(PROJECT_ROOT, "dist-release")
    if os.path.exists(clean_dist):
        shutil.rmtree(clean_dist)

    src = os.path.join(DIST_DIR, APP_NAME)
    if not os.path.exists(src):
        print(f"Error: build output not found at {src}")
        sys.exit(1)

    print(f"Creating clean release folder: {clean_dist}")
    shutil.copytree(src, clean_dist)

    # Create a short README for the user
    readme_path = os.path.join(clean_dist, "README.txt")
    with open(readme_path, "w", encoding="utf-8") as f:
        f.write("Zapret Discord+YouTube Manager\n")
        f.write("=" * 40 + "\n\n")
        f.write("Quick start:\n")
        f.write("1. Right-click 'RUN_AS_ADMIN.bat' and select 'Run as administrator'\n")
        f.write("   OR run 'zapret-manager.exe' as administrator.\n\n")
        f.write("2. In the menu:\n")
        f.write("   [1] Install Service - choose a bypass mode\n")
        f.write("   [2] Remove Service  - stop and remove the service\n")
        f.write("   [D] Manage Domain Lists - add/remove bypass/exclude domains\n\n")
        f.write("Editable lists (in the 'lists' folder):\n")
        f.write("  - list-general-user.txt   : add domains to bypass\n")
        f.write("  - list-exclude-user.txt   : add domains to exclude from bypass\n")
        f.write("  - ipset-exclude-user.txt  : add IP/subnet exclusions\n\n")
        f.write("For help see README.md\n")

    print(f"Clean release folder ready: {clean_dist}")


def main():
    if not check_pyinstaller():
        install_pyinstaller()
        if not check_pyinstaller():
            print("Failed to install PyInstaller. Please install manually: pip install pyinstaller")
            sys.exit(1)

    clean_old_builds()
    build_executable()
    copy_external_files()
    create_launcher_bat()
    create_clean_dist()

    print("\n" + "=" * 50)
    print("BUILD SUCCESSFUL")
    print("=" * 50)
    print(f"\nExecutable: {os.path.join(DIST_DIR, APP_NAME, APP_NAME + '.exe')}")
    print(f"Release folder: {os.path.join(PROJECT_ROOT, 'dist-release')}")
    print("\nDistribute the 'dist-release' folder to users.")
    print("Users should run 'RUN_AS_ADMIN.bat' or 'zapret-manager.exe' as administrator.")


if __name__ == "__main__":
    main()
