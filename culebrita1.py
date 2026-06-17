import pygame
import random
import math
import sys

# ──────────────────────────────────────────────
#  INICIALIZACIÓN
# ──────────────────────────────────────────────
pygame.init()
pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)

# ──────────────────────────────────────────────
#  PALETA DE COLORES
# ──────────────────────────────────────────────
C_BG        = (15,  25,  40)
C_PANEL     = (22,  36,  58)
C_BORDER    = (50,  90, 150)
C_HEAD      = (80, 220, 120)
C_BODY1     = (40, 180,  90)
C_BODY2     = (30, 140,  70)
C_FOOD      = (255,  80,  80)
C_FOOD2     = (255, 160,  60)
C_WHITE     = (240, 240, 255)
C_GRAY      = (130, 145, 170)
C_YELLOW    = (255, 220,  60)
C_ACCENT    = ( 90, 160, 255)
C_BTN       = ( 35,  55,  90)
C_BTN_H     = ( 55,  85, 140)
C_BTN_ACT   = ( 20, 120,  80)
C_RED       = (220,  60,  60)
C_DARK      = (  8,  15,  25)

# ──────────────────────────────────────────────
#  GENERADOR DE SONIDOS (sin archivos externos)
# ──────────────────────────────────────────────
RATE = 44100

def _gen_wave(freq, duration, wave='sine', volume=0.4, fade_out=True):
    """Genera un array de muestras PCM para un tono."""
    n = int(RATE * duration)
    buf = []
    for i in range(n):
        t = i / RATE
        if wave == 'sine':
            s = math.sin(2 * math.pi * freq * t)
        elif wave == 'square':
            s = 1.0 if math.sin(2 * math.pi * freq * t) > 0 else -1.0
        elif wave == 'triangle':
            s = 2 * abs(2 * (t * freq - math.floor(t * freq + 0.5))) - 1
        else:
            s = math.sin(2 * math.pi * freq * t)
        if fade_out:
            s *= max(0.0, 1.0 - i / n)
        buf.append(int(s * volume * 32767))
    import array as _arr
    stereo = _arr.array('h')
    for v in buf:
        stereo.append(v)
        stereo.append(v)
    snd = pygame.sndarray.make_sound(
        __import__('numpy').array([[v, v] for v in buf], dtype='int16')
    )
    return snd

def _gen_eat():
    """Sonido de comer: arpegio ascendente."""
    import numpy as np
    n = int(RATE * 0.18)
    buf = np.zeros(n)
    for i, (f, start_frac, dur_frac) in enumerate([
        (523, 0.0,  0.5),
        (659, 0.3,  0.5),
        (784, 0.6,  0.6),
    ]):
        s = int(start_frac * n)
        e = min(n, s + int(dur_frac * n))
        for j in range(s, e):
            t = (j - s) / RATE
            fade = max(0.0, 1.0 - (j - s) / (e - s))
            buf[j] += math.sin(2 * math.pi * f * t) * 0.3 * fade
    arr = np.clip(buf * 32767, -32767, 32767).astype('int16')
    return pygame.sndarray.make_sound(np.column_stack([arr, arr]))

def _gen_die():
    """Sonido de muerte: descenso dramático."""
    import numpy as np
    n = int(RATE * 0.5)
    buf = np.zeros(n)
    for j in range(n):
        t = j / RATE
        freq = 440 * (1.0 - j / n * 0.7)
        fade = max(0.0, 1.0 - j / n)
        buf[j] = math.sin(2 * math.pi * freq * t) * 0.5 * fade
        buf[j] += (random.random() * 2 - 1) * 0.08 * fade
    arr = np.clip(buf * 32767, -32767, 32767).astype('int16')
    return pygame.sndarray.make_sound(np.column_stack([arr, arr]))

def _gen_move():
    """Sonido suave de movimiento."""
    import numpy as np
    n = int(RATE * 0.04)
    buf = np.zeros(n)
    for j in range(n):
        t = j / RATE
        fade = max(0.0, 1.0 - j / n)
        buf[j] = math.sin(2 * math.pi * 280 * t) * 0.08 * fade
    arr = np.clip(buf * 32767, -32767, 32767).astype('int16')
    return pygame.sndarray.make_sound(np.column_stack([arr, arr]))

