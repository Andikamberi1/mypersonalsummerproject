"""Game state — player data, progression, save/load."""
import json
import os
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional
from datetime import datetime
from .constants import CAREERS, CEO_CAREER, Phase

SAVE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "savegame.json")

def _profile_save_path(profile_name):
    if not profile_name:
        return SAVE_PATH
    import os as _os
    d = _os.path.join(_os.path.dirname(_os.path.dirname(__file__)), "profiles")
    _os.makedirs(d, exist_ok=True)
    return _os.path.join(d, f"{profile_name}.json")

@dataclass
class PlayerState:
    name: str = ""
    age: int = 25
    education: str = "High School Diploma"
    career_id: Optional[str] = None
    career_title: str = "Unemployed"
    department: str = ""
    location_id: str = "office"
    salary: int = 0
    experience_years: float = 0.0
    experience_points: float = 0.0
    level: int = 1
    balance: float = 500.0
    skills: Dict[str, int] = field(default_factory=lambda: {
        "Assembly": 0, "Quality Inspection": 0, "Machine Operation": 0,
        "Forklift Operation": 0, "Inventory Management": 0, "Commercial Driving": 0,
        "Crane Operation": 0, "Welding": 0, "Carpentry": 0, "Electrical": 0,
        "Negotiation": 0, "Marketing": 0, "HR Management": 0,
        "Engineering": 0, "Architecture": 0, "Project Management": 0,
        "Leadership": 0, "Strategy": 0, "Finance": 0,
    })
    achievements: List[str] = field(default_factory=list)
    completed_contracts: int = 0
    reputation: int = 0    # personal reputation
    promotions: int = 0
    days_worked: int = 0
    current_phase: str = "main_menu"
    company_stats: Dict = field(default_factory=lambda: {
        "reputation": 50, "bank_balance": 5_000_000,
        "employees": 120, "active_contracts": 8,
        "factory_output": 500, "market_share": 12.5,
        "expansion_level": 1,
    })

