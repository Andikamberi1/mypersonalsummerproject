"""Main game engine — ties all screens and systems together."""
import pygame
import sys
import src.constants as consts
from .state import state

class Game:
    def __init__(self):
        pygame.init()
        
        # Detect monitor and size window to it
        info = pygame.display.Info()
        consts.SCREEN_W = info.current_w
        consts.SCREEN_H = info.current_h - 60  # leave taskbar room
        consts.SCREEN_W = max(consts.SCREEN_W, 1024)
        consts.SCREEN_H = max(consts.SCREEN_H, 680)
        
        self.w = consts.SCREEN_W
        self.h = consts.SCREEN_H
        
        self.screen = pygame.display.set_mode((self.w, self.h), pygame.RESIZABLE)
        pygame.display.set_caption(consts.TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.phase = consts.Phase.MAIN_MENU
        self.current_screen = None
        self.fullscreen = False
        
        # Lazy-import screens AFTER constants are updated
        self._set_screen()
        # Set window icon from logo
        import os
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "logo.png")
        if os.path.exists(logo_path):
            try:
                icon = pygame.image.load(logo_path)
                pygame.display.set_icon(icon)
            except: pass
        else:
            try: pygame.display.set_icon(pygame.Surface((32,32)))
            except: pass

    def _set_screen(self):
        """Instantiate the correct screen object for the current phase."""
        # Lazy imports so constants.SCREEN_W/H are already set
        from .ui.screens import MainMenu, JobApplication, WorldMap, LeaderboardScreen, VictoryScreen
        from .careers.gameplay import CareerScreen
        
        if self.phase == consts.Phase.MAIN_MENU:
            self.current_screen = MainMenu(self)
        elif self.phase == consts.Phase.JOB_APPLY:
            self.current_screen = JobApplication(self)
        elif self.phase == consts.Phase.WORLD_MAP:
            self.current_screen = WorldMap(self)
        elif self.phase == consts.Phase.CAREER_PLAY:
            career = consts.CAREERS.get(state.player.career_id)
            if career:
                self.current_screen = CareerScreen.get_screen(self, career)
            else:
                self.current_screen = WorldMap(self)
        elif self.phase == consts.Phase.LEADERBOARD:
            self.current_screen = LeaderboardScreen(self)
            self.current_screen._load()
        elif self.phase == consts.Phase.VICTORY:
            self.current_screen = VictoryScreen(self)
        else:
            self.current_screen = WorldMap(self)

    def set_phase(self, phase):
        self.phase = phase
        self._set_screen()

    def quit(self):
        self.running = False

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            self.w, self.h = self.screen.get_width(), self.screen.get_height()
        else:
            self.screen = pygame.display.set_mode((self.w, self.h), pygame.RESIZABLE)
        consts.SCREEN_W, consts.SCREEN_H = self.w, self.h
        self._set_screen()  # rebuild screen at new size

    def run(self):
        while self.running:
            dt = self.clock.tick(consts.FPS) / 1000.0
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                elif event.type == pygame.VIDEORESIZE:
                    self.w, self.h = event.w, event.h
                    consts.SCREEN_W = event.w
                    consts.SCREEN_H = event.h
                    self.screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                else:
                    if self.current_screen:
                        self.current_screen.handle_event(event)
            
            if self.current_screen:
                if hasattr(self.current_screen, 'update'):
                    self.current_screen.update(dt)
                self.current_screen.draw(self.screen)
            
            pygame.display.flip()
        
        pygame.quit()
        sys.exit(0)
