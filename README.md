# PatroCenterWindows

A small Windows utility to center any window on screen by its title name.

## Requirements

- Windows 10/11
- Python 3.8+
- [pywin32](https://pypi.org/project/pywin32/)

## Installation

```bash
pip install pywin32
```

## Usage

```bash
# Center a window by (partial) name
python center_window.py discord
python center_window.py "spotify premium"

# List all visible windows
python center_window.py --list

# Center all matching windows without confirmation
python center_window.py spotify --force
```

## How Matching Works

1. **Exact substring** -- query is found inside the window title (highest priority).
2. **All words present** -- every word from the query appears in the title, in any order.
3. **Fuzzy match** -- similarity ratio above 60% (via `SequenceMatcher`).

## License

[MIT](LICENSE)