class GameState:
    """Singleton game state manager."""
    def __init__(self):
        self.player = PlayerState()
        self.phase = Phase.MAIN_MENU
        self.day = 1
        self.time_of_day = 9.0  # 9.0 = 9:00 AM
        self.active_minigame = None
        self.minigame_score = 0
        self.notifications: List[str] = []
        self.bob_message = ""
        self.bob_message_timer = 0.0
        self._won = False
        self._profile = ""
        self.selected_career: Optional[str] = None
        self.unlocked_careers: set = {"factory_worker", "forklift_operator"}  # starters

    def is_career_unlocked(self, career_id: str) -> bool:
        """Check if player meets unlock requirements (level + balance only)."""
        if career_id in self.unlocked_careers:
            return True
        career = CAREERS.get(career_id)
        if not career: return False
        p = self.player
        return p.level >= career.unlock_level and p.promotions >= career.unlock_cost

    def switch_career(self, career_id: str):
        """Switch to a new career (must be unlocked)."""
        if career_id not in self.unlocked_careers:
            self.add_notification("🔒 This career is locked!")
            return
        career = CAREERS.get(career_id)
        if not career: return
        self.player.career_id = career_id
        self.player.career_title = career.title
        self.player.department = career.department
        self.player.location_id = career.location
        self.player.salary = career.salary_base
        self.add_notification(f"🔄 Switched career to {career.title}!")

    def apply_for_job(self, name: str, age: int, education: str, career_id: str):
        """Apply for a job — only works for unlocked starter careers."""
        career = CAREERS.get(career_id)
        if not career:
            self.add_notification("Invalid career.")
            return False
        if career_id not in self.unlocked_careers:
            self.add_notification(f"🔒 {career.title} is locked! Start as Factory Worker or Forklift Operator.")
            return False
        self.player.name = name
        self.player.age = age
        self.player.education = education
        self.player.career_id = career_id
        self.player.career_title = career.title
        self.player.department = career.department
        self.player.location_id = career.location
        self.player.salary = career.salary_base
        self.player.current_phase = "world_map"
        return True

    # Difficulty multipliers: (pay_mul, xp_mul, perf_mul, time_seconds)
    DIFFICULTY = {
        "easy":   (2.0,  4.0,  0.85, 60),   # 60s generous
        "medium": (5.0, 12.0,  0.70, 40),   # 40s normal
        "hard":   (12.0, 30.0, 0.50, 25),   # 25s brutal
    }
    difficulty = "medium"

    def get_shift_time(self):
        """Shift duration in seconds based on current difficulty."""
        return self.DIFFICULTY[self.difficulty][3]

    def _complete_game(self):
        """Called when player clicks the Buy Company button."""
        self._won = True
        self.balance = self.player.balance
        from .constants import Phase
        self.phase = Phase.VICTORY
        self.notifications.append("🎉 YOU BEAT INSTABUILT! 🎉")

    def work_shift(self, performance: float, track_race: bool = False):
        """Process a work shift. track_race=True counts for the race/minigame leaderboard."""
        pay_mul, xp_mul, perf_mul = self.DIFFICULTY[self.difficulty][:3]
        effective_perf = performance * perf_mul
        xp_gain = effective_perf * 100 * xp_mul  # big XP
        
        self.player.days_worked += 1
        self.player.experience_points += xp_gain
        # Earn promotions — more from minigames (track_race=True gives bonus)
        self.player.promotions += 0.1 + performance * 0.15  # base from work
        if track_race:
            self.player.promotions += 0.5  # bonus from minigame completion
        # Level up
        xp_needed = self.player.level * 100
        while self.player.experience_points >= xp_needed:
            self.player.experience_points -= xp_needed
            self.player.level += 1
            self.notifications.append(f"⬆ Level Up! You are now Level {self.player.level}!")
            # Bob commendation + gift chance
            try:
                from .entities.bob import bob
                msg, gift = bob.on_level_up(self.player.name, self.player.level)
                self.bob_message = f'👷 Bob: "{msg}"'
                self.bob_message_timer = 8.0  # show for 8 seconds
                if gift > 0:
                    self.player.balance += gift
                    self.bob_message += f'  |  🎁 +${gift:,}!'
            except ImportError: pass

        # ── Race system integration ──
        if track_race:
            try:
                from .race import race
                race.add_minigame_completion()
                race.register_player(self.player.name)
                boost = race.get_player_boost()
                if boost > 0:
                    performance = min(1.0, performance + boost)
                    self.add_notification(f"🏆 Race boost active: +{boost*100:.0f}% promotion chance!")
            except ImportError:
                pass

        # ── Multiplayer upload (non-blocking, always tries) ──
        try:
            from .multiplayer import mp
            import threading
            p = self.player
            threading.Thread(target=mp.upload_stats, args=(p,), daemon=True).start()
        except ImportError:
            pass
        # Earn salary (daily) — scaled by difficulty
        daily_pay = self.player.salary / 260
        bonus = daily_pay * effective_perf * 0.5
        self.player.balance += (daily_pay + bonus) * pay_mul
        if self.player.balance < 0:
            self.player.balance = max(0, self.player.balance)  # floor
        self.player.experience_years += 0.004  # ~1 day
        self.day += 1
        
        # ── Win condition: Lv150 + $6M + CEO ──
        if self.player.level >= 150 and self.player.balance >= 6_000_000 and not self._won:
            if self.player.career_id == "ceo" or "CEO" in str(self.player.career_title):
                self._won = True
                self.notifications.append("🎉 YOU BEAT INSTABUILT! 🎉")
                from .constants import Phase
                self.phase = Phase.VICTORY
            else:
                self.add_notification("🏢 You qualify to buy the company! Become CEO to claim it!")

        # Progress economy systems
        try:
            from .economy.systems import economy
            economy["contracts"].progress_contracts(1)
            produced = economy["manufacturing"].produce(1)
            if produced > 0:
                self.add_notification(f"🏭 Factory produced {produced} modules")
            # Auto-generate new contracts if needed
            if self.player.company_stats["active_contracts"] < 3 and self.day % 5 == 0:
                contract = economy["contracts"].generate_contract()
                economy["contracts"].accept_contract(contract)
        except ImportError:
            pass
        
        return daily_pay + bonus

    def promote(self):
        career = CAREERS.get(self.player.career_id)
        if not career:
            return
        for i, (title, years, salary) in enumerate(career.promotion_path):
            if self.player.experience_years >= years and self.player.salary < salary:
                old_title = self.player.career_title
                self.player.career_title = title
                self.player.salary = salary
                self.player.promotions += 1
                self.notifications.append(f"🎉 Promoted: {old_title} → {title}!")
                return True
        return False

    def add_notification(self, msg: str):
        self.notifications.append(msg)
        if len(self.notifications) > 20:
            self.notifications.pop(0)

    def set_profile(self, name):
        self._profile = name.strip()

    def save(self):
        path = _profile_save_path(self._profile)
        data = {
            "player": asdict(self.player),
            "day": self.day,
            "time_of_day": self.time_of_day,
            "unlocked_careers": list(self.unlocked_careers),
            "won": self._won,
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    def load(self, profile=""):
        if profile:
            self._profile = profile
        path = _profile_save_path(self._profile)
        if not os.path.exists(path):
            return False
        with open(path, "r") as f:
            data = json.load(f)
        self.player = PlayerState(**data["player"])
        self.day = data.get("day", 1)
        self.time_of_day = data.get("time_of_day", 9.0)
        self.unlocked_careers = set(data.get("unlocked_careers", ["factory_worker", "forklift_operator"]))
        self._won = data.get("won", False)
        if self._won:
            self.phase = Phase.VICTORY
        elif self.player.career_id:
            self.phase = Phase.WORLD_MAP
        return True

state = GameState()
