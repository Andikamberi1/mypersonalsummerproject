"""Reusable UI components — buttons, panels, sliders, inputs."""
import pygame
from ..constants import C, SCREEN_W, SCREEN_H

# Try to get a nice font path
import os
_sys_fonts = [
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/seguiemj.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/calibri.ttf",
]

def _get_font(size=24, bold=False):
    for fp in _sys_fonts:
        if os.path.exists(fp):
            try:
                return pygame.font.Font(fp, size)
            except:
                pass
    return pygame.font.Font(None, size)

class Button:
    def __init__(self, x, y, w, h, text, color=C.ACCENT, hover_color=None, 
                 text_color=C.WHITE, font_size=20, icon="", callback=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.icon = icon
        self.color = color
        self.hover_color = hover_color or tuple(min(c+40, 255) for c in color)
        self.text_color = text_color
        self.font = _get_font(font_size)
        self.callback = callback
        self.hovered = False
        self.pressed = False
        self.disabled = False
        self.alpha = 255

    def handle_event(self, event):
        if self.disabled: return False
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.pressed = True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.pressed and self.rect.collidepoint(event.pos):
                self.pressed = False
                if self.callback:
                    self.callback()
                return True
            self.pressed = False
        return False

    def draw(self, screen):
        c = self.hover_color if self.hovered else self.color
        if self.pressed:
            c = tuple(max(0, v-30) for v in c)
        if self.disabled:
            c = tuple(v//3 for v in c)
        # Rounded rect
        pygame.draw.rect(screen, c, self.rect, border_radius=8)
        pygame.draw.rect(screen, C.BORDER, self.rect, 2, border_radius=8)
        # Text
        label = self.icon + " " + self.text if self.icon else self.text
        txt = self.font.render(label, True, self.text_color)
        r = txt.get_rect(center=self.rect.center)
        screen.blit(txt, r)

class Panel:
    def __init__(self, x, y, w, h, color=C.SURFACE, border=True, radius=12):
        self.rect = pygame.Rect(x, y, w, h)
        self.color = color
        self.border = border
        self.radius = radius

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=self.radius)
        if self.border:
            pygame.draw.rect(screen, C.BORDER, self.rect, 2, border_radius=self.radius)

class Label:
    def __init__(self, x, y, text, color=C.TEXT, font_size=18, bold=False, center=False):
        self.x, self.y = x, y
        self.text = text
        self.color = color
        self.font = _get_font(font_size, bold)
        self.center = center
        self._rendered = None
        self._update()

    def _update(self):
        self._rendered = self.font.render(str(self.text), True, self.color)

    def set_text(self, text):
        self.text = text
        self._update()

    def draw(self, screen):
        if self.center:
            r = self._rendered.get_rect(center=(self.x, self.y))
            screen.blit(self._rendered, r)
        else:
            screen.blit(self._rendered, (self.x, self.y))

class ProgressBar:
    def __init__(self, x, y, w, h, progress=0.0, color=C.ACCENT, bg=C.SURFACE2, border=True):
        self.rect = pygame.Rect(x, y, w, h)
        self.progress = min(max(progress, 0.0), 1.0)
        self.color = color
        self.bg = bg
        self.border = border

    def draw(self, screen):
        pygame.draw.rect(screen, self.bg, self.rect, border_radius=6)
        if self.progress > 0:
            fill_w = int(self.rect.width * self.progress)
            fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_w, self.rect.height)
            pygame.draw.rect(screen, self.color, fill_rect, border_radius=6)
        if self.border:
            pygame.draw.rect(screen, C.BORDER, self.rect, 1, border_radius=6)

class ScrollPanel:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.scroll_y = 0
        self.max_scroll = 0
        self.content_height = 0
        self.scrollbar_w = 8
        self.dragging = False
        self.drag_start_y = 0
        self.drag_scroll_start = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEWHEEL:
            self.scroll_y = max(0, min(self.scroll_y - event.y * 30, self.max_scroll))
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Check scrollbar click
            sb_rect = pygame.Rect(self.rect.right - self.scrollbar_w, self.rect.y, 
                                   self.scrollbar_w, self.rect.height)
            if sb_rect.collidepoint(event.pos):
                self.dragging = True
                self.drag_start_y = event.pos[1]
                self.drag_scroll_start = self.scroll_y
                return True
        if event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        if event.type == pygame.MOUSEMOTION and self.dragging:
            dy = event.pos[1] - self.drag_start_y
            ratio = self.max_scroll / max(self.rect.height - 40, 1)
            self.scroll_y = max(0, min(self.drag_scroll_start + dy * ratio, self.max_scroll))
            return True
        return False

    def draw_scrollbar(self, screen):
        if self.content_height <= self.rect.height:
            return
        bar_h = max(30, self.rect.height * self.rect.height / self.content_height)
        bar_y = self.rect.y + (self.scroll_y / self.max_scroll) * (self.rect.height - bar_h) if self.max_scroll > 0 else self.rect.y
        sb_rect = pygame.Rect(self.rect.right - self.scrollbar_w, bar_y, self.scrollbar_w, bar_h)
        pygame.draw.rect(screen, C.BORDER, sb_rect, border_radius=4)

    def begin_clip(self, screen):
        screen.set_clip(self.rect)

    def end_clip(self, screen):
        screen.set_clip(None)

class TextInput:
    def __init__(self, x, y, w, h, placeholder="", font_size=20):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = ""
        self.placeholder = placeholder
        self.font = _get_font(font_size)
        self.active = False
        self.cursor_visible = True
        self.cursor_timer = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                self.active = False
            elif event.key == pygame.K_ESCAPE:
                self.active = False
                self.text = ""
            elif len(self.text) < 30:
                self.text += event.unicode
            return True
        return False

    def draw(self, screen, dt=0):
        c = C.ACCENT if self.active else C.BORDER
        pygame.draw.rect(screen, C.SURFACE2, self.rect, border_radius=6)
        pygame.draw.rect(screen, c, self.rect, 2, border_radius=6)
        if self.text:
            txt = self.font.render(self.text, True, C.WHITE)
        else:
            txt = self.font.render(self.placeholder, True, C.DIM)
        screen.blit(txt, (self.rect.x + 10, self.rect.y + self.rect.height//2 - txt.get_height()//2))
        if self.active:
            self.cursor_timer += dt
            if int(self.cursor_timer * 2) % 2 == 0:
                cx = self.rect.x + 12 + (self.font.size(self.text)[0] if self.text else 0)
                pygame.draw.line(screen, C.WHITE, (cx, self.rect.y+8), (cx, self.rect.y+self.rect.h-8), 2)
