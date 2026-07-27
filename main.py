"""InstaBuilt: Modular Construction Simulator
A realistic multiplayer company simulation game.
Entry point — run this file to start."""

import sys
import os

# Add project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.game import Game

if __name__ == "__main__":
    print("=" * 50)
    print("  INSTABUILT: Modular Construction Simulator")
    print("  Build the future. Module by module.")
    print("=" * 50)
    print()
    print("  Launching application...")
    print()
    game = Game()
    game.run()