def _gen_menu():
    """Clic de menú."""
    import numpy as np
    n = int(RATE * 0.06)
    buf = np.zeros(n)
    for j in range(n):
        t = j / RATE
        fade = max(0.0, 1.0 - j / n)
        buf[j] = math.sin(2 * math.pi * 660 * t) * 0.2 * fade
    arr = np.clip(buf * 32767, -32767, 32767).astype('int16')
    return pygame.sndarray.make_sound(np.column_stack([arr, arr]))

try:
    import numpy as np
    SND_EAT  = _gen_eat()
    SND_DIE  = _gen_die()
    SND_MOVE = _gen_move()
    SND_MENU = _gen_menu()
    SOUND_OK = True
except Exception:
    SOUND_OK = False

def play(snd, vol=1.0):
    if not SOUND_OK:
        return
    try:
        snd.set_volume(vol)
        snd.play()
    except Exception:
        pass

# ──────────────────────────────────────────────
#  CONFIGURACIÓN POR DEFECTO
# ──────────────────────────────────────────────
CFG = {
    "vol_music":   0.4,   # volumen de efectos 0-1
    "speed":       12,    # FPS / velocidad (5-30)
    "block":       16,    # tamaño de bloque en px (10-30)
    "sensitivity": 1,     # 1 = normal, 2 = alta (doble giro permitido)
    "width":       800,
    "height":      620,
}
MARGIN_TOP = 50   # barra de puntaje

# ──────────────────────────────────────────────
#  VENTANA
# ──────────────────────────────────────────────
screen = pygame.display.set_mode((CFG["width"], CFG["height"]))
pygame.display.set_caption("🐍 Culebrita Orion")
clock = pygame.time.Clock()

# Fuentes
def mk_font(size, bold=False):
    for name in ["Segoe UI", "Arial", "Ubuntu", "DejaVu Sans", None]:
        try:
            return pygame.font.SysFont(name, size, bold=bold)
        except Exception:
            pass
    return pygame.font.Font(None, size)

F_TITLE  = mk_font(44, bold=True)
F_BIG    = mk_font(30, bold=True)
F_MED    = mk_font(22)
F_SMALL  = mk_font(17)

# ──────────────────────────────────────────────
#  UTILIDADES DE DIBUJO
# ──────────────────────────────────────────────
def draw_text(surf, text, font, color, cx, cy, anchor="center"):
    img = font.render(text, True, color)
    r = img.get_rect()
    if anchor == "center":
        r.center = (cx, cy)
    elif anchor == "midleft":
        r.midleft = (cx, cy)
    elif anchor == "midright":
        r.midright = (cx, cy)
    surf.blit(img, r)
    return r

def draw_rounded_rect(surf, color, rect, radius=10, border=0, border_color=None):
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surf, border_color, rect, border, border_radius=radius)

class Button:
    def __init__(self, x, y, w, h, text, font=None, color=C_BTN, hover=C_BTN_H, radius=10):
        self.rect   = pygame.Rect(x, y, w, h)
        self.text   = text
        self.font   = font or F_MED
        self.color  = color
        self.hover  = hover
        self.radius = radius
        self._hov   = False

    def draw(self, surf):
        col = self.hover if self._hov else self.color
        draw_rounded_rect(surf, col, self.rect, self.radius, 2, C_BORDER)
        draw_text(surf, self.text, self.font, C_WHITE,
                  self.rect.centerx, self.rect.centery)

    def update(self, pos):
        self._hov = self.rect.collidepoint(pos)

    def clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False

