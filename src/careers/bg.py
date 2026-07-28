"""Shared background images for career minigame screens — per-location support."""
import os, pygame

_cache = {}  # key: (w, h, location_id) → surface

ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
ALT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "assets")

# Location → background filename mapping
LOCATION_BG = {
    "factory":  "factory_bg.png",
    "warehouse": "warehouse_bg.png",
    "office":   "office_bg.png",
    # construction sites fall back to default
}

def get_minigame_bg(w, h, location_id=None):
    """Return scaled background for (w, h). Uses location-specific image if available."""
    key = (w, h, location_id)
    if key in _cache:
        return _cache[key]

    # Try location-specific image first
    img = None
    if location_id and location_id in LOCATION_BG:
        filename = LOCATION_BG[location_id]
        for d in (ASSETS_DIR, ALT_DIR):
            p = os.path.join(d, filename)
            if os.path.exists(p):
                try: img = pygame.image.load(p).convert(); break
                except: pass

    # Fall back to main menu background as default
    if img is None:
        for d in (ASSETS_DIR, ALT_DIR):
            p = os.path.join(d, "mainmenu_bg.png")
            if os.path.exists(p):
                try: img = pygame.image.load(p).convert(); break
                except: pass

    if img:
        bg = pygame.transform.smoothscale(img, (w, h))
        pale = pygame.Surface((w, h), pygame.SRCALPHA)
        pale.fill((255, 255, 255, 160))
        bg.blit(pale, (0, 0))
    else:
        # Fallback gradient
        bg = pygame.Surface((w, h))
        for y in range(h):
            t = y / h
            c = (int(28 + 12*t), int(32 + 8*t), int(26 + 6*t))
            pygame.draw.line(bg, c, (0, y), (w, y))

    _cache[key] = bg
    return bg
