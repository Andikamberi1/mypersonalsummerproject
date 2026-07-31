"""Screen management — main menu, job application, world map, career gameplay."""
import pygame
import math
import random
from ..constants import *
from ..state import state
from .components import Button, Panel, Label, ProgressBar, ScrollPanel, TextInput, _get_font

class Screen:
    def __init__(self, game): self.game = game
    def handle_event(self, event): pass
    def update(self, dt): pass
    def draw(self, screen): pass

# ═══════════════════════════════════════════════
# LEADERBOARD SCREEN
# ═══════════════════════════════════════════════
class LeaderboardScreen(Screen):
    def __init__(self, game):
        super().__init__(game)
        self.tab = 0  # 0=levels, 1=money, 2=server
        self.data = []
        self.loading = True

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_l):
                self.game.set_phase(Phase.MAIN_MENU)
            elif event.key == pygame.K_1: self.tab = 0
            elif event.key == pygame.K_2: self.tab = 1
            elif event.key == pygame.K_3: self.tab = 2
            elif event.key == pygame.K_4: self.tab = 3
        if event.type == pygame.MOUSEBUTTONDOWN:
            w = SCREEN_W
            for i, (label, tab_idx) in enumerate([("🏆 Levels",0),("💰 Money",1),("🌐 Server",2),("🎖 Promos",3)]):
                bx = w//2 - 210 + i*140
                if bx < event.pos[0] < bx+130 and 90 < event.pos[1] < 130:
                    self.tab = tab_idx; self._load()

    def _load(self):
        self.loading = True
        # Always include local player immediately
        from ..state import state
        self.data = [{
            "name": state.player.name, "level": state.player.level,
            "balance": state.player.balance, "career_title": state.player.career_title,
            "promotions": state.player.promotions,
            "_local": True
        }] if state.player.name else []
        
        import threading
        def fetch():
            try:
                from ..multiplayer import mp
                if self.tab == 0:
                    rows = mp._get("players", {"order": "level.desc", "limit":"20", "select":"name,level,balance,career_title"})
                elif self.tab == 1:
                    rows = mp._get("players", {"order": "balance.desc", "limit":"20", "select":"name,level,balance,career_title"})
                elif self.tab == 2:
                    rows = mp._get("players", {"order": "level.desc", "limit":"10", "select":"name,level,balance,career_title"})
                else:
                    rows = []  # Promos tab — local only for now
                if rows:
                    # Merge with local data, dedupe
                    seen = {state.player.name.lower()} if state.player.name else set()
                    merged = []
                    for r in rows:
                        n = r.get('name','').lower()
                        if n not in seen:
                            merged.append(r)
                            seen.add(n)
                    self.data = self.data + merged
            except:
                pass
            self.loading = False
        threading.Thread(target=fetch, daemon=True).start()

    def update(self, dt): pass

    def draw(self, screen):
        w, h = SCREEN_W, SCREEN_H
        screen.fill(C.BG)
        Label(w//2, 30, "🏆 LEADERBOARD", C.GOLD, 28, True, True).draw(screen)

        # Tabs
        tabs = [("🏆 Levels",0),("💰 Money",1),("🌐 Server",2),("🎖 Promos",3)]
        for i, (label, tab_idx) in enumerate(tabs):
            bx = w//2 - 280 + i*140
            bg = C.ACCENT if self.tab == tab_idx else C.SURFACE2
            pygame.draw.rect(screen, bg, (bx, 90, 130, 38), border_radius=8)
            if self.tab == tab_idx: pygame.draw.rect(screen, C.GOLD, (bx, 90, 130, 38), 2, border_radius=8)
            Label(bx+65, 108, label, C.WHITE, 15, True, True).draw(screen)

        # Data rows
        if self.loading:
            Label(w//2, 200, "Loading...", C.DIM, 18, center=True).draw(screen)
        elif not self.data:
            Label(w//2, 200, "No data yet — play more to appear!", C.DIM, 16, center=True).draw(screen)
        else:
            sort_key = 'level' if self.tab == 0 else 'balance' if self.tab == 1 else 'level' if self.tab == 2 else 'promotions'
            sorted_data = sorted(self.data, key=lambda r: r.get(sort_key, 0), reverse=True)
            for i, row in enumerate(sorted_data[:15]):
                y = 150 + i*40
                medal = "🥇" if i==0 else "🥈" if i==1 else "🥉" if i==2 else f"{i+1}."
                name = row.get('name','?')[:16]
                lvl = row.get('level',0)
                bal = row.get('balance',0)
                promos = row.get('promotions',0)
                career = row.get('career_title','')[:18]
                is_you = state.player.name and name.lower() == state.player.name.lower()
                c = C.GOLD if is_you else C.TEXT
                bg = C.SURFACE if is_you else None
                if bg: pygame.draw.rect(screen, bg, (w//2-350, y-2, 700, 36), border_radius=6)
                Label(w//2-330, y+4, f"{medal} {name}", c, 15, True).draw(screen)
                Label(w//2-100, y+4, career[:16], C.DIM, 13).draw(screen)
                if self.tab == 0:
                    Label(w//2+220, y+4, f"Lv {lvl}", C.ACCENT, 15, True).draw(screen)
                elif self.tab == 1:
                    Label(w//2+220, y+4, f"${bal:,.0f}", C.GREEN, 15, True).draw(screen)
                elif self.tab == 2:
                    Label(w//2+220, y+4, f"Lv{lvl} ${bal:,.0f}", C.ACCENT, 13).draw(screen)
                else:
                    Label(w//2+220, y+4, f"🎖 {promos:.1f}", C.GOLD, 15, True).draw(screen)

        Label(w//2, h-30, "ESC to close  |  1/2/3/4 switch tabs", C.DIM, 12, center=True).draw(screen)

# ═══════════════════════════════════════════════
# MAIN MENU
# ═══════════════════════════════════════════════
class MainMenu(Screen):
    def __init__(self, game):
        super().__init__(game)
        cx, cy = SCREEN_W // 2, SCREEN_H // 2
        self.buttons = [
            Button(cx-150, cy-30, 300, 55, "Apply for a Job", C.ACCENT, icon="📋",
                   callback=lambda: self.game.set_phase(Phase.JOB_APPLY)),
            Button(cx-150, cy+40, 300, 55, "Continue Career", C.GREEN, icon="▶",
                   callback=self._continue_game),
            Button(cx-150, cy+110, 300, 55, "🏆 Leaderboard", C.GOLD, icon="🏆",
                   callback=lambda: self.game.set_phase(Phase.LEADERBOARD)),
            Button(cx-150, cy+180, 300, 55, "How to Play", C.SURFACE2, icon="❓",
                   callback=self._show_help),
            Button(cx-150, cy+250, 300, 55, "Quit", C.RED, icon="🚪",
                   callback=self.game.quit),
        ]
        self.anim_t = 0
        self.help_visible = False
        self.bob_tutorial = False
        self.bob_step = 0
        self.show_profile = False
        self.profile_input = ""
        self.profile_error = ""
        # Try to auto-load last profile
        try:
            from ..auth import get_last_user
            last = get_last_user()
            if last:
                state.set_profile(last)
                state.load(last)
        except: pass
        # Show Bob tutorial on first launch
        import os
        flag_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets", ".bob_done")
        if not os.path.exists(flag_path):
            self.bob_tutorial = True

    def _continue_game(self):
        if state.load():
            self.game.set_phase(state.phase)

    def _show_help(self):
        self.help_visible = not self.help_visible

    def update(self, dt):
        self.anim_t += dt

    def handle_event(self, event):
        if self.bob_tutorial:
            if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                self.bob_step += 1
                if self.bob_step >= 10:
                    self.bob_tutorial = False
                    # Write flag file — never touch state.save() here
                    import os
                    flag_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets", ".bob_done")
                    try:
                        with open(flag_path, 'w') as f: f.write('1')
                    except: pass
                return
        for b in self.buttons:
            b.handle_event(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.help_visible = False

    def draw(self, screen):
        w, h = SCREEN_W, SCREEN_H
        cx, cy = w // 2, h // 2
        # Background image
        import os
        bg_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets", "mainmenu_bg.png")
        if os.path.exists(bg_path):
            try:
                bg_img = pygame.image.load(bg_path).convert()
                screen.blit(pygame.transform.smoothscale(bg_img, (w, h)), (0, 0))
                pale = pygame.Surface((w, h), pygame.SRCALPHA)
                pale.fill((255, 255, 255, 160))
                screen.blit(pale, (0, 0))
            except:
                screen.fill(C.BG)
        else:
            screen.fill(C.BG)

        # Logo image
        import os
        logo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets", "logo.png")
        if os.path.exists(logo_path):
            try:
                logo = pygame.image.load(logo_path).convert_alpha()
                lw = min(logo.get_width(), 380)
                lh = int(logo.get_height() * lw / logo.get_width())
                logo_scaled = pygame.transform.smoothscale(logo, (lw, lh))
                screen.blit(logo_scaled, logo_scaled.get_rect(center=(cx, cy-190)))
            except: pass

        # Subtitle
        subtitle_font = _get_font(22)
        subtitle = subtitle_font.render("Modular Construction Simulator", True, C.ACCENT)
        screen.blit(subtitle, subtitle.get_rect(center=(cx, cy-80)))

        # Company tagline
        tag = _get_font(16).render("BUILD THE FUTURE. MODULE BY MODULE.", True, C.DIM)
        screen.blit(tag, tag.get_rect(center=(cx, cy-52)))

        # Stats if continuing
        if state.player.name:
            Label(cx, cy-20, f"👤 {state.player.name} | Lv{state.player.level} | 💰 ${state.player.balance:,.0f}",
                  C.TEXT, 16, center=True).draw(screen)
        if state._won:
            Label(cx, cy+5, "🏆 GAME COMPLETED — YOU OWN INSTABUILT! 🏆", C.GOLD, 17, True, True).draw(screen)
        # Profile info
        if state._profile:
            Label(cx, cy+30, f"📁 Profile: {state._profile}", C.DIM, 13, center=True).draw(screen)

        # Buttons
        for b in self.buttons:
            b.draw(screen)

        # ── Bob Tutorial Dialog ──
        if self.bob_tutorial and self.bob_step < 10:
            steps = [
                ("👋 Welcome! — Bob the Builder", "Hey there! I'm Bob, your site mentor.\nI'll show you around InstaBuilt.\n\nClick or press any key to continue..."),
                ("🏭 Getting a Job", "Start by applying for a job.\nClick 'Apply for a Job' and pick\nFactory Worker or Forklift Operator."),
                ("🗺️ The City Map", "After you're hired, you'll see the city.\nClick buildings to travel to your\nworkplace and start working!"),
                ("⚡ Career Minigames", "Each job has a unique minigame.\nDo well and you earn money + XP!\nTry different careers as you level up."),
                ("📈 Leveling Up", "When you level up, come find me!\nI sometimes give bonuses to\nhard workers (30% chance of $1-5K)."),
                ("🏆 Racing", "Complete minigames to win races.\nRace winners get FREE career unlocks!\nPress W to quick-work from the map."),
                ("💡 Keyboard Shortcuts", "W = Quick work  |  C = Career shop\nM = Multiplayer  |  L = Leaderboard\nQ/E = Rotate camera  |  Scroll = Zoom"),
                ("🔑 Unlocking Careers", "Level up to unlock new careers.\nUse your salary to buy them (press C).\nEngineer at Lv6 costs $8,000."),
                ("👍 You're Ready!", "That's everything! Work hard,\nlevel up, and I'll be here cheering.\nGood luck out there!"),
                ("🏢 Buying the Company", "The ultimate goal: reach Level 150,\nbecome CEO, and save up $6 million!\nThen press B on the city map to\nBUY INSTABUILT and win the game!"),
            ]
            title, msg = steps[self.bob_step]
            dw, dh = 500, 340
            dx, dy = (w - dw)//2, (h - dh)//2
            pygame.draw.rect(screen, C.SURFACE, (dx, dy, dw, dh), border_radius=14)
            pygame.draw.rect(screen, C.GOLD, (dx, dy, dw, dh), 3, border_radius=14)
            # Bob icon
            Label(dx + dw//2, dy + 25, "👷 BOB THE BUILDER", C.GOLD, 20, True, True).draw(screen)
            Label(dx + dw//2, dy + 55, title, C.WHITE, 17, True, True).draw(screen)
            for i, line in enumerate(msg.split('\n')):
                Label(dx + 30, dy + 90 + i*28, line, C.TEXT, 15).draw(screen)
            progress = f"Step {self.bob_step+1}/9"
            Label(dx + dw//2, dy + dh - 30, progress, C.DIM, 12, center=True).draw(screen)
            return  # Don't render menu behind tutorial

        # Help panel
        if self.help_visible:
            help_panel = Panel(cx-350, cy-200, 700, 400, C.SURFACE)
            help_panel.draw(screen)
            lines = [
                "🎮 HOW TO PLAY",
                "",
                "1. Apply for a job at InstaBuilt — choose from 13+ careers",
                "2. Each career has unique gameplay, progression, and minigames",
                "3. Work shifts to earn money, gain XP, and level up",
                "4. Get promoted by gaining experience and performing well",
                "5. Explore the factory, warehouse, office, and construction sites",
                "6. Complete contracts, manage logistics, and grow the company",
                "",
                "Careers: Factory Worker | Forklift Op | Truck Driver | Crane Op",
                "Welder | Carpenter | Electrician | Sales Rep | Marketing",
                "HR Manager | Engineer | Architect | Project Manager | CEO",
                "",
                "Press ESC to close"
            ]
            for i, line in enumerate(lines):
                c = C.ACCENT if "🎮" in line else C.TEXT
                txt = _get_font(16).render(line, True, c)
                screen.blit(txt, (cx-330, cy-175 + i*26))

# ═══════════════════════════════════════════════
# JOB APPLICATION
# ═══════════════════════════════════════════════
class JobApplication(Screen):
    def __init__(self, game):
        super().__init__(game)
        self.name_input = TextInput(SCREEN_W//2 - 150, 175, 300, 42, "Enter your name...")
        self.age_input = TextInput(SCREEN_W//2 - 150, 235, 120, 42, "Age")
        self.edu_choices = ["High School Diploma", "Associate's Degree", "Bachelor's Degree", 
                            "Trade School / Certification"]
        self.edu_idx = 0
        self.edu_btns = []
        for i, edu in enumerate(self.edu_choices):
            self.edu_btns.append(Button(
                SCREEN_W//2 - 280 + (i % 2) * 280, 295 + (i // 2) * 36, 270, 30,
                edu, C.SURFACE2, font_size=13,
                callback=lambda e=i: setattr(self, 'edu_idx', e)))
        
        self.career_list = [(cid, c) for cid, c in CAREERS.items() if cid in state.unlocked_careers]
        if not self.career_list:
            self.career_list = [("factory_worker", CAREERS["factory_worker"])]
        self.selected_career_idx = 0
        self.career_scroll = 0
        
        self.apply_btn = Button(SCREEN_W//2 - 120, SCREEN_H - 75, 240, 50, "Apply Now!", C.GREEN,
                                callback=self._submit)
        self.back_btn = Button(30, 30, 90, 35, "← Back", C.RED, font_size=15,
                               callback=lambda: game.set_phase(Phase.MAIN_MENU))
        self.error_msg = ""

    def _submit(self):
        name = self.name_input.text.strip()
        if not name:
            self.error_msg = "Please enter your name"; return
        try:
            age = int(self.age_input.text)
            if age < 18 or age > 65:
                self.error_msg = "Age must be 18-65"; return
        except:
            self.error_msg = "Enter a valid age (18-65)"; return
        education = self.edu_choices[self.edu_idx]
        career_id = self.career_list[self.selected_career_idx][0]
        if state.apply_for_job(name, age, education, career_id):
            # Register profile
            try:
                from ..auth import create_profile, login
                create_profile(name)
                state.set_profile(name)
            except: pass
            state.save()
            self.game.set_phase(Phase.WORLD_MAP)
        else:
            self.error_msg = "Failed to apply — try again"

    def handle_event(self, event):
        self.name_input.handle_event(event)
        self.age_input.handle_event(event)
        self.apply_btn.handle_event(event)
        self.back_btn.handle_event(event)
        for b in self.edu_btns: b.handle_event(event)
        if event.type == pygame.MOUSEWHEEL:
            self.career_scroll = max(0, min(self.career_scroll - event.y * 35,
                                             max(0, len(self.career_list)*58 - 180)))
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            for i in range(len(self.career_list)):
                ry = 395 + i*58 - self.career_scroll
                if SCREEN_W//2 - 380 < mx < SCREEN_W//2 + 380 and ry < my < ry+52:
                    self.selected_career_idx = i; self.error_msg = ""

    def draw(self, screen):
        w, h = SCREEN_W, SCREEN_H
        # Background image
        import os
        bg_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets", "mainmenu_bg.png")
        if os.path.exists(bg_path):
            try:
                bg_img = pygame.image.load(bg_path).convert()
                screen.blit(pygame.transform.smoothscale(bg_img, (w, h)), (0, 0))
                pale = pygame.Surface((w, h), pygame.SRCALPHA)
                pale.fill((255, 255, 255, 160))
                screen.blit(pale, (0, 0))
            except:
                screen.fill(C.BG)
        else:
            screen.fill(C.BG)
        # Header banner
        pygame.draw.rect(screen, C.HEADER, (0, 0, w, 90))
        Label(w//2, 25, "📋 INSTABUILT INDUSTRIES", C.WHITE, 26, True, True).draw(screen)
        Label(w//2, 58, "Job Application — Start Your Career", C.ACCENT, 15, center=True).draw(screen)

        # Form panel
        px, py = w//2 - 390, 105
        pw, ph = 780, h - 180
        pygame.draw.rect(screen, C.SURFACE, (px, py, pw, ph), border_radius=12)
        pygame.draw.rect(screen, C.BORDER, (px, py, pw, ph), 2, border_radius=12)

        # Personal info
        Label(px + 25, py + 20, "👤 ABOUT YOU", C.ACCENT, 16, True).draw(screen)
        Label(px + 30, py + 55, "Full Name:", font_size=14).draw(screen)
        self.name_input.rect.x = px + 30
        self.name_input.rect.y = py + 76
        self.name_input.draw(screen)

        Label(px + 340, py + 55, "Age (18-65):", font_size=14).draw(screen)
        self.age_input.rect.x = px + 340
        self.age_input.rect.y = py + 76
        self.age_input.draw(screen)

        Label(px + 25, py + 130, "Education:", font_size=14).draw(screen)
        for i, b in enumerate(self.edu_btns):
            b.rect.x = px + 30 + (i % 2) * 270
            b.rect.y = py + 155 + (i // 2) * 36
            b.color = C.ACCENT if i == self.edu_idx else C.SURFACE2
            b.draw(screen)

        # Career picker
        Label(px + 25, py + 240, "🎯 CHOOSE YOUR CAREER", C.ACCENT, 16, True).draw(screen)
        clip = pygame.Rect(px + 15, py + 272, pw - 30, 200)
        screen.set_clip(clip)
        for i, (cid, career) in enumerate(self.career_list):
            ry = py + 275 + i*58 - self.career_scroll
            if ry < py + 250 or ry > py + 480: continue
            is_sel = i == self.selected_career_idx
            bg = C.ACCENT if is_sel else C.SURFACE2
            row = pygame.Rect(px + 20, ry, pw - 40, 52)
            pygame.draw.rect(screen, bg, row, border_radius=8)
            if is_sel: pygame.draw.rect(screen, C.WHITE, row, 2, border_radius=8)
            dept_c = DEPT_COLORS.get(career.department, C.DIM)
            Label(px + 35, ry + 5, career.title, C.WHITE, 17, True).draw(screen)
            Label(px + 35, ry + 28, f"{career.department}  •  ${career.salary_base:,}/yr", dept_c, 13).draw(screen)
            Label(px + pw - 60, ry + 12, f"[{i+1}]", C.DIM, 14).draw(screen)
        screen.set_clip(None)

        # Career count
        Label(px + pw//2, py + 480, f"Showing {len(self.career_list)} starter career(s)", C.DIM, 12, center=True).draw(screen)

        # Error
        if self.error_msg:
            Label(w//2, h - 85, self.error_msg, C.RED, 14, center=True).draw(screen)

        self.apply_btn.draw(screen)
        self.back_btn.draw(screen)

# ═══════════════════════════════════════════════
# WORLD MAP
# ═══════════════════════════════════════════════
class WorldMap(Screen):
    def __init__(self, game):
        super().__init__(game)
        self.anim_t = 0
        self.hovered_loc = None
        self.show_career_shop = False
        self.career_shop_scroll = 0
        self.career_shop_sel = 0
        # ── 3D City Renderer ──
        from ..renderer3d import CityRenderer
        self.city = CityRenderer(game.w, game.h - 160)
        self._last_hover_building = None
        self.show_difficulty = False
        self.pending_travel_loc = None
        self.buy_btn = None
        self.show_buy_confirm = False

        # ── Race ──
        try:
            from ..race import race
            race.register_player(state.player.name)
        except ImportError: pass

        self.dragging = False
        self.drag_start = (0, 0)

    # ── events ──

    def handle_event(self, event):
        if self.show_difficulty:
            self._handle_difficulty_event(event); return
        if self.show_buy_confirm:
            self._handle_buy_confirm_event(event); return
        if self.show_career_shop:
            self._handle_career_shop_event(event); return
        if event.type == pygame.MOUSEBUTTONDOWN and self.buy_btn:
            self.buy_btn.handle_event(event); return

        if event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            bld = self.city.hit_test(mx, my - 40)  # offset for top HUD bar
            if bld and bld.data:
                self.hovered_loc = bld.data
                if self._last_hover_building: self._last_hover_building.hovered = False
                bld.hovered = True; self._last_hover_building = bld
            elif self._last_hover_building:
                self._last_hover_building.hovered = False
                self._last_hover_building = None; self.hovered_loc = None
            if self.dragging:
                dx = mx - self.drag_start[0]; dy = my - self.drag_start[1]

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.hovered_loc:
                    self.pending_travel_loc = self.hovered_loc
                    self.show_difficulty = True

        if event.type == pygame.KEYDOWN:
            k = event.key
            if k == pygame.K_ESCAPE: self.game.set_phase(Phase.MAIN_MENU)
            elif k == pygame.K_w: self._work_quick()
            elif k == pygame.K_l: self.game.set_phase(Phase.LEADERBOARD)
            elif k == pygame.K_c: self.show_career_shop = True
            elif k == pygame.K_b: self._buy_company()

    def _handle_career_shop_event(self, event):
        careers_list = [(cid, c) for cid, c in CAREERS.items()]
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_c:
                self.show_career_shop = False
            elif event.key == pygame.K_DOWN:
                self.career_shop_sel = min(self.career_shop_sel + 1, len(careers_list) - 1)
                # Auto-scroll to keep selection visible
                row_y = self.career_shop_sel * 48
                if row_y > self.career_shop_scroll + 350:
                    self.career_shop_scroll = row_y - 350
                if row_y < self.career_shop_scroll:
                    self.career_shop_scroll = row_y
            elif event.key == pygame.K_UP:
                self.career_shop_sel = max(self.career_shop_sel - 1, 0)
                row_y = self.career_shop_sel * 48
                if row_y < self.career_shop_scroll:
                    self.career_shop_scroll = row_y
            elif event.key == pygame.K_RETURN:
                idx = self.career_shop_sel
                if 0 <= idx < len(careers_list):
                    cid, career = careers_list[idx]
                    if cid in state.unlocked_careers:
                        state.switch_career(cid)
                        self.show_career_shop = False
                    else:
                        if state.is_career_unlocked(cid):
                            state.unlocked_careers.add(cid)
                            state.switch_career(cid)
                            self.show_career_shop = False
                        else:
                            state.add_notification(f"🎖 Need more promotions for {career.title}")
            elif pygame.K_1 <= event.key <= pygame.K_9:
                idx = event.key - pygame.K_1
                if idx < len(careers_list):
                    self.career_shop_sel = idx
                    cid, career = careers_list[idx]
                    if cid in state.unlocked_careers:
                        state.switch_career(cid)
                        self.show_career_shop = False
                    elif state.is_career_unlocked(cid):
                        state.unlocked_careers.add(cid)
                        state.switch_career(cid)
                        self.show_career_shop = False
                    else:
                        state.add_notification(f"🎖 Need more promotions for {career.title}")
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            w, h = self.game.w, self.game.h
            pw, ph = 700, 520
            px, py = (w - pw) // 2, (h - ph) // 2
            for i in range(len(careers_list)):
                ry = py + 68 + i * 48 - self.career_shop_scroll
                row_rect = pygame.Rect(px + 20, ry, pw - 40, 44)
                if row_rect.collidepoint(mx, my):
                    self.career_shop_sel = i
                    cid, career = careers_list[i]
                    if cid in state.unlocked_careers:
                        state.switch_career(cid)
                        self.show_career_shop = False
                    else:
                        if state.is_career_unlocked(cid):
                            state.unlocked_careers.add(cid)
                            state.switch_career(cid)
                            self.show_career_shop = False
                        else:
                            state.add_notification(f"🎖 Need more promotions for {career.title}")
                    break
        if event.type == pygame.MOUSEWHEEL:
            self.career_shop_scroll = max(0, self.career_shop_scroll - event.y * 30)

    def _handle_mp_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_m:
                self.show_multiplayer = False; self.mp_typing = False
            elif event.key == pygame.K_h:
                self._host_session()
            elif event.key == pygame.K_j:
                self._join_session()
            elif event.key == pygame.K_k:
                self._try_connect()
            elif event.key == pygame.K_BACKSPACE and self.mp_typing:
                self.mp_session_code = self.mp_session_code[:-1]
            elif self.mp_typing and event.unicode.isalnum():
                self.mp_session_code = (self.mp_session_code + event.unicode.upper())[:6]
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            w, h = self.game.w, self.game.h
            pw, ph = 620, 440
            px, py = (w - pw) // 2, (h - ph) // 2
            lx = px + 25
            host_rect = pygame.Rect(lx + 45, py + 200, 180, 38)
            rx_panel = px + 320
            join_rect = pygame.Rect(rx_panel + 45, py + 200, 180, 38)
            code_rect = pygame.Rect(rx_panel + 40, py + 110, 190, 46)
            # Connect button — centered at bottom
            conn_rect = pygame.Rect(px + pw//2 - 100, py + ph - 58, 200, 36)
            
            if host_rect.collidepoint(mx, my):
                self._host_session()
            elif join_rect.collidepoint(mx, my):
                self._join_session()
            elif conn_rect.collidepoint(mx, my):
                self._try_connect()
            elif code_rect.collidepoint(mx, my):
                self.mp_typing = True
            else:
                self.mp_typing = False

    def _host_session(self):
        import random, string
        # Always generate a local code (works offline too)
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        self.mp_session_code = code
        
        # Try Supabase registration + session creation
        online = False
        try:
            from ..multiplayer import mp
            if not mp.player_id:
                mp.register_player(
                    state.player.name, state.player.career_title,
                    state.player.salary, state.player.level, state.player.balance
                )
            if mp.player_id:
                remote_code = mp.create_session()
                if remote_code:
                    self.mp_session_code = remote_code
                    online = True
        except Exception as e:
            pass  # fall back to local code
        
        if online:
            state.add_notification(f"🌐 ONLINE session: {self.mp_session_code}")
        else:
            state.add_notification(f"🏠 LOCAL session: {self.mp_session_code} (offline mode)")

    def _join_session(self):
        code = self.mp_session_code.strip().upper()
        if not code or len(code) < 4:
            state.add_notification("❌ Enter a valid 4-6 character session code")
            return
        
        online = False
        try:
            from ..multiplayer import mp
            if not mp.player_id:
                mp.register_player(
                    state.player.name, state.player.career_title,
                    state.player.salary, state.player.level, state.player.balance
                )
            if mp.join_session(code):
                online = True
        except:
            pass
        
        if online:
            state.add_notification(f"🌐 Joined session: {code}")
        else:
            state.add_notification(f"🏠 Joined LOCAL session: {code}")

    def _try_connect(self):
        """Attempt to contact Supabase and go online."""
        try:
            from ..multiplayer import mp
            if mp.try_connect():
                state.add_notification("🌐 Connected to Supabase! Online mode active.")
                # Register player now that we're online
                mp.register_player(
                    state.player.name, state.player.career_title,
                    state.player.salary, state.player.level, state.player.balance
                )
            else:
                state.add_notification(f"📡 Still offline — {mp.last_error[:60]}")
        except Exception as e:
            state.add_notification(f"📡 Offline — {str(e)[:50]}")

    # ── actions ──

    def _handle_difficulty_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.show_difficulty = False; self.pending_travel_loc = None
            elif event.key == pygame.K_1:
                state.difficulty = "easy"; self._do_travel()
            elif event.key == pygame.K_2:
                state.difficulty = "medium"; self._do_travel()
            elif event.key == pygame.K_3:
                state.difficulty = "hard"; self._do_travel()
        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            w, h = self.game.w, self.game.h
            # Three difficulty buttons
            bw, bh = 180, 55
            bx = w//2 - bw//2
            for i, (diff, label, color) in enumerate([
                ("easy", "1 — EASY (1.5x pay)", C.GREEN),
                ("medium", "2 — MEDIUM (3x pay)", C.ACCENT),
                ("hard", "3 — HARD (6x pay)", C.RED),
            ]):
                by = h//2 - 70 + i * 65
                if bx < mx < bx+bw and by < my < by+bh:
                    state.difficulty = diff; self._do_travel()
                    break

    def _do_travel(self):
        if self.pending_travel_loc:
            state.player.location_id = self.pending_travel_loc
            state.add_notification(f"📍 {LOCATIONS[self.pending_travel_loc]['name']} ({state.difficulty.upper()})")
            self.show_difficulty = False
            self.pending_travel_loc = None
            self.game.set_phase(Phase.CAREER_PLAY)

    def _travel_to(self, lid):
        state.player.location_id = lid
        state.add_notification(f"📍 {LOCATIONS[lid]['name']}")
        self.game.set_phase(Phase.CAREER_PLAY)

    def _buy_company(self):
        """Show confirmation panel — guard against invalid states."""
        if state._won:
            self.game.set_phase(Phase.VICTORY)
            return
        if state.player.balance < 6_000_000:
            state.add_notification(f"❌ Need $6M to buy! You have ${state.player.balance:,.0f}")
            return
        self.show_buy_confirm = True

    def _handle_buy_confirm_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.show_buy_confirm = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if hasattr(self,'_confirm_btn') and self._confirm_btn.rect.collidepoint(event.pos):
                self._confirm_btn.callback()
            elif hasattr(self,'_reset_btn') and self._reset_btn.rect.collidepoint(event.pos):
                self._reset_btn.callback()
            else:
                self.show_buy_confirm = False  # click outside dismisses

    def _confirm_buy(self):
        """Actually complete the game — double-check affordable."""
        self.show_buy_confirm = False
        if state.player.balance < 6_000_000:
            state.add_notification("❌ Not enough money!")
            return
        state._won = True
        state.player.balance -= 6_000_000
        state.add_notification("🎉 YOU BEAT INSTABUILT! 🎉")
        state.save()
        self.game.set_phase(Phase.VICTORY)

    def _reset_account(self):
        """Start fresh — wipe save and go to main menu."""
        self.show_buy_confirm = False
        import os, json
        state._won = False
        save_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "savegame.json")
        if os.path.exists(save_path):
            os.remove(save_path)
        # Reset state in-memory
        state.__init__()
        state.save()
        self.game.set_phase(Phase.MAIN_MENU)

    def _work_quick(self):
        perf = random.uniform(0.5, 1.0)
        pay = state.work_shift(perf)
        state.add_notification(f"💼 Day {state.day}: ${pay:.2f}")
        state.promote(); state.save()

    def _show_leaderboard(self):
        try:
            from ..multiplayer import mp
            lb = mp.get_leaderboard(force=True)
            if lb:
                names = ", ".join(f"{r.get('name','?')} Lv{r.get('level','?')}" for r in lb[:5])
                state.add_notification(f"🏆 {names}")
            else: state.add_notification("📡 Leaderboard unavailable")
        except: state.add_notification("📡 Offline mode")

    # ── update ──

    def update(self, dt):
        self.anim_t += dt
        if state.bob_message_timer > 0:
            state.bob_message_timer -= dt
            if state.bob_message_timer <= 0:
                state.bob_message = ""
        try:
            from ..race import race
            if race.tick():
                w = race.last_winner; b = race.get_player_boost()
                if b > 0: state.add_notification(f"🏆 RACE WON! +{b*100:.0f}% promo boost!")
                else: state.add_notification(f"🏁 Race over. Winner: {w}")
        except ImportError: pass

    # ── draw ──

    def draw(self, screen):
        w, h = self.game.w, self.game.h
        hud_top, hud_bot = 40, 120
        
        # Fill entire screen with background image + pale tint
        import os
        bg_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets", "mainmenu_bg.png")
        if os.path.exists(bg_path):
            try:
                img = pygame.image.load(bg_path).convert()
                screen.blit(pygame.transform.smoothscale(img, (w, h)), (0, 0))
                pale = pygame.Surface((w, h), pygame.SRCALPHA)
                pale.fill((255, 255, 255, 160))
                screen.blit(pale, (0, 0))
            except:
                screen.fill(C.BG)
        else:
            screen.fill(C.BG)

        # 3D city in the middle area
        city_surf = pygame.Surface((w, h - hud_top - hud_bot), pygame.SRCALPHA)
        self.city.render(city_surf)
        screen.blit(city_surf, (0, hud_top))

        # ── Top HUD bar (solid, on top of everything) ──
        pygame.draw.rect(screen, (18, 22, 18), (0, 0, w, hud_top))
        p = state.player
        Label(12, 12, f"InstaBuilt City", C.WHITE, 16, True).draw(screen)
        Label(w//2-60, 12, f"Day {state.day}", C.ACCENT, 16, True).draw(screen)
        # Buy Company banner — unmissable gold in top bar
        is_ceo = p.career_id == "ceo" or "CEO" in str(p.career_title)
        if is_ceo and p.level >= 150 and p.balance >= 6_000_000 and not state._won:
            Label(w//2+120, 12, "🏢 PRESS B TO BUY INSTABUILT ($6M)", C.GOLD, 16, True, True).draw(screen)
        elif state._won:
            Label(w//2+120, 12, "🏆 PRESS B TO VIEW VICTORY SCREEN", C.GOLD, 16, True, True).draw(screen)
        Label(w-320, 12, f"💰 ${p.balance:,.0f}", C.GREEN, 16, True).draw(screen)
        Label(w-120, 12, f"⭐ Lv{p.level}", C.YELLOW, 16).draw(screen)

        # ── Bottom HUD bar ──
        by = h - hud_bot
        pygame.draw.rect(screen, (18, 22, 18), (0, by, w, hud_bot))
        Label(15, by+6, f"👤 {p.name} | {p.career_title}", C.WHITE, 16, True).draw(screen)
        Label(15, by+28, f"{p.department} | ${p.salary:,}/yr | 🎖 {p.promotions:.1f} promos", C.DIM, 13).draw(screen)
        xp_pct = p.experience_points / max(p.level*100, 1)
        ProgressBar(15, by+48, 220, 10, xp_pct, C.ACCENT).draw(screen)
        Label(245, by+46, f"XP {p.experience_points:.0f}/{p.level*100}", C.DIM, 10).draw(screen)
        ProgressBar(15, by+64, 220, 6, p.company_stats["reputation"]/100, C.PURPLE).draw(screen)
        Label(245, by+62, f"Rep {p.company_stats['reputation']:.0f}", C.DIM, 10).draw(screen)

        # ── Race panel ──
        rx = w - 370
        Label(rx, by+4, "🏁 RACE", C.ORANGE, 14, True).draw(screen)
        try:
            from ..race import race
            frac = race.get_progress_frac()
            tfrac = race.get_time_progress()
            Label(rx, by+22, f"Completions: {frac*race.TARGET_COMPLETIONS:.0f}/{race.TARGET_COMPLETIONS}", C.DIM, 11).draw(screen)
            ProgressBar(rx, by+38, 350, 10, frac, C.ORANGE).draw(screen)
            # Time bar
            secs_left = race.get_time_remaining()
            Label(rx, by+52, f"⏱ {int(secs_left//60)}:{int(secs_left%60):02d}", C.DIM, 11).draw(screen)
            ProgressBar(rx, by+64, 350, 6, tfrac, (100,100,120)).draw(screen)
            # Top 3
            for i, e in enumerate(race.get_standings_snapshot()[:3]):
                m = "👑" if i==0 else "🥈" if i==1 else "🥉"
                Label(rx, by+76+i*16, f"{m} {e.name}{' (YOU)' if e.is_player else ''}: {e.minigames_done}",
                      C.YELLOW if e.is_player else C.DIM, 11).draw(screen)
        except: pass

        # Online status
        Label(rx, by+108, "🌐 OFFLINE", C.RED, 10).draw(screen)
        try:
            from ..multiplayer import mp
            if mp.online: Label(rx, by+108, "🌐 ONLINE", C.GREEN, 10).draw(screen)
        except: pass

        # Tips
        tips = ["W:Work  C:Careers  L:Leaderboard  ESC:Menu",
                "Click buildings to travel to construction sites"]
        Label(260, by+85, tips[int(self.anim_t*0.3)%len(tips)], C.DIM, 10).draw(screen)

        # Bob message
        if state.bob_message and state.bob_message_timer > 0:
            bob_w = min(w - 40, 600)
            bob_x = (w - bob_w)//2
            bob_bg = pygame.Rect(bob_x, by - 50, bob_w, 40)
            pygame.draw.rect(screen, C.SURFACE, bob_bg, border_radius=10)
            pygame.draw.rect(screen, C.GOLD, bob_bg, 2, border_radius=10)
            Label(w//2, by - 30, state.bob_message, C.GOLD, 15, True, True).draw(screen)

        # Notifications
        for i, n in enumerate(reversed(state.notifications[-5:])):
            Label(15, by+85+i*16, n, C.YELLOW, 10).draw(screen)

        if self.show_career_shop:
            self._draw_career_shop(screen)

        # ── Buy Company Confirmation ──
        if self.show_buy_confirm:
            self._draw_buy_confirm(screen)

        # ── Difficulty overlay ──
        if self.show_difficulty:
            self._draw_difficulty(screen)

    def _draw_difficulty(self, screen):
        w, h = self.game.w, self.game.h
        dim = pygame.Surface((w,h),pygame.SRCALPHA); dim.fill((0,0,0,180))
        screen.blit(dim,(0,0))
        pw,ph = 340,280; px,py = (w-pw)//2, (h-ph)//2
        pygame.draw.rect(screen,C.SURFACE,(px,py,pw,ph),border_radius=14)
        pygame.draw.rect(screen,C.GOLD,(px,py,pw,ph),3,border_radius=14)
        Label(px+pw//2,py+18,"⚡ CHOOSE DIFFICULTY",C.WHITE,20,True,True).draw(screen)
        
        loc_name = LOCATIONS.get(self.pending_travel_loc,{}).get('name','Workplace') if self.pending_travel_loc else 'Workplace'
        Label(px+pw//2,py+45,f"Traveling to: {loc_name}",C.DIM,13,center=True).draw(screen)
        
        diffs = [
            ("EASY — 1.5x pay, 2x XP", C.GREEN, "1"),
            ("MEDIUM — 3x pay, 5x XP", C.ACCENT, "2"),
            ("HARD — 6x pay, 10x XP", C.RED, "3"),
        ]
        for i,(label,color,key) in enumerate(diffs):
            by = py+75+i*52
            bg = color if state.difficulty==label.split(" —")[0].lower() else C.SURFACE2
            btn = pygame.Rect(px+20,by,pw-40,44)
            pygame.draw.rect(screen,bg,btn,border_radius=8)
            pygame.draw.rect(screen,color,btn,2,border_radius=8)
            Label(px+35,by+8,f"[{key}]",C.WHITE,16,True).draw(screen)
            Label(px+65,by+8,label,C.WHITE,14).draw(screen)
        
        Label(px+pw//2,py+ph-25,"ESC to cancel",C.DIM,11,center=True).draw(screen)

    # ── Buy Company Confirm ──

    def _draw_buy_confirm(self, screen):
        w, h = self.game.w, self.game.h
        dim = pygame.Surface((w,h),pygame.SRCALPHA); dim.fill((0,0,0,180))
        screen.blit(dim,(0,0))
        pw,ph = 450,260; px,py = (w-pw)//2, (h-ph)//2
        pygame.draw.rect(screen,C.SURFACE,(px,py,pw,ph),border_radius=14)
        pygame.draw.rect(screen,C.GOLD,(px,py,pw,ph),3,border_radius=14)
        Label(px+pw//2, py+25, "🏢 BUY INSTABUILT?", C.GOLD, 24, True, True).draw(screen)
        Label(px+pw//2, py+65, "You've met the requirements!", C.TEXT, 16, center=True).draw(screen)
        Label(px+pw//2, py+90, f"Lv{state.player.level} · CEO · ${state.player.balance:,.0f}", C.ACCENT, 15, center=True).draw(screen)
        # Buttons
        self._confirm_btn = Button(px+30, py+140, 190, 45, "✅ Claim Company ($6M)", C.GREEN, font_size=14,
                                    callback=self._confirm_buy)
        self._reset_btn = Button(px+240, py+140, 190, 45, "🔄 Start Fresh", C.RED, font_size=14,
                                  callback=self._reset_account)
        self._confirm_btn.draw(screen)
        self._reset_btn.draw(screen)
        Label(px+pw//2, py+210, "ESC to cancel", C.DIM, 12, center=True).draw(screen)

    # ── Career Shop ──

    def _draw_career_shop(self, screen):
        w, h = self.game.w, self.game.h
        # Dim background
        dim = pygame.Surface((w, h), pygame.SRCALPHA)
        dim.fill((0,0,0,160)); screen.blit(dim, (0,0))
        # Panel
        pw, ph = 700, 520
        px, py = (w-pw)//2, (h-ph)//2
        pygame.draw.rect(screen, C.SURFACE, (px, py, pw, ph), border_radius=12)
        pygame.draw.rect(screen, C.ACCENT, (px, py, pw, ph), 3, border_radius=12)
        Label(px+pw//2, py+15, "🏢 CAREER CENTER", C.WHITE, 22, True, True).draw(screen)
        Label(px+pw//2, py+42, "UP/DOWN: Navigate  ENTER/Click: Select  1-9: Quick  ESC: Close",
              C.DIM, 13, center=True).draw(screen)

        # Career list
        careers_list = [(cid, c) for cid, c in CAREERS.items()]
        clip = pygame.Rect(px+15, py+65, pw-30, ph-85)
        screen.set_clip(clip)
        for i, (cid, c) in enumerate(careers_list):
            ry = py+68 + i*48 - self.career_shop_scroll
            if ry < py+50 or ry > py+ph-20: continue
            unlocked = cid in state.unlocked_careers
            can_buy = not unlocked and state.is_career_unlocked(cid)
            is_sel = i == self.career_shop_sel
            is_active = cid == state.player.career_id
            bg = C.ACCENT if is_sel else (C.GREEN if is_active else C.SURFACE2)
            row = pygame.Rect(px+20, ry, pw-40, 44)
            pygame.draw.rect(screen, bg, row, border_radius=6)
            if is_active:
                pygame.draw.rect(screen, C.GREEN, row, 2, border_radius=6)
            if is_sel:
                pygame.draw.rect(screen, C.WHITE, row, 3, border_radius=6)
            dept_c = DEPT_COLORS.get(c.department, C.DIM)
            key_hint = f"[{i+1}]" if i < 9 else ">"
            Label(px+35, ry+4, key_hint, C.ACCENT, 14, True).draw(screen)
            Label(px+70, ry+4, c.title, C.WHITE, 15, True).draw(screen)
            Label(px+70, ry+24, f"{c.department} • ${c.salary_base:,}/yr", dept_c, 12).draw(screen)
            if unlocked:
                action = "ACTIVE" if cid == state.player.career_id else "SWITCH"
                Label(px+pw-120, ry+12, action, C.GREEN if cid == state.player.career_id else C.ACCENT, 13, True).draw(screen)
            elif can_buy:
                Label(px+pw-160, ry+4, f"🎖 {c.unlock_cost:.0f} promos", C.YELLOW, 14, True).draw(screen)
                Label(px+pw-160, ry+24, f"Lv{c.unlock_level} required", C.DIM, 11).draw(screen)
                Label(px+pw-240, ry+12, "EARN" if state.player.promotions >= c.unlock_cost else "NEED 🎖",
                      C.GREEN if state.player.promotions >= c.unlock_cost else C.RED, 14, True).draw(screen)
            else:
                need = c.unlock_cost
                lbl = f"🎖 {need:.0f}" if need > 0 else "🔒"
                Label(px+pw-120, ry+12, lbl, C.RED, 13, True).draw(screen)
                if need > 0:
                    Label(px+pw-200, ry+12, f"Lv{c.unlock_level}", C.DIM, 11).draw(screen)
        screen.set_clip(None)

# ═══════════════════════════════════════════════
# VICTORY SCREEN
# ═══════════════════════════════════════════════
class VictoryScreen(Screen):
    def __init__(self, game):
        super().__init__(game)
        w, h = SCREEN_W, SCREEN_H
        btn_w, btn_h, gap = 220, 54, 20
        total_w = btn_w * 2 + gap
        start_x = w//2 - total_w//2
        btn_y = int(h*0.85)
        # Buttons are built ONCE here (not every draw() frame) — recreating
        # a Button on every frame was wiping its pressed-state between the
        # mouse-down and mouse-up events, which is why Continue didn't work.
        self.continue_btn = Button(start_x, btn_y, btn_w, btn_h, "Continue", C.GOLD,
                                    text_color=(0,0,0), font_size=20, callback=self._continue)
        self.start_over_btn = Button(start_x + btn_w + gap, btn_y, btn_w, btn_h, "Start Over", C.RED,
                                      font_size=20, callback=self._start_over)

    def _continue(self):
        state._won = True  # already won, keep flag
        self.game.set_phase(Phase.WORLD_MAP)

    def _start_over(self):
        """Wipe the save and go back to the main menu, fresh."""
        import os
        state._won = False
        save_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "savegame.json")
        if os.path.exists(save_path):
            os.remove(save_path)
        try:
            from ..auth import get_save_path
            if state._profile:
                profile_path = get_save_path(state._profile)
                if os.path.exists(profile_path):
                    os.remove(profile_path)
        except Exception:
            pass
        state.__init__()
        state.save()
        self.game.set_phase(Phase.MAIN_MENU)

    def handle_event(self, event):
        # Only these two buttons dismiss the victory screen —
        # stray keypresses/clicks elsewhere no longer close it early.
        self.continue_btn.handle_event(event)
        self.start_over_btn.handle_event(event)

    def draw(self, screen):
        w, h = SCREEN_W, SCREEN_H
        screen.fill((0, 0, 0))
        import time
        t = time.time()
        
        # Animated gold particles
        for i in range(40):
            x = (w//2 + int(math.sin(t*2 + i*0.7) * w*0.4)) % w
            y = int((h*0.3 + i*17 + t*60) % h)
            r = 2 + i % 5
            alpha = 120 + int(80 * math.sin(t*3 + i))
            c = (255, 215, 0, min(255, alpha))
            pygame.draw.circle(screen, c[:3], (x, y), r)

        p = state.player
        Label(w//2, h*0.15, "🏆 CONGRATULATIONS! 🏆", (255,215,0), 48, True, True).draw(screen)
        Label(w//2, h*0.28, f"{p.name}, You've Built an Empire!", (255,255,255), 30, True, True).draw(screen)
        Label(w//2, h*0.38, f"Level {p.level} — ${p.balance:,.0f} — Day {state.day}", C.ACCENT, 22, center=True).draw(screen)
        
        stats = [
            f"🏭 Career: {p.career_title}  |  {p.experience_years:.1f} years",
            f"💰 Total Earned: ${p.balance:,.0f}",
            f"🔓 Careers Unlocked: {len(state.unlocked_careers)}/14",
            f"👷 Bob is very proud of you!",
        ]
        for i, s in enumerate(stats):
            Label(w//2, h*0.50 + i*32, s, C.TEXT, 17, center=True).draw(screen)

        Label(w//2, h*0.78, "InstaBuilt is complete. You are a legend.", C.GOLD, 18, center=True).draw(screen)

        self.continue_btn.draw(screen)
        self.start_over_btn.draw(screen)