# ──────────────────────────────────────────────
#  PANTALLA DE CONFIGURACIÓN
# ──────────────────────────────────────────────
class Slider:
    def __init__(self, x, y, w, label, key, mn, mx, step, fmt="{:.0f}"):
        self.rect  = pygame.Rect(x, y, w, 8)
        self.label = label
        self.key   = key
        self.mn    = mn
        self.mx    = mx
        self.step  = step
        self.fmt   = fmt
        self.drag  = False

    def _val_to_x(self, v):
        frac = (v - self.mn) / (self.mx - self.mn)
        return self.rect.x + int(frac * self.rect.w)

    def _x_to_val(self, px):
        frac = max(0.0, min(1.0, (px - self.rect.x) / self.rect.w))
        raw  = self.mn + frac * (self.mx - self.mn)
        steps = round((raw - self.mn) / self.step)
        return min(self.mx, self.mn + steps * self.step)

    def draw(self, surf):
        # Carril
        pygame.draw.rect(surf, C_PANEL, self.rect, border_radius=4)
        # Relleno
        val  = CFG[self.key]
        fill = self._val_to_x(val)
        filled = pygame.Rect(self.rect.x, self.rect.y,
                             fill - self.rect.x, self.rect.h)
        pygame.draw.rect(surf, C_ACCENT, filled, border_radius=4)
        # Handle
        hx = self._val_to_x(val)
        pygame.draw.circle(surf, C_WHITE, (hx, self.rect.centery), 10)
        pygame.draw.circle(surf, C_ACCENT, (hx, self.rect.centery), 7)
        # Texto
        draw_text(surf, self.label, F_SMALL, C_GRAY,
                  self.rect.x, self.rect.y - 18, "midleft")
        draw_text(surf, self.fmt.format(CFG[self.key]), F_SMALL, C_YELLOW,
                  self.rect.right, self.rect.y - 18, "midright")

    def handle(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            hx = self._val_to_x(CFG[self.key])
            if abs(event.pos[0] - hx) < 14 and abs(event.pos[1] - self.rect.centery) < 14:
                self.drag = True
        if event.type == pygame.MOUSEBUTTONUP:
            self.drag = False
        if event.type == pygame.MOUSEMOTION and self.drag:
            CFG[self.key] = self._x_to_val(event.pos[0])


def settings_screen():
    W, H  = CFG["width"], CFG["height"]
    cx    = W // 2
    SL_W  = 380
    SL_X  = cx - SL_W // 2
    sliders = [
        Slider(SL_X, 190, SL_W, "🔊 Volumen", "vol_music", 0.0, 1.0, 0.05, "{:.0%}"),
        Slider(SL_X, 280, SL_W, "⚡ Velocidad (FPS)", "speed", 5, 30, 1, "{:.0f}"),
        Slider(SL_X, 370, SL_W, "📐 Tamaño de bloque (px)", "block", 10, 30, 2, "{:.0f}"),
        Slider(SL_X, 460, SL_W, "🎮 Sensibilidad (giros)", "sensitivity", 1, 3, 1, "{:.0f}"),
    ]
    btn_back = Button(cx - 90, H - 90, 180, 48, "← Volver", F_MED)

    running = True
    while running:
        mx, my = pygame.mouse.get_pos()
        btn_back.update((mx, my))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            if btn_back.clicked(event):
                play(SND_MENU, CFG["vol_music"])
                running = False
            for sl in sliders:
                sl.handle(event)

        screen.fill(C_DARK)
        # Fondo decorativo
        for i in range(0, W, 40):
            pygame.draw.line(screen, (20, 35, 55), (i, 0), (i, H))
        for j in range(0, H, 40):
            pygame.draw.line(screen, (20, 35, 55), (0, j), (W, j))

        draw_rounded_rect(screen, C_PANEL,
                          pygame.Rect(cx - 240, 80, 480, H - 140), 16, 2, C_BORDER)

        draw_text(screen, "⚙  CONFIGURACIÓN", F_BIG, C_ACCENT, cx, 115)
        pygame.draw.line(screen, C_BORDER, (cx - 200, 140), (cx + 200, 140), 2)

        for sl in sliders:
            sl.draw(screen)

        btn_back.draw(screen)
        pygame.display.flip()
        clock.tick(60)


# ──────────────────────────────────────────────
#  MENÚ PRINCIPAL
# ──────────────────────────────────────────────
def main_menu():
    W, H = CFG["width"], CFG["height"]
    cx   = W // 2

    btn_play  = Button(cx - 110, 310, 220, 54, "▶  JUGAR", F_BIG, C_BTN_ACT, (30, 160, 110))
    btn_cfg   = Button(cx - 110, 385, 220, 48, "⚙  Configuración", F_MED)
    btn_quit  = Button(cx - 110, 450, 220, 48, "✕  Salir", F_MED, C_RED, (180, 40, 40))

    tick = 0
    running = True
    while running:
        tick += 1
        mx, my = pygame.mouse.get_pos()
        for b in [btn_play, btn_cfg, btn_quit]:
            b.update((mx, my))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if btn_play.clicked(event):
                play(SND_MENU, CFG["vol_music"])
                return "play"
            if btn_cfg.clicked(event):
                play(SND_MENU, CFG["vol_music"])
                settings_screen()
            if btn_quit.clicked(event):
                pygame.quit(); sys.exit()

        # Fondo
        screen.fill(C_DARK)
        for i in range(0, W, 40):
            pygame.draw.line(screen, (20, 35, 55), (i, 0), (i, H))
        for j in range(0, H, 40):
            pygame.draw.line(screen, (20, 35, 55), (0, j), (W, j))

        # Panel central
        draw_rounded_rect(screen, C_PANEL, pygame.Rect(cx - 200, 140, 400, 380), 20, 2, C_BORDER)

        # Logo animado
        snake_y = 210 + int(math.sin(tick * 0.06) * 6)
        draw_text(screen, "🐍", F_TITLE, C_HEAD, cx, snake_y)
        draw_text(screen, "CULEBRITA", F_TITLE, C_HEAD, cx, snake_y + 52)
        draw_text(screen, "ORION", F_BIG, C_ACCENT, cx, snake_y + 92)
        pygame.draw.line(screen, C_BORDER, (cx - 160, 285), (cx + 160, 285), 2)

        for b in [btn_play, btn_cfg, btn_quit]:
            b.draw(screen)

        draw_text(screen, "Flechas ↑↓←→ para mover  •  ESC pausa",
                  F_SMALL, C_GRAY, cx, H - 30)

        pygame.display.flip()
        clock.tick(60)


# ──────────────────────────────────────────────
#  PAUSA
# ──────────────────────────────────────────────
def pause_screen():
    W, H = CFG["width"], CFG["height"]
    cx   = W // 2
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))
    draw_rounded_rect(screen, C_PANEL, pygame.Rect(cx - 160, H // 2 - 90, 320, 180), 16, 2, C_BORDER)
    draw_text(screen, "⏸  PAUSA", F_BIG, C_YELLOW, cx, H // 2 - 50)
    draw_text(screen, "ESC  →  continuar", F_MED, C_GRAY, cx, H // 2 + 5)
    draw_text(screen, "Q  →  salir al menú", F_MED, C_GRAY, cx, H // 2 + 40)
    pygame.display.flip()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "continue"
                if event.key == pygame.K_q:
                    return "menu"
        clock.tick(30)


# ──────────────────────────────────────────────
#  PANTALLA DE GAME OVER
# ──────────────────────────────────────────────
def game_over_screen(score, hi_score):
    W, H = CFG["width"], CFG["height"]
    cx   = W // 2
    btn_again = Button(cx - 130, H // 2 + 60,  120, 46, "▶ Reiniciar", F_MED, C_BTN_ACT, (30, 160, 110))
    btn_menu  = Button(cx +  10, H // 2 + 60,  120, 46, "☰ Menú",      F_MED)

    running = True
    while running:
        mx, my = pygame.mouse.get_pos()
        btn_again.update((mx, my))
        btn_menu.update((mx, my))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if btn_again.clicked(event):
                play(SND_MENU, CFG["vol_music"])
                return "play"
            if btn_menu.clicked(event):
                play(SND_MENU, CFG["vol_music"])
                return "menu"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return "play"
                if event.key == pygame.K_q:
                    return "menu"

        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        draw_rounded_rect(screen, C_PANEL, pygame.Rect(cx - 200, H // 2 - 130, 400, 240), 16, 2, C_BORDER)
        draw_text(screen, "💀  GAME OVER", F_BIG, C_RED, cx, H // 2 - 95)
        pygame.draw.line(screen, C_BORDER, (cx - 160, H // 2 - 65), (cx + 160, H // 2 - 65), 1)
        draw_text(screen, f"Puntuación:   {score}", F_MED, C_WHITE, cx, H // 2 - 40)
        draw_text(screen, f"Récord:         {hi_score}", F_MED, C_YELLOW, cx, H // 2 - 5)
        draw_text(screen, "R reiniciar  •  Q menú", F_SMALL, C_GRAY, cx, H // 2 + 35)

        btn_again.draw(screen)
        btn_menu.draw(screen)
        pygame.display.flip()
        clock.tick(60)


# ──────────────────────────────────────────────
#  PARTIDA
# ──────────────────────────────────────────────
def run_game():
    W, H  = CFG["width"], CFG["height"]
    BLOCK = CFG["block"]
    SPEED = CFG["speed"]
    SENS  = CFG["sensitivity"]   # giros por frame permitidos

    # Área de juego (debajo del panel de puntaje)
    PLAY_TOP = MARGIN_TOP
    PLAY_W   = (W // BLOCK) * BLOCK
    PLAY_H   = ((H - PLAY_TOP) // BLOCK) * BLOCK

    # Posición inicial centrada
    sx = (PLAY_W // 2 // BLOCK) * BLOCK
    sy = (PLAY_H // 2 // BLOCK) * BLOCK + PLAY_TOP

    serpiente   = [[sx, sy]]
    longitud    = 1
    dx, dy      = BLOCK, 0   # empieza moviéndose a la derecha
    pending_dx  = dx
    pending_dy  = dy
    giros_frame = 0

    def new_food():
        while True:
            fx = random.randrange(0, PLAY_W // BLOCK) * BLOCK
            fy = random.randrange(0, PLAY_H // BLOCK) * BLOCK + PLAY_TOP
            if [fx, fy] not in serpiente:
                return fx, fy

    food_x, food_y = new_food()
    score   = 0
    hi_score = 0
    paused  = False
    food_anim = 0

    # Partículas de comer
    particles = []

    running = True
    while running:
        food_anim = (food_anim + 3) % 360
        giros_frame = 0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    result = pause_screen()
                    if result == "menu":
                        return "menu"

                # Control de dirección con sensibilidad
                k = event.key
                if giros_frame < SENS:
                    if k == pygame.K_LEFT  and dx == 0:
                        pending_dx, pending_dy = -BLOCK, 0; giros_frame += 1
                    elif k == pygame.K_RIGHT and dx == 0:
                        pending_dx, pending_dy =  BLOCK, 0; giros_frame += 1
                    elif k == pygame.K_UP   and dy == 0:
                        pending_dx, pending_dy = 0, -BLOCK; giros_frame += 1
                    elif k == pygame.K_DOWN and dy == 0:
                        pending_dx, pending_dy = 0,  BLOCK; giros_frame += 1

        # Aplicar dirección
        dx, dy = pending_dx, pending_dy

        # Nueva cabeza
        head = [serpiente[-1][0] + dx, serpiente[-1][1] + dy]

        # ── Colisión con paredes ──
        if (head[0] < 0 or head[0] >= PLAY_W or
                head[1] < PLAY_TOP or head[1] >= PLAY_TOP + PLAY_H):
            play(SND_DIE, CFG["vol_music"])
            hi_score = max(hi_score, score)
            # dibuja frame final
            pygame.display.flip()
            pygame.time.wait(300)
            result = game_over_screen(score, hi_score)
            return result

        # ── Colisión consigo misma ──
        if head in serpiente[1:]:
            play(SND_DIE, CFG["vol_music"])
            hi_score = max(hi_score, score)
            pygame.display.flip()
            pygame.time.wait(300)
            result = game_over_screen(score, hi_score)
            return result

        serpiente.append(head)
        if len(serpiente) > longitud:
            serpiente.pop(0)

        # ── Comer ──
        if head[0] == food_x and head[1] == food_y:
            longitud += 1
            score    += 10
            hi_score  = max(hi_score, score)
            play(SND_EAT, CFG["vol_music"])
            # Partículas
            for _ in range(8):
                angle = random.uniform(0, 2 * math.pi)
                spd   = random.uniform(2, 5)
                particles.append({
                    "x": food_x + BLOCK // 2,
                    "y": food_y + BLOCK // 2,
                    "vx": math.cos(angle) * spd,
                    "vy": math.sin(angle) * spd,
                    "life": 25,
                    "col": random.choice([C_FOOD, C_FOOD2, C_YELLOW]),
                })
            food_x, food_y = new_food()

        # ──────────── DIBUJO ────────────

        # Fondo cuadriculado
        screen.fill(C_BG)
        for gx in range(0, PLAY_W, BLOCK):
            pygame.draw.line(screen, (20, 35, 55), (gx, PLAY_TOP), (gx, PLAY_TOP + PLAY_H))
        for gy in range(PLAY_TOP, PLAY_TOP + PLAY_H + 1, BLOCK):
            pygame.draw.line(screen, (20, 35, 55), (0, gy), (PLAY_W, gy))

        # Borde del área de juego
        pygame.draw.rect(screen, C_BORDER, (0, PLAY_TOP, PLAY_W, PLAY_H), 2)

        # Panel superior
        pygame.draw.rect(screen, C_PANEL, (0, 0, W, MARGIN_TOP))
        pygame.draw.line(screen, C_BORDER, (0, MARGIN_TOP), (W, MARGIN_TOP), 2)
        draw_text(screen, f"🏆 {hi_score}", F_MED, C_YELLOW, 80, MARGIN_TOP // 2)
        draw_text(screen, "CULEBRITA", F_MED, C_ACCENT, W // 2, MARGIN_TOP // 2)
        draw_text(screen, f"⭐ {score}", F_MED, C_WHITE, W - 80, MARGIN_TOP // 2)

        # Comida (animada)
        pulse = int(math.sin(math.radians(food_anim)) * 2)
        inner = BLOCK - 4 + pulse
        fx_c  = food_x + BLOCK // 2
        fy_c  = food_y + BLOCK // 2
        pygame.draw.rect(screen, C_FOOD2,
                         (fx_c - inner // 2, fy_c - inner // 2, inner, inner),
                         border_radius=4)
        pygame.draw.rect(screen, C_FOOD,
                         (food_x + 2, food_y + 2, BLOCK - 4, BLOCK - 4),
                         border_radius=3)

        # Serpiente
        for i, seg in enumerate(serpiente):
            is_head = (i == len(serpiente) - 1)
            color   = C_HEAD if is_head else (C_BODY1 if i % 2 == 0 else C_BODY2)
            r = pygame.Rect(seg[0] + 1, seg[1] + 1, BLOCK - 2, BLOCK - 2)
            pygame.draw.rect(screen, color, r, border_radius=4 if is_head else 2)
            if is_head:
                # Ojos
                eye_off = 3
                ex1 = seg[0] + eye_off
                ex2 = seg[0] + BLOCK - eye_off - 3
                ey  = seg[1] + eye_off
                if dy != 0:  # moviendo vertical
                    ex1 = seg[0] + eye_off
                    ex2 = seg[0] + BLOCK - eye_off - 3
                    ey  = seg[1] + (eye_off if dy < 0 else BLOCK - eye_off - 3)
                pygame.draw.circle(screen, C_WHITE, (ex1, ey), 2)
                pygame.draw.circle(screen, C_WHITE, (ex2, ey), 2)

        # Partículas
        for p in particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["life"] -= 1
            alpha = p["life"] / 25
            r2 = int(3 * alpha) + 1
            pygame.draw.circle(screen, p["col"], (int(p["x"]), int(p["y"])), r2)
            if p["life"] <= 0:
                particles.remove(p)

        pygame.display.flip()
        clock.tick(SPEED)

    return "menu"


# ──────────────────────────────────────────────
#  BUCLE PRINCIPAL
# ──────────────────────────────────────────────
def main():
    state = "menu"
    while True:
        if state == "menu":
            state = main_menu()
        elif state == "play":
            state = run_game()
        else:
            state = "menu"

if __name__ == "__main__":
    main()
