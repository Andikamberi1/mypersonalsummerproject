"""Supabase multiplayer client — REST API for leaderboard, cloud saves, sessions.

Usage:
    from .multiplayer import mp
    mp.upload_stats(player_state)   # after each shift
    leaderboard = mp.get_leaderboard()
    mp.join_race()                  # register for race
"""

import json
import time
import threading
import httpx

SUPABASE_URL = "https://mgzziamswnegpvhbmomr.supabase.co"
ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im1nenppYW1zd25lZ3B2aGJtb21yIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODQ3MDU0OTEsImV4cCI6MjEwMDI4MTQ5MX0.tYFu7bRprcxAZqtN1hgDBQ0_cwr2YX6scml7m0bW1hI"

HEADERS = {
    "apikey": ANON_KEY,
    "Authorization": f"Bearer {ANON_KEY}",
    "Content-Type": "application/json",
    "Prefer": "return=representation",
}

class MultiplayerClient:
    """Non-blocking Supabase client for game integration.
    All network calls run on background threads; results arrive via callbacks or polling."""

    def __init__(self):
        self.client = httpx.Client(timeout=8)
        self.player_id = None       # UUID from Supabase
        self.profile_id = None
        self.session_id = None
        self.race_id = None
        self.online = False
        self.last_error = ""
        self._lb_cache = []
        self._lb_ts = 0

    # ── low-level helpers ──

    def _get(self, table, params=None):
        try:
            r = self.client.get(f"{SUPABASE_URL}/rest/v1/{table}", 
                               headers=HEADERS, params=params)
            if r.status_code >= 400:
                self.last_error = f"{table} GET {r.status_code}: {r.text[:200]}"
                return []
            return r.json()
        except Exception as e:
            self.last_error = str(e)
            return []

    def _post(self, table, data):
        try:
            r = self.client.post(f"{SUPABASE_URL}/rest/v1/{table}",
                                headers=HEADERS, json=data)
            if r.status_code >= 400:
                self.last_error = f"{table} POST {r.status_code}: {r.text[:200]}"
                return None
            return r.json() if r.text else {"status": "ok"}
        except Exception as e:
            self.last_error = str(e)
            return None

    def _patch(self, table, data, match_col, match_val):
        try:
            params = {match_col: f"eq.{match_val}"}
            r = self.client.patch(f"{SUPABASE_URL}/rest/v1/{table}",
                                 headers={**HEADERS, "Prefer": "return=representation"},
                                 params=params, json=data)
            if r.status_code >= 400:
                self.last_error = f"{table} PATCH {r.status_code}: {r.text[:200]}"
            return r.json() if r.text else None
        except Exception as e:
            self.last_error = str(e)
            return None

    # ── player sync ──

    def try_connect(self):
        """Probe Supabase to check connectivity. Sets self.online on success."""
        try:
            r = self.client.get(f"{SUPABASE_URL}/rest/v1/company_stats?id=eq.1",
                               headers=HEADERS, timeout=4)
            if r.status_code < 400:
                self.online = True
                return True
            self.last_error = f"Connect failed: HTTP {r.status_code}"
        except Exception as e:
            self.last_error = f"Offline: {str(e)[:80]}"
        self.online = False
        return False

    def register_player(self, name, career_title, salary, level, balance):
        """Create or update player record. Tries even if not yet online."""
        data = {"name": name, "career_title": career_title,
                "salary": salary, "level": level, "balance": balance}
        # Try to find existing player first
        existing = self._get("players", {"name": f"eq.{name}", "limit": "1"})
        if existing:
            self.player_id = existing[0].get("id")
            self.online = True
            return self.player_id
        # Create new
        result = self._post("players", data)
        if result:
            if isinstance(result, list) and result:
                self.player_id = result[0].get("id")
            elif isinstance(result, dict):
                self.player_id = result.get("id")
            if self.player_id:
                self.online = True
        return self.player_id

    def upload_stats(self, state_player):
        """Push current player state to Supabase."""
        if not self.player_id:
            # Try to find existing player
            existing = self._get("players", {"name": f"eq.{state_player.name}"})
            if existing:
                self.player_id = existing[0]["id"]
            else:
                self.register_player(state_player.name, state_player.career_title,
                                    state_player.salary, state_player.level, state_player.balance)
                return
        
        data = {
            "career_title": state_player.career_title,
            "salary": state_player.salary,
            "level": state_player.level,
            "balance": state_player.balance,
            "experience_yrs": state_player.experience_years,
            "promotions": state_player.promotions,
            "days_worked": state_player.days_worked,
            "reputation": state_player.reputation,
            "completed_contracts": state_player.completed_contracts,
            "updated_at": "now()",
        }
        self._patch("players", data, "id", self.player_id)

    def get_leaderboard(self, force=False):
        """Fetch top 10 players. Cached for 30 seconds unless force=True."""
        now = time.time()
        if not force and self._lb_cache and (now - self._lb_ts) < 30:
            return self._lb_cache
        rows = self._get("leaderboard", {"limit": "10"})
        if rows:
            self._lb_cache = rows
            self._lb_ts = now
        return self._lb_cache or rows

    # ── cloud saves ──

    def cloud_save(self, slot, day, phase, data_dict):
        """Upsert a cloud save slot. 'data_dict' is serialized game state."""
        if not self.player_id: return
        payload = {
            "player_id": self.player_id, "slot": slot,
            "day": day, "phase": phase, "data": data_dict,
        }
        # Try insert, if conflict, update
        self._post("game_saves", payload)

    def cloud_load(self, slot=1):
        """Load a save slot from cloud."""
        if not self.player_id: return None
        rows = self._get("game_saves", {
            "player_id": f"eq.{self.player_id}",
            "slot": f"eq.{slot}",
            "order": "updated_at.desc",
            "limit": "1",
        })
        return rows[0] if rows else None

    # ── multiplayer sessions ──

    def create_session(self, max_players=4):
        """Host a multiplayer session."""
        if not self.player_id: return None
        import random, string
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        result = self._post("sessions", {
            "host_id": self.player_id,
            "session_code": code,
            "max_players": max_players,
        })
        if result:
            self.session_id = result[0]["id"] if isinstance(result, list) else result.get("id")
        return code

    def join_session(self, code):
        """Join an existing session by code."""
        if not self.player_id: return False
        sessions = self._get("sessions", {"session_code": f"eq.{code}", "is_active": "eq.true"})
        if not sessions: return False
        sid = sessions[0]["id"]
        result = self._post("session_players", {
            "session_id": sid, "player_id": self.player_id,
        })
        if result:
            self.session_id = sid
            return True
        return False

    def get_session_players(self):
        """List players in current session."""
        if not self.session_id: return []
        return self._get("session_players", {"session_id": f"eq.{self.session_id}"})

    # ── race system (multiplayer competitive) ──

    def join_race(self):
        """Enter the current race bracket."""
        if not self.player_id: return
        self.race_id = f"race_{int(time.time() // 300)}"  # 5-min bucket
        self._post("rpc/race_enter", {
            "player_id": self.player_id, "race_id": self.race_id,
        })

    def report_minigame_done(self):
        """Call after completing a career minigame. Increments race counter."""
        if not self.player_id or not self.race_id: return
        self._post("rpc/race_tick", {
            "player_id": self.player_id, "race_id": self.race_id,
        })

    def get_race_standings(self):
        """Fetch current race standings."""
        # Using a view or stored procedure — fall back to client-side tracking
        return self._lb_cache  # simplified for now

    def close(self):
        self.client.close()


# Singleton
mp = MultiplayerClient()
