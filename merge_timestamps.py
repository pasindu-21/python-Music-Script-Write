# merge_timestamps.py
# Merge timestamps.txt and lyrics.txt into timed_lyrics.txt
# Usage: python merge_timestamps.py
# Requires: lyrics.txt must have same (or >=) number of lines as timestamps, one lyric per line.

from pathlib import Path

TS_FILE = "timestamps.txt"
LYRICS_FILE = "lyrics.txt"
OUT_FILE = "timed_lyrics.txt"

def main():
    ts_path = Path(TS_FILE)
    lyrics_path = Path(LYRICS_FILE)
    if not ts_path.exists():
        print(f"{TS_FILE} not found.")
        return
    if not lyrics_path.exists():
        print(f"{LYRICS_FILE} not found.")
        return

    ts_lines = [line.strip() for line in ts_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    lyrics = [line.rstrip("\n") for line in lyrics_path.read_text(encoding="utf-8").splitlines()]

    if not ts_lines:
        print("No timestamps found in", TS_FILE)
        return

    # If there are fewer timestamps than lyrics, we'll attach timestamps to the first N lyrics.
    n = min(len(ts_lines), len(lyrics))
    if len(ts_lines) != len(lyrics):
        print(f"Warning: timestamps ({len(ts_lines)}) and lyrics lines ({len(lyrics)}) differ.")
        print(f"Will merge first {n} lines. You can edit {OUT_FILE} later.")

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        for i in range(n):
            f.write(f"{ts_lines[i]} {lyrics[i]}\n")

    print(f"Created {OUT_FILE} with {n} timestamped lines.")

if __name__ == "__main__":
    main()
