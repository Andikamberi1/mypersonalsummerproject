"""Race system — competitive promotion boosts every 5 minutes.

How it works:
1. Every minigame completion increments a counter for the current player
2. Every 5 minutes (300 seconds of gameplay), the race resolves:
   - Player with most minigames completed gets +25% promotion chance
   - 2nd place gets +15%
   - 3rd gets +5%
3. Boost lasts until next race tick
4. Results are displayed on HUD and pushed to Supabase leaderboard

If no Supabase connection, runs fully local (single-player race against bot opponents).
"""

import time
import random
import math
from dataclasses import dataclass, field
from typing import List, Dict

@dataclass
class RaceEntry:
    name: str
    minigames_done: int = 0
    promotion_boost: float = 0.0  # 0.0 - 1.0 (percentage)
    is_player: bool = False

class RaceSystem:
    """Tracks minigame completions and resolves races every 5 minutes."""
    
    RACE_INTERVAL = 300  # seconds (5 min)
    TARGET_COMPLETIONS = 10  # completions to fill the progress bar
    BOOSTS = {1: 0.25, 2: 0.15, 3: 0.05}  # rank → boost percentage
    
    def __init__(self):
        self.entries: Dict[str, RaceEntry] = {}
        self.player_name = "You"
        self.player_boost = 0.0
        self.last_race_time = time.time()
        self.next_race_time = self.last_race_time + self.RACE_INTERVAL
        self.race_count = 0
        self.last_winner = ""
        self.last_standings: List[RaceEntry] = []
        self.player_completions = 0  # local quick-access counter
        self._generate_bots()
    
    def _generate_bots(self, count=8):
        """Create AI competitors."""
        bot_names = [
            "AliceW", "BobBuilder99", "ConstructPro", "SteelMaster",
            "ModuQueen", "BuildFast42", "CraneKing", "WeldWiz",
            "ArchMaven", "SiteBoss88", "DrillSgt", "FramePro",
        ]
        for name in random.sample(bot_names, min(count, len(bot_names))):
            self.entries[name] = RaceEntry(name=name, minigames_done=0, is_player=False)
    
    def register_player(self, name):
        """Register the human player."""
        self.player_name = name
        if name not in self.entries:
            self.entries[name] = RaceEntry(name=name, minigames_done=0, is_player=True)
        else:
            self.entries[name].is_player = True
    
    def add_minigame_completion(self):
        """Call after each career minigame shift."""
        name = self.player_name
        if name not in self.entries:
            self.register_player(name)
        self.entries[name].minigames_done += 1
        self.player_completions += 1
    
    def _bot_activity(self):
        """Simulate bot activity between races. Bots actively play minigames."""
        for name, entry in self.entries.items():
            if entry.is_player: continue
            # Bots complete 2-8 minigames per interval — active competitors
            entry.minigames_done += random.randint(2, 8)
    
    def get_time_remaining(self):
        """Seconds until next race resolution."""
        return max(0, self.next_race_time - time.time())
    
    def get_progress_frac(self):
        """How full the race bar is — based on player's minigame completions vs target."""
        player = self.entries.get(self.player_name)
        if not player: return 0.0
        return min(1.0, player.minigames_done / self.TARGET_COMPLETIONS)
    
    def get_time_progress(self):
        """Time-based progress for the countdown display."""
        elapsed = time.time() - self.last_race_time
        return min(1.0, elapsed / self.RACE_INTERVAL)
    
    def tick(self):
        """Call every frame. Returns True if race just resolved."""
        now = time.time()
        if now < self.next_race_time:
            return False
        
        # Race resolution!
        self._resolve_race()
        self.race_count += 1
        self.last_race_time = now
        self.next_race_time = now + self.RACE_INTERVAL
        return True
    
    def _resolve_race(self):
        """Determine winners, apply boosts, reset counters."""
        self._bot_activity()
        ranked = sorted(self.entries.values(), key=lambda e: -e.minigames_done)
        self.last_standings = ranked[:5]
        
        winner_name = ""
        for i, entry in enumerate(ranked):
            rank = i + 1
            boost = self.BOOSTS.get(rank, 0.0)
            entry.promotion_boost = boost
            if entry.is_player:
                self.player_boost = boost
            if rank == 1:
                winner_name = entry.name
                self.last_winner = winner_name
        
        if not self.last_winner:
            self.last_winner = ranked[0].name if ranked else "Nobody"
        
        # ── Auto-unlock next career for the winner ──
        if self.player_boost > 0:
            self._award_next_career()
        
        # Reset counters for next race
        for entry in self.entries.values():
            entry.minigames_done = 0
        self.player_completions = 0
    
    def get_player_boost(self):
        """Current promotion boost for the player (0.0 to 1.0)."""
        # Decay boost toward 0 after race ends
        # (boost stays until next race resolution)
        return self.player_boost
    
    def get_standings_snapshot(self):
        """Current race standings for HUD display."""
        ranked = sorted(self.entries.values(), key=lambda e: -e.minigames_done)
        return ranked[:8]

    def _award_next_career(self):
        """Auto-unlock the next best locked career for the winning player."""
        try:
            from .constants import CAREERS
            from .state import state
            sorted_careers = sorted(CAREERS.items(), key=lambda x: x[1].unlock_level)
            for cid, career in sorted_careers:
                if cid not in state.unlocked_careers:
                    state.unlocked_careers.add(cid)
                    state.add_notification(f"🏆 RACE REWARD: {career.title} unlocked!")
                    return
        except ImportError:
            pass
    
    def get_status_text(self):
        """One-line status for HUD showing completion-based progress."""
        remaining = self.get_time_remaining()
        mins, secs = int(remaining // 60), int(remaining % 60)
        boost = self.get_player_boost()
        player = self.entries.get(self.player_name)
        done = player.minigames_done if player else 0
        
        if boost > 0:
            return f"🏆 +{boost*100:.0f}% PROMO BOOST | {done}/{self.TARGET_COMPLETIONS} | {mins}:{secs:02d}"
        return f"🏁 {done}/{self.TARGET_COMPLETIONS} minigames | Race in {mins}:{secs:02d}"


# Singleton
race = RaceSystem()
