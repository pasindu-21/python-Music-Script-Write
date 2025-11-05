# karaoke_sync_fixed.py
# Use with: Me_hitha_sanasa.mp3 and timed_lyrics.txt (timestamp lyric file)
# Requires: pygame
import time, sys
from pathlib import Path
import pygame

AUDIO_FILE = "Me_hitha_sanasa.mp3"
TIMED_FILE = "timed_lyrics.txt"
CHAR_DELAY = 0.10  # seconds per character
PREFETCH_WAIT = 0.05  # short wait to ensure mixer is ready

def read_timed(file_path):
    lines = []
    with open(file_path, "r", encoding="utf-8") as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            parts = raw.split(" ", 1)
            try:
                ts = float(parts[0])
                text = parts[1] if len(parts) > 1 else ""
                lines.append((ts, text))
            except:
                continue
    lines.sort(key=lambda x: x[0])
    return lines

def type_line(line, char_delay=CHAR_DELAY):
    for ch in line:
        sys.stdout.write(ch)
        sys.stdout.flush()
        time.sleep(char_delay)
    sys.stdout.write("\n")
    sys.stdout.flush()

def wait_until_playing(timeout=5.0):
    """Wait until pygame reports music is playing or timeout."""
    start_wait = time.perf_counter()
    while time.perf_counter() - start_wait < timeout:
        try:
            if pygame.mixer.music.get_busy():
                return True
        except Exception:
            pass
        time.sleep(0.01)
    return False

def get_playback_offset_seconds():
    """Return playback position in seconds from pygame.get_pos()."""
    try:
        ms = pygame.mixer.music.get_pos()
        if ms != -1:
            return ms / 1000.0
    except Exception:
        pass
    return None

def main():
    audio = Path(AUDIO_FILE)
    timed = Path(TIMED_FILE)
    if not audio.exists():
        print("Audio not found:", AUDIO_FILE); return
    if not timed.exists():
        print("Timed lyrics not found:", TIMED_FILE); return

    schedule = read_timed(timed)
    if not schedule:
        print("No scheduled lines in", TIMED_FILE); return

    # init mixer
    try:
        pygame.mixer.init(frequency=44100, size=-16, channels=2)
    except Exception:
        try:
            pygame.mixer.init()
        except Exception as e:
            print("Warning: pygame mixer init failed:", e)

    # load and play
    try:
        pygame.mixer.music.load(str(audio))
    except Exception as e:
        print("Error loading audio:", e); return

    pygame.mixer.music.play()
    # small sleep to allow mixer to start up
    time.sleep(PREFETCH_WAIT)

    # wait until pygame reports it's actually playing
    playing = wait_until_playing(timeout=3.0)
    if playing:
        # best: set start_time using perf_counter minus playback offset
        offset = get_playback_offset_seconds()
        if offset is None:
            start_time = time.perf_counter()
        else:
            # If get_pos() returns a small positive value, we subtract it.
            start_time = time.perf_counter() - offset
        print("Playback started; using start_time synced to playback. Offset:", offset)
    else:
        # fallback: just use perf_counter now (less ideal)
        start_time = time.perf_counter()
        print("Warning: unable to detect playback start reliably. Using current clock as start_time.")

    idx = 0
    total = len(schedule)
    try:
        while idx < total:
            now = time.perf_counter() - start_time
            target, text = schedule[idx]
            if now + 0.0001 >= target:  # tiny epsilon
                type_line(text)
                idx += 1
            else:
                # sleep until just before next event to reduce CPU
                time_to_wait = max(0.005, min(0.1, (target - now)/2))
                time.sleep(time_to_wait)
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    # wait until music done
    try:
        while pygame.mixer.music.get_busy():
            time.sleep(0.2)
    except Exception:
        pass

    print("\nFinished.")

if __name__ == "__main__":
    main()
