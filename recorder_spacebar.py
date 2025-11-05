# recorder_spacebar.py
# Press SPACE to mark a timestamp while the song plays (Windows).
# Requirements: pygame
# Run: python recorder_spacebar.py
# Output: timestamps.txt (one timestamp per line, seconds with 2 decimals)

import time
from pathlib import Path
import threading

# Windows-only key reader
import msvcrt

try:
    import pygame
except Exception:
    print("Error: pygame not installed. Run: pip install pygame")
    raise

AUDIO = "Me_hitha_sanasa.mp3"
OUT = "timestamps.txt"

def play_audio(path):
    try:
        pygame.mixer.init(frequency=44100, size=-16, channels=2)
    except Exception:
        try:
            pygame.mixer.init()
        except:
            pass
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.play()
    except Exception as e:
        print("Audio load/play error:", e)
        return False
    return True

def key_listener(t0, timestamps, stop_event):
    """Listen for SPACE key presses and record time offsets."""
    print(">>> Press SPACE to mark a timestamp. Press 'q' then ENTER to stop early.")
    while not stop_event.is_set():
        if msvcrt.kbhit():
            ch = msvcrt.getwch()  # get wide char
            if ch == " ":
                now = time.perf_counter() - t0
                timestamps.append(now)
                print(f"  ⏱ {now:.2f}s")
            elif ch.lower() == "q":
                print("Stop key pressed (q).")
                stop_event.set()
                break
        else:
            time.sleep(0.01)

def main():
    audio_path = Path(AUDIO)
    if not audio_path.exists():
        print(f"Audio file not found: {AUDIO}")
        return

    print("Recorder: pressing SPACE will mark a timestamp (no typing required).")
    input("Press ENTER to start playback and begin marking...")

    ok = play_audio(str(audio_path))
    if not ok:
        return

    start = time.perf_counter()
    timestamps = []
    stop_event = threading.Event()

    listener = threading.Thread(target=key_listener, args=(start, timestamps, stop_event), daemon=True)
    listener.start()

    # Wait until song finishes or user pressed 'q'
    try:
        while pygame.mixer.music.get_busy() and not stop_event.is_set():
            time.sleep(0.1)
    except KeyboardInterrupt:
        stop_event.set()

    # give a moment to flush any last keypress
    time.sleep(0.2)
    stop_event.set()

    if timestamps:
        with open(OUT, "w", encoding="utf-8") as f:
            for t in timestamps:
                f.write(f"{t:.2f}\n")
        print(f"\nSaved {len(timestamps)} timestamps to {OUT}")
    else:
        print("\nNo timestamps recorded.")

if __name__ == "__main__":
    main()
