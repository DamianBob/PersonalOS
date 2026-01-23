#!/usr/bin/env python3
"""
Plays a notification sound to alert user of task completion.
Can be called by orchestration layer when tasks finish.
"""

import subprocess
import sys
from pathlib import Path


def play_notification(sound_name: str = "Glass") -> None:
    """
    Play a system notification sound on macOS.

    Args:
        sound_name: Name of the sound file (without .aiff extension)
                   Default: "Glass"
                   Options: Basso, Blow, Bottle, Frog, Funk, Glass, Hero,
                           Morse, Ping, Pop, Purr, Sosumi, Submarine, Tink
    """
    sound_path = f"/System/Library/Sounds/{sound_name}.aiff"

    # Check if sound file exists
    if not Path(sound_path).exists():
        print(f"Warning: Sound '{sound_name}' not found at {sound_path}")
        print("Falling back to default system beep")
        subprocess.run(["afplay", "/System/Library/Sounds/Glass.aiff"])
        return

    # Play the sound
    try:
        subprocess.run(["afplay", sound_path], check=True)
        print(f"✓ Played notification sound: {sound_name}")
    except subprocess.CalledProcessError as e:
        print(f"Error playing sound: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    # Allow custom sound via command line argument
    sound = sys.argv[1] if len(sys.argv) > 1 else "Glass"
    play_notification(sound)
