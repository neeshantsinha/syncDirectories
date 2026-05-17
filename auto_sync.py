# auto_sync.py
# Two-way directory synchronization with .gitignore-like ignore rules.
#
# Install dependency:
#   pip install watchdog
#
# Run:
#   python auto_sync.py

import os
import time
import shutil
import fnmatch
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# =========================================================
# CONFIGURATION
# =========================================================
DIR_A = r"C:\Users\thesuyasimha\Downloads\syncDirectories\Directory_1"
DIR_B = r"C:\Users\thesuyasimha\Downloads\syncDirectories\Directory_2"

# Ignore patterns (.gitignore-like)
IGNORE_PATTERNS = [
    ".git/",
    ".idea/",
    ".vscode/",
    "__pycache__/",
    "node_modules/",
    "*.log",
    "*.tmp",
    "*.swp",
    ".DS_Store",
    "Thumbs.db",
    ".syncignore",
]

# Prevent infinite sync loops
EVENT_COOLDOWN = 1.0  # seconds
recent_events = {}
# =========================================================


def should_ignore(path, base_dir):
    """
    Returns True if the file/folder should be ignored.
    """
    try:
        rel = os.path.relpath(path, base_dir).replace("\\", "/")
    except ValueError:
        return False

    for pattern in IGNORE_PATTERNS:
        pattern = pattern.strip()
        if not pattern:
            continue

        # Directory pattern
        if pattern.endswith("/"):
            folder = pattern.rstrip("/")
            if rel == folder or rel.startswith(folder + "/"):
                return True

        # Full relative path match
        if fnmatch.fnmatch(rel, pattern):
            return True

        # File name match
        if fnmatch.fnmatch(os.path.basename(rel), pattern):
            return True

    return False


def is_recent(path):
    """
    Prevents duplicate events from causing sync loops.
    """
    now = time.time()
    last = recent_events.get(path)

    if last and (now - last) < EVENT_COOLDOWN:
        return True

    recent_events[path] = now
    return False


def get_target_path(src_path, from_dir, to_dir):
    rel = os.path.relpath(src_path, from_dir)
    return os.path.join(to_dir, rel)


def copy_file(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


class SyncHandler(FileSystemEventHandler):
    def __init__(self, from_dir, to_dir):
        self.from_dir = from_dir
        self.to_dir = to_dir

    def on_created(self, event):
        self._sync(event)

    def on_modified(self, event):
        self._sync(event)

    def _sync(self, event):
        if event.is_directory:
            return

        if should_ignore(event.src_path, self.from_dir):
            return

        if is_recent(event.src_path):
            return

        if not os.path.exists(event.src_path):
            return

        target = get_target_path(
            event.src_path,
            self.from_dir,
            self.to_dir,
        )

        try:
            copy_file(event.src_path, target)
            print(f"[SYNC] {event.src_path} -> {target}")

            # Mark target as recent to avoid loop
            recent_events[target] = time.time()

        except Exception as e:
            print(f"[ERROR SYNC] {e}")

    def on_deleted(self, event):
        if should_ignore(event.src_path, self.from_dir):
            return

        target = get_target_path(
            event.src_path,
            self.from_dir,
            self.to_dir,
        )

        try:
            if os.path.isdir(target):
                shutil.rmtree(target, ignore_errors=True)
            elif os.path.exists(target):
                os.remove(target)

            print(f"[DELETE] {target}")
            recent_events[target] = time.time()

        except Exception as e:
            print(f"[ERROR DELETE] {e}")

    def on_moved(self, event):
        if (
            should_ignore(event.src_path, self.from_dir)
            or should_ignore(event.dest_path, self.from_dir)
        ):
            return

        old_target = get_target_path(
            event.src_path,
            self.from_dir,
            self.to_dir,
        )

        new_target = get_target_path(
            event.dest_path,
            self.from_dir,
            self.to_dir,
        )

        try:
            if os.path.exists(old_target):
                os.makedirs(
                    os.path.dirname(new_target),
                    exist_ok=True,
                )
                shutil.move(old_target, new_target)
            elif os.path.exists(event.dest_path):
                copy_file(event.dest_path, new_target)

            print(f"[MOVE] {old_target} -> {new_target}")
            recent_events[new_target] = time.time()

        except Exception as e:
            print(f"[ERROR MOVE] {e}")


def sync_newer_files(src_dir, dst_dir):
    """
    Copy newer files from src_dir to dst_dir.
    """
    for root, dirs, files in os.walk(src_dir):
        # Skip ignored directories
        dirs[:] = [
            d
            for d in dirs
            if not should_ignore(
                os.path.join(root, d),
                src_dir,
            )
        ]

        for file in files:
            src_file = os.path.join(root, file)

            if should_ignore(src_file, src_dir):
                continue

            rel = os.path.relpath(src_file, src_dir)
            dst_file = os.path.join(dst_dir, rel)

            try:
                if (
                    not os.path.exists(dst_file)
                    or os.path.getmtime(src_file)
                    > os.path.getmtime(dst_file)
                ):
                    copy_file(src_file, dst_file)
                    print(
                        f"[INITIAL SYNC] "
                        f"{src_file} -> {dst_file}"
                    )
            except Exception as e:
                print(f"[ERROR INITIAL SYNC] {e}")


def initial_two_way_sync():
    """
    Perform initial sync in both directions.
    """
    print("Performing initial two-way sync...")

    os.makedirs(DIR_A, exist_ok=True)
    os.makedirs(DIR_B, exist_ok=True)

    sync_newer_files(DIR_A, DIR_B)
    sync_newer_files(DIR_B, DIR_A)

    print("Initial sync completed.")


def main():
    initial_two_way_sync()

    observer = Observer()

    # Watch Directory_1 -> Directory_2
    observer.schedule(
        SyncHandler(DIR_A, DIR_B),
        DIR_A,
        recursive=True,
    )

    # Watch Directory_2 -> Directory_1
    observer.schedule(
        SyncHandler(DIR_B, DIR_A),
        DIR_B,
        recursive=True,
    )

    observer.start()

    print("\nTwo-way sync is running...")
    print(f"Directory 1: {DIR_A}")
    print(f"Directory 2: {DIR_B}")
    print("Press Ctrl+C to stop.\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping sync...")
        observer.stop()

    observer.join()
    print("Sync stopped.")


if __name__ == "__main__":
    main()