# SyncDirectories

A lightweight Python utility for real-time two-way synchronization between two directories.

Whenever a file or folder is created, modified, renamed, moved, or deleted in either directory, the same change is automatically applied to the other directory.

## Features

- Real-time two-way synchronization
- Syncs file and folder creations
- Detects file modifications
- Mirrors deletions
- Handles rename and move operations
- `.gitignore`-like ignore patterns via `.syncignore`
- Prevents infinite sync loops
- Works on Windows, macOS, and Linux

## Project Structure

```text
syncDirectories/
├── auto_sync.py
├── README.md
├── Directory_1/
│   └── .syncignore
└── Directory_2/
    └── .syncignore
```

## Requirements

- Python 3.8+
- watchdog

## Installation

```bash
pip install watchdog
```

## Configuration

Update these paths in `auto_sync.py`:

```python
DIR_A = r"C:\Users\thesuyasimha\Downloads\syncDirectories\Directory_1"
DIR_B = r"C:\Users\thesuyasimha\Downloads\syncDirectories\Directory_2"
```

### macOS Example

```python
DIR_A = "/Users/neeshant/Downloads/syncDirectories/Directory_1"
DIR_B = "/Users/neeshant/Downloads/syncDirectories/Directory_2"
```

## Running the Script

### Windows

```bash
python auto_sync.py
```

### macOS/Linux

```bash
python3 auto_sync.py
```

## Supported Operations

- Create files and folders
- Modify files
- Delete files and folders
- Rename and move files/folders
- Initial two-way sync (copies newer files in both directions)

## `.syncignore`

Create a `.syncignore` file inside either directory to exclude files and folders.

Example:

```gitignore
.git/
node_modules/
.vscode/
.idea/
*.log
*.tmp
.DS_Store
Thumbs.db
```

## Example Workflow

1. Run the script.
2. Create `Directory_1/test.txt`.
3. The file automatically appears in `Directory_2`.
4. Modify the file in `Directory_2`.
5. Changes sync back to `Directory_1`.
6. Delete the file from either directory.
7. It is removed from the other directory.

## Automatic Startup

### Windows

Create a batch file:

```bat
@echo off
python C:\path\to\syncDirectories\auto_sync.py
```

Press `Win + R`, type `shell:startup`, and place the batch file there.

### macOS

Use `launchd` to run the script automatically at login.

## Troubleshooting

### ModuleNotFoundError: No module named 'watchdog'

```bash
pip install watchdog
```

### python is not recognized

Ensure Python is installed and added to your PATH.

## License

MIT License

## Author

**Neeshant Sinha**

- MCA Student
- Software Developer
- Creator of PullBox
