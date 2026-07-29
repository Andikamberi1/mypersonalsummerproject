"""Career minigame backgrounds — same white-tinted image as main menu."""
import os, pygame
from ..constants import C

_cache = {}
ASSETS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")

def get_minigame_bg(w, h, location_id=None):
    key = (w, h)
    if key in _cache:
        return _cache[key]
    bg = pygame.Surface((w, h))
    path = os.path.join(ASSETS, "mainmenu_bg.png")
    if os.path.exists(path):
        try:
            img = pygame.image.load(path).convert()
            bg.blit(pygame.transform.smoothscale(img, (w, h)), (0, 0))
            pale = pygame.Surface((w, h), pygame.SRCALPHA)
            pale.fill((255, 255, 255, 160))
            bg.blit(pale, (0, 0))
        except:
            bg.fill(C.BG)
    else:
        bg.fill(C.BG)
    _cache[key] = bg
    return bg
