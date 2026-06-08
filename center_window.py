"""Center a window on screen by partial name match.

Usage:
    python center_window.py <window_name>     # Center a window by (partial) name
    python center_window.py --list            # List all visible windows
    python center_window.py <name> --force    # Center all matches without confirmation

Dependencies:
    pip install pywin32
"""

import argparse
import ctypes
import sys
from difflib import SequenceMatcher

import win32con
import win32gui


def get_screen_size():
    """Return the primary monitor resolution as (width, height) in pixels.

    Uses the Win32 API GetSystemMetrics to query the screen dimensions.
    """
    user32 = ctypes.windll.user32
    return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)


def get_all_windows():
    """Enumerate all visible top-level windows and return them as a list of (hwnd, title) tuples.

    Uses EnumWindows to iterate through every window on the desktop.
    Only windows that are visible and have a non-empty title are included.
    """
    windows = []

    def callback(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title:
                windows.append((hwnd, title))
        return True

    win32gui.EnumWindows(callback, None)
    return windows


def find_matching_windows(name_query, threshold=0.6):
    """Find windows whose titles match the given query string.

    Matching strategy (in priority order):
      1. Exact substring match (score 1.0) - query is contained in the title.
      2. All words present    (score 0.9) - every word from the query appears in the title.
      3. Fuzzy match          (score >= threshold) - uses SequenceMatcher ratio.

    Args:
        name_query: The search string provided by the user.
        threshold:  Minimum similarity ratio (0.0-1.0) for fuzzy matching.

    Returns:
        A list of (hwnd, title, score) tuples sorted by score in descending order.
    """
    windows = get_all_windows()
    query_lower = name_query.lower()
    query_words = query_lower.split()
    matches = []

    for hwnd, title in windows:
        title_lower = title.lower()

        # Priority 1: exact substring match
        if query_lower in title_lower:
            matches.append((hwnd, title, 1.0))
        # Priority 2: all individual words found in title (order-independent)
        elif all(w in title_lower for w in query_words):
            matches.append((hwnd, title, 0.9))
        # Priority 3: fuzzy similarity via SequenceMatcher
        else:
            ratio = SequenceMatcher(None, query_lower, title_lower).ratio()
            if ratio >= threshold:
                matches.append((hwnd, title, ratio))

    # Sort best matches first
    matches.sort(key=lambda x: x[2], reverse=True)
    return matches


def center_window(hwnd):
    """Move and resize a window so it is centered on the primary monitor.

    Steps:
      1. Restore the window if it is minimized or maximized (SW_RESTORE).
      2. Read the current window size via GetWindowRect.
      3. Compute the centered (x, y) position based on screen dimensions.
      4. Reposition the window with SetWindowPos (keeps original size and Z-order).

    Args:
        hwnd: The Win32 handle (HWND) of the target window.
    """
    # Restore window to normal state if minimized/maximized
    win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)

    # Get current window dimensions
    rect = win32gui.GetWindowRect(hwnd)
    win_w = rect[2] - rect[0]
    win_h = rect[3] - rect[1]

    # Calculate centered position
    screen_w, screen_h = get_screen_size()
    x = (screen_w - win_w) // 2
    y = (screen_h - win_h) // 2

    # Move window without resizing or changing Z-order
    win32gui.SetWindowPos(hwnd, win32con.HWND_TOP, x, y, 0, 0,
                          win32con.SWP_NOSIZE | win32con.SWP_NOZORDER)


def main():
    """Parse CLI arguments and orchestrate the window centering workflow.

    Flags:
        --list  (-l): Print all visible windows and exit.
        --force (-f): Center all matching windows without asking for confirmation.
    """
    parser = argparse.ArgumentParser(description="Center a window on screen by name.")
    parser.add_argument("name", nargs="*", help="Window name to search for (partial match)")
    parser.add_argument("-l", "--list", action="store_true", help="List all visible windows")
    parser.add_argument("-f", "--force", action="store_true", help="Center without confirmation")
    args = parser.parse_args()

    # --list: dump every visible window title and exit
    if args.list:
        for hwnd, title in get_all_windows():
            print(f"  [{hwnd}] {title}")
        return

    if not args.name:
        parser.error("the following arguments are required: name")

    query = " ".join(args.name)
    matches = find_matching_windows(query)

    if not matches:
        print(f"No windows found matching '{query}'.")
        sys.exit(1)

    # When multiple windows match and --force is not set, show the list
    if len(matches) > 1 and not args.force:
        print(f"Multiple windows match '{query}':")
        for i, (hwnd, title, score) in enumerate(matches, 1):
            print(f"  {i}. {title}")
        print("\nRe-run with the exact title or use --force to center all.")
        sys.exit(1)

    # Center each matched window
    for hwnd, title, _ in matches:
        center_window(hwnd)
        print(f"Centered: {title}")


if __name__ == "__main__":
    main()
