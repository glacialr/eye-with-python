# If you use it in a video, please credit my GitHub profile (glacialr)
# Created by glacialr - all rights reserved, use for sale is prohibited

import math
import random
import sys
import pygame

pygame.init()
WIDTH, HEIGHT = 1020, 620
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(
    "Human eye in ASCII - Made by GLACIALR"
)
clock = pygame.time.Clock()

CELL_W, CELL_H = 6, 10
COLS = WIDTH // CELL_W
ROWS = HEIGHT // CELL_H

font = pygame.font.SysFont("consolas", 11, bold=True)
if not font:
  font = pygame.font.Font(None, 13)

hud_font = pygame.font.SysFont("consolas", 13, bold=False)
if not hud_font:
  hud_font = pygame.font.Font(None, 16)

intro_font = pygame.font.SysFont("consolas", 42, bold=True)
if not intro_font:
  intro_font = pygame.font.Font(None, 48)

# Character ramp
RAMP = " .:-=+*#%@qwertyuioplkjhgfdsazxcvbnm"

SKIN_LETTERS = "iltnhraesomw"

# Larger, centered eye, with space left for the skin and eyebrow
CX = COLS * 0.5
CY = ROWS * 0.57
EYE_HALF_W = COLS * 0.31
TOP_LID_H = ROWS * 0.24
BOT_LID_H = ROWS * 0.165
IRIS_R = min(EYE_HALF_W * 0.42, TOP_LID_H * 0.88)
PUPIL_BASE_R = IRIS_R * 0.38

# Eyebrow parameters
BROW_CY = CY - TOP_LID_H * 1.92
BROW_HALF_W = EYE_HALF_W * 1.12
BROW_ARCH_H = ROWS * 0.062
BROW_THICK = 3.1

look_x = 0.0
look_y = 0.0
pupil_scale = 1.0
prev_mx, prev_my = pygame.mouse.get_pos()

# Reaction when moving the cursor very quickly
surprise_boost = 0.0
fast_move_cooldown = 0.0

# Blink state: 1.0 = open, 0.0 = closed
blink = 1.0
blink_state = "idle"
blink_timer = random.randint(160, 300)

# Crying state while holding SPACE + gradual reaction
crying = False
cry_intensity = 0.0
tear_spawn_timer = 0
# Each tear: [col_float, row_float, vy_float, length_int, half_w_float, glint_phase_float]
tears = []

# Unobtrusive HUD (toggled with the H key)
show_hud = True

# 2-second intro featuring "Made by GLACIALR" + the eye gradually appearing
INTRO_DURATION = 2.0
REVEAL_DURATION = 1.4
intro_elapsed = 0.0
reveal_elapsed = 0.0
intro_done = False

# Graceful exit upon pressing ESC
QUIT_DURATION = 1.0
quitting = False
quit_elapsed = 0.0

char_cache = {}


