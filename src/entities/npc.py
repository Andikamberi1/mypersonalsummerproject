"""NPC coworker system — AI coworkers with schedules and interactions."""
import random
from ..constants import *
from ..state import state

NPC_NAMES = [
    ("Alice", "Johnson"), ("Bob", "Martinez"), ("Charlie", "Chen"),
    ("Diana", "Williams"), ("Eve", "Brown"), ("Frank", "Garcia"),
    ("Grace", "Lee"), ("Henry", "Wilson"), ("Iris", "Anderson"),
    ("Jack", "Taylor"), ("Karen", "Thomas"), ("Leo", "Moore"),
    ("Maria", "Jackson"), ("Nina", "White"), ("Oscar", "Harris"),
    ("Paula", "Clark"), ("Quinn", "Lewis"), ("Rose", "Walker"),
]

class NPC:
    def __init__(self, career_id: str):
        first, last = random.choice(NPC_NAMES)
        self.name = f"{first} {last}"
        self.first_name = first
        self.career = CAREERS.get(career_id)
        self.career_id = career_id
        self.experience = random.randint(1, 10)
        self.mood = random.randint(50, 100)
        self.location = self.career.location if self.career else "office"
        self.busy = False
        self.salary = self.career.salary_base if self.career else 30000
    
    def get_greeting(self) -> str:
        greetings = [
            f"Hey, I'm {self.first_name}. Nice working with you!",
            f"Morning! Busy day ahead at {self.career.title if self.career else 'work'}.",
            f"How's it going? I've been here {self.experience} years.",
            f"Welcome to the team! Need any help?",
            f"Let's get this project done! 💪",
        ]
        return random.choice(greetings)
    
    def get_status(self) -> str:
        statuses = [
            "Working on a project...",
            "On break, grabbing coffee ☕",
            "In a meeting 📋",
            "Reviewing blueprints",
            "Operating machinery",
            "Doing paperwork",
            "On a delivery run 🚛",
            "Inspection round",
        ]
        return random.choice(statuses)


class NPCSystem:
    """Manages all NPC coworkers."""
    
    def __init__(self):
        self.npcs = []
        self._generate()
    
    def _generate(self):
        # Generate 10-15 NPCs across different careers
        career_ids = list(CAREERS.keys())
        for _ in range(random.randint(10, 15)):
            cid = random.choice(career_ids)
            self.npcs.append(NPC(cid))
    
    def get_npcs_at_location(self, location_id: str):
        return [n for n in self.npcs if n.location == location_id]
    
    def get_random_dialogue(self, location_id: str = None):
        npc_list = self.get_npcs_at_location(location_id) if location_id else self.npcs
        if not npc_list:
            return ""
        npc = random.choice(npc_list)
        return f"{npc.first_name} ({npc.career.title if npc.career else 'Worker'}): \"{npc.get_greeting()}\""

# Global NPC system
npc_system = NPCSystem()
