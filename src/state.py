"""Game state — player data, progression, save/load."""
import json
import os
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional
from datetime import datetime
from .constants import CAREERS, CEO_CAREER, Phase

SAVE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "savegame.json")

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
        self.selected_career: Optional[str] = None
        self.unlocked_careers: set = {"factory_worker", "forklift_operator"}  # starters

    def is_career_unlocked(self, career_id: str) -> bool:
        """Check if player meets unlock requirements (level + balance only)."""
        if career_id in self.unlocked_careers:
            return True
        career = CAREERS.get(career_id)
        if not career: return False
        p = self.player
        return p.level >= career.unlock_level and p.balance >= career.unlock_cost

    def buy_career_unlock(self, career_id: str) -> bool:
        """Spend salary to unlock a career. Returns True on success."""
        career = CAREERS.get(career_id)
        if not career: return False
        if career_id in self.unlocked_careers: return True  # already unlocked
        if not self.is_career_unlocked(career_id): return False
        if self.player.balance < career.unlock_cost:
            self.add_notification(f"🔒 Need ${career.unlock_cost:,} to unlock {career.title}")
            return False
        self.player.balance -= career.unlock_cost
        self.unlocked_careers.add(career_id)
        self.add_notification(f"🔓 Unlocked: {career.title}! Switch careers any time.")
        return True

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

    # Difficulty multipliers: (pay_mult, xp_mult, perf_penalty)
    DIFFICULTY = {
        "easy":   (1.5,  2.0,  1.0),   # 1.5x pay, 2x xp, full perf
        "medium": (3.0,  5.0,  0.9),   # 3x pay, 5x xp, slight perf hit
        "hard":   (6.0, 10.0,  0.75),  # 6x pay, 10x xp, harder to get perfect
    }
    difficulty = "medium"

    def work_shift(self, performance: float):
        """Process a work shift. performance: 0.0 - 1.0"""
        pay_mul, xp_mul, perf_mul = self.DIFFICULTY[self.difficulty]
        effective_perf = performance * perf_mul
        xp_gain = effective_perf * 40 * xp_mul  # big XP
        
        self.player.days_worked += 1
        self.player.experience_points += xp_gain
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
        self.player.experience_years += 0.004  # ~1 day
        # Company reputation
        self.player.company_stats["reputation"] += performance * 0.05
        self.day += 1
        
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

    def save(self):
        data = {
            "player": asdict(self.player),
            "day": self.day,
            "time_of_day": self.time_of_day,
            "unlocked_careers": list(self.unlocked_careers),
        }
        with open(SAVE_PATH, "w") as f:
            json.dump(data, f, indent=2)

    def load(self):
        if not os.path.exists(SAVE_PATH):
            return False
        with open(SAVE_PATH, "r") as f:
            data = json.load(f)
        self.player = PlayerState(**data["player"])
        self.day = data.get("day", 1)
        self.time_of_day = data.get("time_of_day", 9.0)
        self.unlocked_careers = set(data.get("unlocked_careers", ["factory_worker", "forklift_operator"]))
        if self.player.career_id:
            self.phase = Phase.WORLD_MAP
        return True

state = GameState()