def get_char(ch: str, color: tuple[int, int, int]) -> pygame.Surface:
  qcol = ((color[0] // 3) * 3, (color[1] // 3) * 3, (color[2] // 3) * 3)
  key = (ch, qcol)
  if key not in char_cache:
    char_cache[key] = font.render(ch, True, qcol)
  return char_cache[key]


def clamp(val: float, lo: float, hi: float) -> float:
  return max(lo, min(hi, val))


def lerp(a: float, b: float, t: float) -> float:
  return a + (b - a) * t


def smoothstep(edge0: float, edge1: float, x: float) -> float:
  if edge1 <= edge0:
    return 1.0
  t = clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0)
  return t * t * (3.0 - 2.0 * t)


def trigger_blink():
  global blink_state, blink_timer
  if blink_state == "idle":
    blink_state = "closing"
    blink_timer = random.randint(160, 320)
  elif blink_state == "opening":
    blink_state = "closing"


def spawn_tear():
  if random.random() < 0.65:
    t_pos = random.uniform(0.45, 0.92)
  else:
    t_pos = random.uniform(-0.35, 0.45)
  almond_t = max(0.0, 1.0 - t_pos * t_pos) ** 1.32
  start_c = CX + t_pos * EYE_HALF_W
  start_r = CY + BOT_LID_H * almond_t + 0.6
  vy = random.uniform(0.30, 0.54)
  length = random.randint(3, 5)
  half_w = random.uniform(1.15, 1.65)
  glint_phase = random.uniform(0.0, math.tau)
  tears.append([start_c, start_r, vy, length, half_w, glint_phase])


def draw_intro(dt: float):
  global intro_elapsed, intro_done
  intro_elapsed += dt
  progress = clamp(intro_elapsed / INTRO_DURATION, 0.0, 1.0)

  screen.fill((0, 0, 0))

  # Smooth fade-in at the beginning (first 0.35s) and fade-out at the end (last 0.35s)
  fade_in = clamp(intro_elapsed / 0.35, 0.0, 1.0)
  remaining = max(0.0, INTRO_DURATION - intro_elapsed)
  fade_out = clamp(remaining / 0.35, 0.0, 1.0)
  alpha = int(255 * min(fade_in, fade_out))

  # Progressive letter-reveal effect during the first second
  reveal_chars = int(
      clamp(
          (intro_elapsed / 0.9) * len("Made by GLACIALR"),
          1,
          len("Made by GLACIALR"),
      )
  )
  text_to_show = "Made by GLACIALR"[:reveal_chars]

  txt_surf = intro_font.render(text_to_show, True, (255, 255, 255))
  txt_surf.set_alpha(alpha)

  # We center the entire block using the actual width
  full_w, full_h = intro_font.size("Made by GLACIALR")
  start_x = (WIDTH - full_w) // 2
  start_y = (HEIGHT - full_h) // 2
  screen.blit(txt_surf, (start_x, start_y))

  if reveal_chars < len("Made by GLACIALR") or int(intro_elapsed * 7) % 2 == 0:
    cur_x = start_x + txt_surf.get_width() + 4
    cur_surf = intro_font.render("_", True, (255, 255, 255))
    cur_surf.set_alpha(alpha)
    screen.blit(cur_surf, (cur_x, start_y))

  if progress >= 1.0:
    intro_done = True


def draw_quit_overlay(dt: float):
  global quit_elapsed
  quit_elapsed += dt
  p = clamp(quit_elapsed / QUIT_DURATION, 0.0, 1.0)

  fade_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
  fade_alpha = int(clamp(smoothstep(0.0, 0.65, p) * 245, 0, 245))
  fade_surf.fill((0, 0, 0, fade_alpha))
  screen.blit(fade_surf, (0, 0))

  # Farewell text focusing on the middle-to-final section
  text_alpha = int(clamp(smoothstep(0.20, 0.55, p) * 255, 0, 255))
  if text_alpha > 0:
    txt_surf = intro_font.render("Made by GLACIALR", True, (255, 255, 255))
    txt_surf.set_alpha(text_alpha)
    full_w, full_h = intro_font.size("Made by GLACIALR")
    screen.blit(txt_surf, ((WIDTH - full_w) // 2, (HEIGHT - full_h) // 2))

  if p >= 1.0:
    pygame.quit()
    sys.exit()


def draw_hud(reveal_alpha_factor: float):
  if not show_hud or reveal_alpha_factor <= 0.02:
    return
  hud_text = (
      "Click: blink · Hold SPACE: cry · H: HUD · ESC: exit"
  )
  surf = hud_font.render(hud_text, True, (135, 135, 145))
  surf.set_alpha(int(175 * reveal_alpha_factor))
  screen.blit(surf, (16, HEIGHT - surf.get_height() - 12))


# Eyelashes anchored to the upper and lower eyelid
eyelashes = []
for i in range(30):
  t = -0.90 + (1.80 * i / 29.0)
  length = 3.0 + 2.7 * (1.0 - abs(t) * 0.6)
  tilt = t * 0.55 + (-0.20 if t < 0 else 0.25)
  eyelashes.append(("top", t, length, tilt))
for i in range(18):
  t = -0.80 + (1.60 * i / 17.0)
  length = 1.4 + 1.0 * (1.0 - abs(t) * 0.5)
  tilt = t * 0.40
  eyelashes.append(("bot", t, length, tilt))


while True:
  dt = clock.tick(60) / 1000.0

  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      pygame.quit()
      sys.exit()
    elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
      if not quitting:
        quitting = True
        quit_elapsed = 0.0
    elif quitting or not intro_done:
      continue
    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
      trigger_blink()
    elif event.type == pygame.KEYDOWN:
      if event.key == pygame.K_SPACE:
        crying = True
      elif event.key == pygame.K_h:
        show_hud = not show_hud
    elif event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
      if crying:
        crying = False
        trigger_blink()

  if not intro_done:
    draw_intro(dt)
    pygame.display.flip()
    continue

  # Gradual appearance progress of the eye (0.0 -> 1.0)
  if reveal_elapsed < REVEAL_DURATION:
    reveal_elapsed = min(REVEAL_DURATION, reveal_elapsed + dt)
  reveal_p = reveal_elapsed / REVEAL_DURATION
  face_reveal = smoothstep(0.0, 0.75, reveal_p)
  lid_reveal = smoothstep(0.18, 1.0, reveal_p)

  # Gradual intensity of crying (increases while holding SPACE, decreases upon release)
  if crying:
    cry_intensity = min(1.0, cry_intensity + dt * 0.85)
  else:
    cry_intensity = max(0.0, cry_intensity - dt * 0.45)

  # Reaction when moving the cursor very quickly
  mx, my = pygame.mouse.get_pos()
  speed = math.hypot(mx - prev_mx, my - prev_my)
  prev_mx, prev_my = mx, my

  if fast_move_cooldown > 0.0:
    fast_move_cooldown = max(0.0, fast_move_cooldown - dt)

  if not quitting and lid_reveal > 0.65 and speed > 42.0 and fast_move_cooldown <= 0.0:
    surprise_boost = min(0.16, surprise_boost + 0.14)
    fast_move_cooldown = 0.65
    # Sometimes a sudden movement triggers a quick micro-blink.
    if random.random() < 0.45 and blink_state == "idle":
      trigger_blink()

  surprise_boost = max(0.0, surprise_boost - dt * 0.42)

  # Rapid blinking when closing, and a somewhat gentler effect when opening (or closing upon exiting via ESC)
  if quitting:
    blink = max(0.0, blink - dt * 2.8)
  else:
    if blink_state == "idle":
      blink_timer -= 1
      if blink_timer <= 0:
        blink_state = "closing"
        blink_timer = random.randint(160, 320)
    elif blink_state == "closing":
      blink -= 0.28
      if blink <= 0.0:
        blink = 0.0
        blink_state = "opening"
    elif blink_state == "opening":
      blink += 0.19
      if blink >= 1.0:
        blink = 1.0
        blink_state = "idle"

  # Effective opening, combining flickering, gradual appearance, and surprise.
  eff_blink = clamp(blink * lid_reveal + surprise_boost * blink, 0.0, 1.12)

  # Generate tears while holding down the SPACE bar
  if crying and lid_reveal > 0.35 and not quitting:
    tear_spawn_timer -= 1
    if tear_spawn_timer <= 0:
      spawn_tear()
      tear_spawn_timer = random.randint(6, 12)

  # Update the position and sparkle of the active tears
  next_tears = []
  for tear in tears:
    tear[1] += tear[2]
    tear[0] += math.sin(tear[1] * 0.20) * 0.04
    tear[5] += dt * 7.5
    if tear[1] - tear[3] < ROWS + 2:
      next_tears.append(tear)
  tears = next_tears

  # Rapid cursor tracking and slight expansion during quick movement
  gx = mx / CELL_W
  gy = my / CELL_H

  nx_m = clamp((gx - CX) / max(COLS * 0.36, 1.0), -1.0, 1.0)
  ny_m = clamp((gy - CY) / max(ROWS * 0.36, 1.0), -1.0, 1.0)

  look_x += (nx_m * 18.0 - look_x) * 0.45
  look_y += (ny_m * 7.5 - look_y) * 0.45

  target_pupil = clamp(
      1.0 + speed * 0.0025 - surprise_boost * 0.45, 0.84, 1.16
  )
  pupil_scale += (target_pupil - pupil_scale) * 0.14

  # A subtle eyebrow gesture—depending on its height, it can signify surprise or weeping.
  cry_brow = -0.8 * cry_intensity
  surprise_brow = surprise_boost * 8.0
  brow_lift = clamp(-ny_m * 2.2 + cry_brow + surprise_brow, -1.5, 3.2)

  # Black background
  screen.fill((14, 11, 11))

  iris_cx = CX + look_x * 0.88
  iris_cy = CY + look_y * 0.88 * max(eff_blink, 0.22)
  pupil_r = PUPIL_BASE_R * pupil_scale

  # Primary reflection and soft secondary reflection
  hl1_x = iris_cx - IRIS_R * 0.34
  hl1_y = iris_cy - IRIS_R * 0.34 * max(eff_blink, 0.25)
  hl2_x = iris_cx + IRIS_R * 0.28
  hl2_y = iris_cy + IRIS_R * 0.25 * max(eff_blink, 0.25)

  aspect = CELL_W / CELL_H

  for r in range(ROWS):
    orb_dy = (r - CY) / (TOP_LID_H * 1.65)
    for c in range(COLS):
      dx_eye = (c - CX) / EYE_HALF_W
      nx_e = clamp(dx_eye, -1.0, 1.0)
      almond = max(0.0, 1.0 - nx_e * nx_e) ** 1.32

      y_bot = CY + BOT_LID_H * almond
      y_top_open = CY - TOP_LID_H * almond
      y_top = y_bot - (y_bot - y_top_open) * eff_blink

      in_eye_opening = (abs(dx_eye) <= 1.0) and (y_top <= r <= y_bot)

      # --- 1. SKIN FORMED BY LETTERS ON A BLACK BACKGROUND ---
      if not in_eye_opening:
        face_d = math.hypot(dx_eye / 1.75, orb_dy / 1.45)
        if face_d < 1.25:
          face_fade = clamp(1.0 - (face_d / 1.25) ** 1.6, 0.0, 1.0)
          orb_d = math.hypot(dx_eye / 1.35, orb_dy)
          orbit_shadow = math.exp(-(orb_d**2) * 1.4) * 0.30

          brow_bone_d = math.hypot(
              (c - CX) / (BROW_HALF_W * 1.05),
              (r - (CY - TOP_LID_H * 1.35)) / (TOP_LID_H * 0.55),
          )
          cheek_d = math.hypot(
              (c - (CX + EYE_HALF_W * 0.1)) / (EYE_HALF_W * 1.35),
              (r - (CY + BOT_LID_H * 2.15)) / (BOT_LID_H * 1.5),
          )
          nose_shadow_d = math.hypot(
              (c - (CX - EYE_HALF_W * 1.25)) / (EYE_HALF_W * 0.35),
              (r - (CY + BOT_LID_H * 0.3)) / (TOP_LID_H * 2.2),
          )

          highlight = (
              math.exp(-(brow_bone_d**2) * 1.8) * 0.18
              + math.exp(-(cheek_d**2) * 1.5) * 0.18
          )
          nose_shade = math.exp(-(nose_shadow_d**2) * 2.0) * 0.16

          skin_tone = clamp(
              (0.78 - orbit_shadow - nose_shade + highlight) * face_fade,
              0.0,
              1.0,
          ) * face_reveal

          if skin_tone > 0.08:
            l_idx = int(
                clamp(
                    skin_tone * (len(SKIN_LETTERS) - 1),
                    0,
                    len(SKIN_LETTERS) - 1,
                )
            )
            skin_ch = SKIN_LETTERS[l_idx]

            sr = int(clamp(238 * skin_tone, 48, 245))
            sg = int(clamp(200 * skin_tone, 38, 212))
            sb = int(clamp(178 * skin_tone, 34, 192))
            screen.blit(
                get_char(skin_ch, (sr, sg, sb)), (c * CELL_W, r * CELL_H)
            )

        # Upper eyelid crease (fine line)
        if abs(dx_eye) <= 0.95 and eff_blink > 0.25 and face_reveal > 0.25:
          y_crease = y_top_open - (3.6 + 1.5 * almond) * (
              0.55 + 0.45 * eff_blink
          )
          if abs(r - y_crease) < 0.65:
            screen.blit(
                get_char("i", (145, 108, 96)),
                (c * CELL_W, r * CELL_H),
            )

        # Soft eyecup/bottom crease with fine print
        if abs(dx_eye) <= 0.85 and face_reveal > 0.2:
          y_under = y_bot + 2.6 * almond
          if abs(r - y_under) < 0.55:
            screen.blit(
                get_char("l", (175, 138, 124)),
                (c * CELL_W, r * CELL_H),
            )

      # --- 2. DARK / BLACK, WELL-DEFINED EYEBROW ---
      bx_norm = (c - CX) / BROW_HALF_W
      if -1.05 <= bx_norm <= 1.05 and face_reveal > 0.05:
        arch = max(0.0, 1.0 - bx_norm * bx_norm) ** 0.78
        brow_y = BROW_CY - BROW_ARCH_H * arch - brow_lift * (0.4 + 0.6 * arch)
        taper = 1.0 - max(0.0, bx_norm) * 0.35
        thick = BROW_THICK * (0.45 + 0.75 * arch) * taper

        dist_b = abs(r - brow_y) / max(thick, 0.4)
        if dist_b <= 1.0:
          if bx_norm < -0.25 and dist_b < 0.75:
            b_ch = "n"
          elif bx_norm > 0.35 and dist_b < 0.75:
            b_ch = "r"
          else:
            b_ch = "m" if dist_b < 0.55 else "w"

          v = int(clamp((68 - 32 * (1.0 - dist_b)) * face_reveal, 18, 72))
          screen.blit(
              get_char(b_ch, (v, v - 3, v - 5)),
              (c * CELL_W, r * CELL_H),
          )

      # --- 3. INSIDE THE EYE ---
      if abs(dx_eye) > 1.06 or lid_reveal <= 0.01:
        continue

      # Upper and lower eyelid margin
      if abs(r - y_top) < 0.75 and abs(dx_eye) <= 1.0:
        screen.blit(get_char("=", (65, 52, 48)), (c * CELL_W, r * CELL_H))
        continue
      if abs(r - y_bot) < 0.65 and abs(dx_eye) <= 0.98 and eff_blink > 0.12:
        bot_col = (
            int(lerp(135, 155, cry_intensity)),
            int(lerp(108, 195, cry_intensity)),
            int(lerp(98, 240, cry_intensity)),
        )
        screen.blit(get_char("-", bot_col), (c * CELL_W, r * CELL_H))
        continue

      if not (y_top <= r <= y_bot):
        continue

      # Tear-shaped element only on the inner right edge
      if nx_e > 0.82 and abs(r - CY) < BOT_LID_H * 0.45 * eff_blink:
        tear_col = (
            int(lerp(165, 185, cry_intensity)),
            int(lerp(112, 165, cry_intensity)),
            int(lerp(108, 235, cry_intensity)),
        )
        screen.blit(get_char("+", tear_col), (c * CELL_W, r * CELL_H))
        continue

      dc = (c - iris_cx) * aspect
      dr = r - iris_cy
      dist_iris = math.hypot(dc, dr)

      # Moist reflections on the cornea
      d_hl1 = math.hypot((c - hl1_x) * aspect, r - hl1_y)
      if d_hl1 <= pupil_r * 0.42 and eff_blink > 0.2:
        screen.blit(get_char("@", (248, 244, 238)), (c * CELL_W, r * CELL_H))
        continue

      d_hl2 = math.hypot((c - hl2_x) * aspect, r - hl2_y)
      if d_hl2 <= pupil_r * 0.22 and eff_blink > 0.25:
        screen.blit(get_char("*", (215, 208, 200)), (c * CELL_W, r * CELL_H))
        continue

      if dist_iris <= pupil_r:
        ch = "#" if (r + c) % 4 == 0 else "@"
        screen.blit(get_char(ch, (18, 16, 20)), (c * CELL_W, r * CELL_H))
      elif dist_iris <= IRIS_R:
        norm_r = clamp(dist_iris / IRIS_R, 0.0, 1.0)
        ang = math.atan2(dr, dc)
        fibers = (
            0.55
            + 0.25 * math.sin(ang * 36.0 + dist_iris * 0.5)
            + 0.20 * math.cos(ang * 72.0 - dist_iris * 0.35)
        )
        collarette = math.exp(-(((norm_r - 0.44) / 0.10) ** 2)) * 0.25
        limbal = clamp((norm_r - 0.80) / 0.20, 0.0, 1.0) ** 1.5

        intensity = clamp(
            (fibers + collarette) * (1.0 - 0.65 * limbal), 0.15, 1.35
        )
        idx = int(
            clamp((1.0 - intensity * 0.65) * (len(RAMP) - 1), 1, len(RAMP) - 1)
        )
        ch = RAMP[idx]

        # Iris en azul claro
        col = (
            int(clamp(75 * intensity + 35 * (1.0 - norm_r), 35, 175)),
            int(clamp(165 * intensity + 45 * (1.0 - norm_r), 65, 235)),
            int(clamp(235 * intensity + 20 * (1.0 - norm_r), 95, 255)),
        )
        screen.blit(get_char(ch, col), (c * CELL_W, r * CELL_H))
      else:
        sphere_d = math.hypot(
            (c - (CX + look_x * 0.25)) / max(EYE_HALF_W, 1.0),
            (r - (CY + look_y * 0.25)) / max(TOP_LID_H, 1.0),
        )
        lid_shade = math.exp(-max(0.0, r - y_top) / 2.2) * 0.35
        vein_wave = abs(math.sin(r * 0.75 + c * 0.12))
        has_vein = (
            abs(nx_e) > 0.38
            and vein_wave < (0.055 + 0.045 * cry_intensity)
            and eff_blink > 0.25
        )

        light = clamp(1.05 - sphere_d * 0.52 - lid_shade, 0.22, 1.05)
        idx = int(
            clamp((1.0 - light) * (len(RAMP) - 2), 1, len(RAMP) - 2)
        )
        ch = RAMP[idx]

        if has_vein:
          col = (
              int(clamp((175 + 45 * cry_intensity) * light, 35, 235)),
              int(clamp((85 - 20 * cry_intensity) * light, 18, 120)),
              int(clamp((82 - 20 * cry_intensity) * light, 18, 115)),
          )
          ch = "~" if idx < 6 else ch
        else:
          base_v = int(205 * light)
          redden = 0.22 * cry_intensity * (1.0 - clamp(sphere_d * 0.7, 0.0, 1.0))
          col = (
              int(clamp(base_v * (0.90 + redden), 30, 240)),
              int(clamp(base_v * (0.96 - redden * 0.45), 32, 235)),
              int(clamp(base_v * (1.03 - redden * 0.35), 35, 250)),
          )

        screen.blit(get_char(ch, col), (c * CELL_W, r * CELL_H))

  # --- 4. UPPER AND LOWER EYELASHES ---
  if lid_reveal > 0.05:
    for kind, t, length, tilt in eyelashes:
      nx_l = clamp(t, -1.0, 1.0)
      almond_l = max(0.0, 1.0 - nx_l * nx_l) ** 1.32
      y_bot_l = CY + BOT_LID_H * almond_l
      y_top_open_l = CY - TOP_LID_H * almond_l
      y_top_l = y_bot_l - (y_bot_l - y_top_open_l) * eff_blink

      base_c = CX + nx_l * EYE_HALF_W
      if kind == "top":
        base_r = y_top_l
        dir_r = -1.0
        eff_len = length * (0.45 + 0.55 * eff_blink)
      else:
        base_r = y_bot_l
        dir_r = 1.0
        eff_len = length * max(0.25, eff_blink)

      steps = max(2, int(eff_len * 1.4))
      for s in range(1, steps + 1):
        frac = s / steps
        lc = base_c + tilt * eff_len * frac
        lr = base_r + dir_r * eff_len * frac
        ic, ir = int(round(lc)), int(round(lr))
        if 0 <= ic < COLS and 0 <= ir < ROWS:
          lch = "/" if tilt < -0.15 else ("\\" if tilt > 0.15 else "|")
          fade = (1.0 - frac * 0.4) * lid_reveal
          lcol = (int(65 * fade), int(52 * fade), int(48 * fade))
          screen.blit(get_char(lch, lcol), (ic * CELL_W, ir * CELL_H))

  # --- 5. TEARDROPS WITH MICRO-SPARKLES WHILE MAINTAINING SPACING ---
  for tc, tr, _, tlen, thalf_w, glint_phase in tears:
    glinting = math.sin(glint_phase) > 0.82
    for seg in range(tlen):
      ir = int(round(tr - seg))
      if not (0 <= ir < ROWS):
        continue
      seg_factor = 1.0 - (seg / max(tlen, 1)) * 0.45
      eff_hw = max(0.8, thalf_w * seg_factor)
      c_min = int(math.floor(tc - eff_hw))
      c_max = int(math.ceil(tc + eff_hw))

      for ic in range(c_min, c_max + 1):
        if not (0 <= ic < COLS):
          continue
        lat_dist = abs(ic - tc) / max(eff_hw, 0.5)
        if lat_dist > 1.05:
          continue

        if seg == 0 and lat_dist < 0.45:
          tch = "*" if glinting else "@"
        elif lat_dist < 0.55:
          tch = "o" if seg < 2 else "m"
        elif lat_dist < 0.85:
          tch = "i" if seg < tlen - 1 else "l"
        else:
          tch = "i"

        fade = (1.0 - (seg / max(tlen, 1)) * 0.45) * (1.0 - lat_dist * 0.25)
        if seg == 0 and glinting and lat_dist < 0.55:
          tcol = (235, 250, 255)
        else:
          tcol = (
              int(clamp(135 * fade, 45, 215)),
              int(clamp(210 * fade, 80, 252)),
              int(clamp(250 * fade, 100, 255)),
          )
        screen.blit(get_char(tch, tcol), (ic * CELL_W, ir * CELL_H))

  draw_hud(lid_reveal)

  if quitting:
    draw_quit_overlay(dt)

  pygame.display.flip()

# If you use it in a video, please credit my GitHub profile (glacialr)
# Created by glacialr - all rights reserved, use for sale is prohibited
