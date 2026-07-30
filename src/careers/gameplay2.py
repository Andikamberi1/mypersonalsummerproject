"""Career gameplay Part 2 — remaining career minigames."""
import pygame
import math
import random
from ..constants import *
from ..state import state
from ..ui.components import Button, Panel, Label, ProgressBar, _get_font
from .bg import get_minigame_bg

# ═══════════════════════════════════════════════
# CRANE OPERATOR — Precision Lifting
# ═══════════════════════════════════════════════
class CranePrecisionScreen:
    def __init__(self, game, career):
        self.game = game
        self.career = career
        self.hook_x = SCREEN_W//2
        self.hook_y = 200
        self.hook_target_x = SCREEN_W//2
        self.load = None
        self.load_swing = 0
        self.targets = []
        self.current_target = 0
        self.score = 0
        self.shift_active = False
        self.shift_progress = 0
        self.timer = 0
        self._gen_targets()
        self._init_ui()

    def _init_ui(self):
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: self.game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Start Lifts", C.GREEN,
                               callback=self._start_shift)

    def _gen_targets(self):
        self.targets = []
        for i in range(5):
            self.targets.append({
                "x": 250 + random.randint(0, SCREEN_W-600),
                "y": 470 + random.randint(0, 80),
                "placed": False,
            })

    def _start_shift(self):
        self.shift_active = True
        self.score = 0
        self.timer = 0
        self.shift_progress = 0
        self.hook_x = SCREEN_W//2
        self.hook_y = 200
        self.load = None
        self.current_target = 0
        self._gen_targets()

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active:
            self.work_btn.handle_event(event)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.shift_active = False
            elif event.key == pygame.K_SPACE:
                self._grab_release()

    def _grab_release(self):
        if self.load:
            # Try to place on current target
            target = self.targets[self.current_target]
            dist = abs(self.hook_x - target["x"])
            if dist < 30 and 440 < self.hook_y < 530:
                target["placed"] = True
                self.load = None
                self.score += 1
                state.add_notification(f"🏗️ Module placed! Score: {self.score}")
                # Move to next
                self.current_target += 1
                if self.current_target >= len(self.targets):
                    perf = 1.0
                    pay = state.work_shift(perf, track_race=True)
                    state.add_notification(f"🏗️ All modules placed! Earned: ${pay:.2f}")
                    state.promote()
                    state.save()
                    self.shift_active = False
            else:
                self.load = None  # Dropped
        else:
            # Grab a load from the top
            self.load = {"swing": 0, "swing_v": 0}

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt
        self.shift_progress = min(100, self.timer / 50 * 100)
        keys = pygame.key.get_pressed()
        
        # Horizontal movement
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.hook_x -= 150 * dt
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.hook_x += 150 * dt
        # Vertical (cable)
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.hook_y = max(150, self.hook_y - 120 * dt)
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.hook_y = min(540, self.hook_y + 120 * dt)
        
        self.hook_x = max(180, min(SCREEN_W-180, self.hook_x))
        
        # Swing physics
        if self.load:
            self.load["swing_v"] += (self.hook_x - self.load.get("last_x", self.hook_x)) * 0.3
            self.load["swing"] += self.load["swing_v"] * dt
            self.load["swing_v"] *= 0.92  # damping
            self.load["last_x"] = self.hook_x

        if self.shift_progress >= 100:
            perf = max(0.2, self.score / len(self.targets))
            pay = state.work_shift(perf, track_race=True)
            state.add_notification(f"🏗️ Shift done! Placed: {self.score}/{len(self.targets)} | ${pay:.2f}")
            state.promote()
            state.save()
            self.shift_active = False

    def draw(self, screen):
        loc = state.player.location_id if hasattr(state, 'player') else None
        screen.blit(get_minigame_bg(screen.get_width(), screen.get_height(), loc), (0, 0))
        self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"🏗️ {self.career.title} — Crane Operations", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        
        # Skyline
        for bx in range(0, SCREEN_W, 80):
            h = random.Random(bx).randint(30, 100)
            pygame.draw.rect(screen, C.SURFACE2, (bx, 570-h, 78, h))
        
        # Crane tower
        tower_x = SCREEN_W//2
        pygame.draw.rect(screen, C.STEEL, (tower_x-8, 100, 16, 480))
        pygame.draw.rect(screen, C.STEEL, (tower_x-150, 100, 300, 12))
        # Jib
        for x in range(tower_x-120, tower_x+120, 10):
            pygame.draw.line(screen, C.BORDER, (x, 110), (x, 130), 1)
        
        # Cable
        pygame.draw.line(screen, C.DIM, (tower_x, 115), (self.hook_x, self.hook_y), 2)
        
        # Hook
        pygame.draw.rect(screen, C.ORANGE, (self.hook_x-10, self.hook_y-10, 20, 20), border_radius=3)
        
        # Load (if carrying)
        if self.load:
            lx = self.hook_x + self.load["swing"]
            ly = self.hook_y + 15
            # Steel beam
            pygame.draw.rect(screen, C.STEEL, (lx-45, ly, 90, 35), border_radius=4)
            pygame.draw.rect(screen, C.BORDER, (lx-45, ly, 90, 35), 2, border_radius=4)
            # "INSTABUILT" text
            lb = _get_font(10).render("INSTABUILT", True, C.WHITE)
            screen.blit(lb, (lx - lb.get_width()//2, ly+8))
        
        # Target zones
        for i, t in enumerate(self.targets):
            if t["placed"]:
                pygame.draw.rect(screen, (*C.GREEN, 60), (t["x"]-45, 460, 90, 35), border_radius=4)
                pygame.draw.line(screen, C.GREEN, (t["x"]-10, 455), (t["x"]+10, 490), 3)
                pygame.draw.line(screen, C.GREEN, (t["x"]+10, 455), (t["x"]-10, 490), 3)
            elif i == self.current_target:
                # Current target indicator
                pulse = 1 + 0.1 * math.sin(self.timer * 4)
                r = int(50 * pulse)
                pygame.draw.rect(screen, (*C.YELLOW, 60), (t["x"]-r, 455-r, r*2, r*2), 3, border_radius=6)
                pygame.draw.rect(screen, C.YELLOW, (t["x"]-45, 460, 90, 35), 2, border_radius=4)
            else:
                pygame.draw.rect(screen, C.BORDER, (t["x"]-45, 460, 90, 35), 2, border_radius=4)

        # Info
        Label(SCREEN_W//2-420, 120, f"Placed: {self.score}/{len(self.targets)} | Shift: {self.shift_progress:.0f}%", 
              C.WHITE, font_size=16).draw(screen)
        ProgressBar(SCREEN_W//2-420, 142, 400, 12, self.shift_progress/100, C.GREEN).draw(screen)
        Label(SCREEN_W//2-420, 530, "Arrow Keys: Move | SPACE: Grab/Release", C.DIM, font_size=14).draw(screen)
        
        self.back_btn.draw(screen)
        if not self.shift_active:
            self.work_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, f"🏗️ Construction Site — {LOCATIONS.get(state.player.location_id, {}).get('name', 'Site')}", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W-150, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)

# ═══════════════════════════════════════════════
# WELDER — Welding Skill
# ═══════════════════════════════════════════════
class WeldingSkillScreen:
    def __init__(self, game, career):
        self.game = game
        self.career = career
        self.weld_path = []
        self.current_point = 0
        self.welding = False
        self.cursor_x = SCREEN_W//2
        self.cursor_y = SCREEN_H//2 + 50
        self.weld_quality = 0
        self.pieces_welded = 0
        self.shift_active = False
        self.shift_progress = 0
        self.timer = 0
        self._gen_weld_path()
        self._init_ui()

    def _init_ui(self):
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: self.game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Start Welding", C.GREEN,
                               callback=self._start_shift)

    def _gen_weld_path(self):
        # Generate a welding line between two points with a curve
        self.weld_path = []
        start_x = SCREEN_W//2 - 200 + random.randint(-40, 40)
        start_y = 300 + random.randint(-30, 30)
        end_x = SCREEN_W//2 + 200 + random.randint(-40, 40)
        end_y = 300 + random.randint(-30, 30)
        # Quadratic bezier
        cx = (start_x + end_x)//2 + random.randint(-50, 50)
        cy = (start_y + end_y)//2 + random.randint(-80, 80)
        for t in range(0, 101, 2):
            t = t / 100
            x = (1-t)**2 * start_x + 2*(1-t)*t * cx + t**2 * end_x
            y = (1-t)**2 * start_y + 2*(1-t)*t * cy + t**2 * end_y
            self.weld_path.append((x, y))
        self.current_point = 0

    def _start_shift(self):
        self.shift_active = True
        self.welding = False
        self.pieces_welded = 0
        self.weld_quality = 0
        self.timer = 0
        self.shift_progress = 0
        self.current_point = 0
        self._gen_weld_path()

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active:
            self.work_btn.handle_event(event)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.shift_active = False
            elif event.key == pygame.K_SPACE:
                self.welding = True
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                self.welding = False
                # Score the weld
                if self.current_point > 10:
                    quality = min(1.0, self.current_point / len(self.weld_path))
                    self.weld_quality += quality
                    self.pieces_welded += 1
                    state.add_notification(f"⚡ Weld complete! Quality: {quality*100:.0f}%")
                self.current_point = 0
                self._gen_weld_path()
                # Check progress
                if self.pieces_welded >= 5:
                    perf = self.weld_quality / 5
                    pay = state.work_shift(perf, track_race=True)
                    state.add_notification(f"⚡ Welding done! Quality avg: {perf*100:.0f}% | ${pay:.2f}")
                    state.promote()
                    state.save()
                    self.shift_active = False

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt
        self.shift_progress = min(100, self.timer / state.get_shift_time() * 100)  # diff-scaled
        
        # Follow weld path with cursor
        if self.welding and self.current_point < len(self.weld_path):
            target = self.weld_path[self.current_point]
            dx = target[0] - self.cursor_x
            dy = target[1] - self.cursor_y
            dist = math.sqrt(dx*dx + dy*dy)
            if dist < 8:
                self.current_point += 1
            else:
                speed = 250
                self.cursor_x += dx/dist * speed * dt
                self.cursor_y += dy/dist * speed * dt
        
        if self.shift_progress >= 100:
            perf = max(0.2, self.weld_quality / max(5, 1))
            pay = state.work_shift(perf, track_race=True)
            state.add_notification(f"⚡ Shift over! Welds: {self.pieces_welded} | ${pay:.2f}")
            state.promote()
            state.save()
            self.shift_active = False

    def draw(self, screen):
        loc = state.player.location_id if hasattr(state, 'player') else None
        screen.blit(get_minigame_bg(screen.get_width(), screen.get_height(), loc), (0, 0))
        self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"⚡ {self.career.title} — Welding Bay", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        
        # Steel plates
        plate_w, plate_h = 180, 120
        pygame.draw.rect(screen, C.STEEL, (SCREEN_W//2 - plate_w, 280 - plate_h//2, plate_w*2, plate_h), border_radius=4)
        pygame.draw.rect(screen, C.BORDER, (SCREEN_W//2 - plate_w, 280 - plate_h//2, plate_w*2, plate_h), 2, border_radius=4)
        
        # Weld path
        if len(self.weld_path) > 1:
            for i in range(len(self.weld_path)-1):
                alpha = 100 if i < self.current_point else 50
                c = C.ORANGE if i < self.current_point else C.DIM
                pygame.draw.line(screen, (*c, alpha), self.weld_path[i], self.weld_path[i+1], 4)
        
        # Welding torch cursor
        pygame.draw.circle(screen, C.YELLOW if self.welding else C.WHITE, (int(self.cursor_x), int(self.cursor_y)), 8)
        if self.welding:
            # Sparks
            for _ in range(5):
                sx = self.cursor_x + random.randint(-15, 15)
                sy = self.cursor_y + random.randint(-15, 15)
                pygame.draw.circle(screen, C.ORANGE, (int(sx), int(sy)), 2)
        
        # Info
        Label(SCREEN_W//2-420, 120, f"Welds: {self.pieces_welded}/5 | Shift: {self.shift_progress:.0f}%",
              C.WHITE, font_size=16).draw(screen)
        ProgressBar(SCREEN_W//2-420, 142, 400, 12, self.shift_progress/100, C.GREEN).draw(screen)
        Label(SCREEN_W//2-420, 105, "SPACE: Hold to weld along the line", C.DIM, font_size=14).draw(screen)
        
        self.back_btn.draw(screen)
        if not self.shift_active:
            self.work_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, "⚡ InstaBuilt Factory — Welding Bay", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W-150, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)

# ═══════════════════════════════════════════════
# CARPENTER — Blueprint Following
# ═══════════════════════════════════════════════
class CarpentryBlueprintScreen:
    def __init__(self, game, career):
        self.game = game
        self.career = career
        self.blueprint = []  # sequence of cut positions
        self.current_step = 0
        self.cursor_x = 0
        self.saw_position = 0
        self.cutting = False
        self.cut_accuracy = 0
        self.pieces_done = 0
        self.shift_active = False
        self.shift_progress = 0
        self.timer = 0
        self._gen_blueprint()
        self._init_ui()

    def _init_ui(self):
        self.back_btn = Button(20, 20, 90, 35, "Exit", C.RED, font_size=15,
                               callback=lambda: self.game.set_phase(Phase.WORLD_MAP))
        self.work_btn = Button(SCREEN_W//2-80, SCREEN_H-60, 160, 45, "Start Carpentry", C.GREEN,
                               callback=self._start_shift)

    def _gen_blueprint(self):
        # Generate 5-8 target cuts along a board
        self.blueprint = []
        for i in range(random.randint(5, 8)):
            self.blueprint.append({
                "pos": 200 + i * 80 + random.randint(-15, 15),
                "done": False,
            })
        self.current_step = 0

    def _start_shift(self):
        self.shift_active = True
        self.pieces_done = 0
        self.cut_accuracy = 0
        self.timer = 0
        self.shift_progress = 0
        self.current_step = 0
        self.cutting = False
        self._gen_blueprint()

    def handle_event(self, event):
        self.back_btn.handle_event(event)
        if not self.shift_active:
            self.work_btn.handle_event(event)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.shift_active = False
            elif event.key == pygame.K_SPACE and self.current_step < len(self.blueprint):
                # Make cut
                target = self.blueprint[self.current_step]
                dist = abs(self.saw_position - target["pos"])
                accuracy = max(0, 1.0 - dist / 40)
                self.cut_accuracy += accuracy
                target["done"] = True
                self.current_step += 1
                self.pieces_done += 1
                state.add_notification(f"🪚 Cut! Accuracy: {accuracy*100:.0f}%")
                if self.current_step >= len(self.blueprint):
                    perf = self.cut_accuracy / len(self.blueprint)
                    pay = state.work_shift(perf, track_race=True)
                    state.add_notification(f"🪚 Piece complete! Avg accuracy: {perf*100:.0f}% | ${pay:.2f}")
                    state.promote()
                    state.save()
                    self._gen_blueprint()
                    if self.pieces_done >= 3:
                        self.shift_active = False

    def update(self, dt):
        if not self.shift_active: return
        self.timer += dt
        self.shift_progress = min(100, self.timer / 50 * 100)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.saw_position -= 200 * dt
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.saw_position += 200 * dt
        self.saw_position = max(180, min(SCREEN_W-180, self.saw_position))

        if self.shift_progress >= 100:
            perf = max(0.2, self.cut_accuracy / max(len(self.blueprint), 1))
            pay = state.work_shift(perf, track_race=True)
            state.add_notification(f"🪚 Shift complete! ${pay:.2f}")
            state.promote()
            state.save()
            self.shift_active = False

    def draw(self, screen):
        loc = state.player.location_id if hasattr(state, 'player') else None
        screen.blit(get_minigame_bg(screen.get_width(), screen.get_height(), loc), (0, 0))
        self._draw_hud(screen)
        Panel(SCREEN_W//2-430, 60, 860, 560, C.SURFACE).draw(screen)
        Label(SCREEN_W//2, 80, f"🪚 {self.career.title} — Woodshop", C.WHITE, font_size=22, bold=True, center=True).draw(screen)
        
        # Wood board
        board_y = 380
        pygame.draw.rect(screen, C.WOOD, (140, board_y - 30, SCREEN_W-280, 60), border_radius=6)
        pygame.draw.rect(screen, (120, 75, 35), (140, board_y - 30, SCREEN_W-280, 60), 2, border_radius=6)
        # Wood grain
        for gx in range(150, SCREEN_W-150, 15):
            pygame.draw.line(screen, (140, 90, 50), (gx, board_y-25), (gx, board_y+25), 1)
        
        # Cut markers from blueprint
        for i, cut in enumerate(self.blueprint):
            if cut["done"]:
                pygame.draw.line(screen, C.GREEN, (cut["pos"], board_y-35), (cut["pos"], board_y+35), 3)
            elif i == self.current_step:
                pulse = 1 + 0.1 * math.sin(self.timer*5)
                c = tuple(int(v*pulse) for v in C.YELLOW)
                pygame.draw.line(screen, c, (cut["pos"], board_y-35), (cut["pos"], board_y+35), 3)
            else:
                pygame.draw.line(screen, C.DIM, (cut["pos"], board_y-20), (cut["pos"], board_y+20), 2)

        # Saw blade
        saw_y = board_y
        saw_w = 6
        pygame.draw.rect(screen, C.STEEL, 
                        (self.saw_position - saw_w, saw_y - 50, saw_w*2, 100), border_radius=2)
        # Blade teeth
        for ty in range(saw_y-45, saw_y+45, 6):
            pygame.draw.polygon(screen, C.WHITE, [
                (self.saw_position - saw_w-4, ty-2),
                (self.saw_position - saw_w, ty+2),
                (self.saw_position - saw_w, ty-2),
            ])
            pygame.draw.polygon(screen, C.WHITE, [
                (self.saw_position + saw_w+4, ty-2),
                (self.saw_position + saw_w, ty+2),
                (self.saw_position + saw_w, ty-2),
            ])

        # Info
        Label(SCREEN_W//2-420, 120, f"Cuts: {self.pieces_done} pieces | Shift: {self.shift_progress:.0f}%",
              C.WHITE, font_size=16).draw(screen)
        ProgressBar(SCREEN_W//2-420, 142, 400, 12, self.shift_progress/100, C.GREEN).draw(screen)
        Label(SCREEN_W//2-420, 530, "← → Move saw | SPACE: Cut | Match the yellow marks!", C.DIM, font_size=14).draw(screen)
        
        self.back_btn.draw(screen)
        if not self.shift_active:
            self.work_btn.draw(screen)

    def _draw_hud(self, screen):
        p = state.player
        pygame.draw.rect(screen, C.HEADER, (0, 0, SCREEN_W, 38))
        Label(15, 10, f"🪚 Construction Site", C.WHITE, font_size=16).draw(screen)
        Label(SCREEN_W-150, 10, f"💰 ${p.balance:,.2f}", C.GREEN, font_size=16).draw(screen)
