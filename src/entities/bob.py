"""Bob NPC — tutorial guide, level-up commendations, random cash gifts."""
import random

class BobNPC:
    TUTORIAL_STEPS = [
        ("👋 Welcome!", "Hey there! I'm Bob, your site mentor. I'll show you around InstaBuilt."),
        ("🏭 Jobs", "Start by applying for a job. Click 'Apply for a Job' and pick Factory Worker or Forklift Operator."),
        ("🗺️ City Map", "After you get hired, you'll see the city map. Click buildings to travel to your workplace."),
        ("⚡ Minigames", "Each job has a unique minigame. Do well and you earn money + XP!"),
        ("📈 Level Up", "When you level up, come find me — I might have a bonus for you!"),
        ("🏆 Racing", "Complete minigames fast to win races. Race winners get free career unlocks!"),
        ("💡 Tips", "Press W to quick-work, C for career shop, M for multiplayer, L for leaderboard."),
        ("🔑 Unlocking", "As you level up, you can buy new careers with your salary. Engineer costs $8K at Lv6."),
        ("👍 Ready!", "That's the basics! Work hard, level up, and I'll be here cheering you on. Good luck!"),
    ]

    LEVEL_COMMENDS = [
        "Nice work, {0}! Level {1} — you're climbing the ranks fast!",
        "Level {1}! Keep it up, {0}! The company notices your effort.",
        "{0} just hit Level {1}! That's what I'm talking about!",
        "Another level for {0}! Level {1} — you're making Bob proud.",
        "{0} — Level {1}! Here's a tip: hard mode = 6x pay, 10x XP.",
        "Wow {0}, Level {1} already? You're a natural!",
        "{0} at Level {1} — the CEO better watch out!",
    ]

    def __init__(self):
        self.tutorial_step = 0
        self.tutorial_active = False

    def start_tutorial(self):
        self.tutorial_step = 0
        self.tutorial_active = True

    def next_step(self):
        self.tutorial_step += 1

    def on_level_up(self, player_name, new_level):
        msg = random.choice(self.LEVEL_COMMENDS).format(player_name, new_level)
        gift = random.randint(1000, 5000) if random.random() < 0.30 else 0
        return msg, gift

    def get_random_tip(self):
        tips = [
            "Bob says: 'Hard mode pays 6x more — but it's tougher!'",
            "Bob says: 'Win races to unlock careers for free!'",
            "Bob says: 'Check the leaderboard with L key!'",
            "Bob says: 'Press C to buy new careers with your salary.'",
            "Bob says: 'The factory is where the money's at!'",
        ]
        return random.choice(tips)

bob = BobNPC()
