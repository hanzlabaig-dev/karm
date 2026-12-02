# KARM

### Set it once. Get to work.

KARM is a lightweight Windows command-line workspace launcher that helps you open your regular work websites with a single command.

Configure your workspace once. Launch it whenever you need.

## Features

- **One-command launch:** Open your saved websites using `karm`.
- **Custom workspace:** Configure your preferred websites with `karm setup`.
- **Local configuration:** Your settings are stored on your own computer.
- **No account required:** No login, registration or cloud account.
- **Lightweight:** A simple CLI utility built with Python.
- **Windows PATH integration:** Run KARM from PowerShell without navigating to its installation directory.

## Installation

Open PowerShell and run:

```powershell
irm https://raw.githubusercontent.com/psjdeveloper/karm/refs/heads/main/install.ps1 | iex
```

The installer will:

1. Download the latest `karm.exe` from GitHub Releases.
2. Install it in your local Programs directory.
3. Add KARM to your user PATH.
4. Make the `karm` command available in the current PowerShell session.

**Requirements:** Windows and PowerShell.

## Usage

### 1. Open your workspace

```powershell
karm
```

Launches your configured websites.

### 2. Configure your workspace

```powershell
karm setup
```

Set up or update the websites you want KARM to open.

### 3. Open your workspace explicitly

```powershell
karm open
```

Launches your saved workspace.

## Configuration

KARM stores its configuration locally at:

```text
%APPDATA%\KARM\config.json
```

Your workspace configuration stays on your computer.

## Updating KARM

Run the installation command again to download and install the latest release.

## Uninstallation

1. Remove the KARM installation directory:

```powershell
Remove-Item "$env:LOCALAPPDATA\Programs\KARM" -Recurse -Force
```

2. Remove the KARM installation directory from your user PATH.

3. Optionally remove your configuration folder:

```powershell
Remove-Item "$env:APPDATA\KARM" -Recurse -Force
```

## Technology

- Python
- PowerShell installer
- PyInstaller

## Project

**Repository:** https://github.com/psjdeveloper/karm

**Latest Release:** https://github.com/psjdeveloper/karm/releases/tag/v1.0.0

## Contributing

Suggestions, bug reports and contributions are welcome.

Feel free to open an issue or submit a pull request.

## Author

**Prasoon**

---

*KARM — Set it once. Get to work.*
