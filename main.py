import ctypes
import io
import json
import math
import os
import random
import struct
import sys
import time
import wave
import pygame

IS_ANDROID = sys.platform == "android"

if sys.platform == "win32":
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

pygame.init()
try:
    pygame.mixer.init(44100, -16, 2, 2048)
except pygame.error:
    pass


def get_app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


BASE_DIR = get_app_dir()
SETTINGS_PATH = os.path.join(BASE_DIR, "settings.json")

# Палитра в стиле GTA San Andreas
BLACK = (10, 12, 18)
ROAD = (42, 44, 50)
HIGHWAY_ROAD = (52, 55, 62)
SIDEWALK = (176, 168, 152)
CROSSWALK = (225, 225, 220)
YELLOW_LINE = (224, 178, 56)
WHITE = (255, 255, 255)
RED = (225, 52, 68)
NEON_PINK = (235, 75, 145)
NEON_CYAN = (68, 196, 225)
SA_TEAL = (88, 178, 168)
SA_DARK = (24, 28, 34)
SUNSET_ORANGE = (225, 118, 58)
HEADLIGHT = (255, 246, 205)
PLAYER_CAR_COLOR = (210, 52, 68)
POLICE_COLOR = (238, 240, 245)
POLICE_STRIPE = (34, 96, 178)
ARMY_GREEN = (78, 96, 66)
ARMY_DARK = (46, 58, 40)
GREEN_GRASS = (76, 112, 62)
GRASS_DARK = (58, 88, 48)
SAND_COLOR = (198, 176, 132)
SAND_DARK = (172, 150, 108)
TREE_DARK = (42, 74, 38)
TREE_LIGHT = (74, 116, 58)
GOLD = (228, 184, 68)
GUN_STEEL = (155, 162, 174)

SA_ROOF_GREY = (118, 122, 128)
SA_ROOF_GREY_DARK = (86, 90, 96)
SA_ROOF_GREY_LIGHT = (144, 148, 154)

SA_ROOF_BEIGE = (194, 178, 150)
SA_ROOF_BEIGE_DARK = (158, 142, 116)
SA_ROOF_BEIGE_LIGHT = (214, 200, 174)

SA_ROOF_TERRA = (154, 96, 74)
SA_ROOF_TERRA_DARK = (118, 70, 52)
SA_ROOF_TERRA_LIGHT = (178, 116, 92)

SA_ROOF_CHARCOAL = (64, 68, 76)
SA_ROOF_CHARCOAL_DARK = (44, 48, 54)
SA_ROOF_CHARCOAL_LIGHT = (86, 92, 102)

WEAPONS = [
    {"id": "fists", "name": "КУЛАКИ", "price": 0, "damage": 35, "cooldown": 0.30, "pellets": 1, "spread": 0.0, "speed": 0.0, "auto": False},
    {"id": "pistol", "name": "ПИСТОЛЕТ", "price": 150, "damage": 35, "cooldown": 0.20, "pellets": 1, "spread": 0.03, "speed": 1150.0, "auto": False},
    {"id": "shotgun", "name": "ДРОБОВИК", "price": 450, "damage": 22, "cooldown": 0.56, "pellets": 6, "spread": 0.24, "speed": 980.0, "auto": False},
    {"id": "rifle", "name": "КАРАБИН", "price": 800, "damage": 24, "cooldown": 0.10, "pellets": 1, "spread": 0.07, "speed": 1300.0, "auto": True},
]

# Настройки ПК + сенсорное управление включено по умолчанию
DEFAULT_SETTINGS = {
    "sfx_volume": 0.7,
    "density_mode": "LOW" if IS_ANDROID else "NORMAL",
    "show_hud_extras": True,
    "touch_controls": True,
    "display_mode": "FULLSCREEN" if IS_ANDROID else "WINDOWED",
    "view_scale": "AUTO",
}


def load_settings():
    data = dict(DEFAULT_SETTINGS)
    if os.path.exists(SETTINGS_PATH):
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                data.update(loaded)
        except Exception:
            pass
    return data


def save_settings():
    try:
        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(settings, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


settings = load_settings()


def get_desktop_size():
    info = pygame.display.Info()
    return (
        info.current_w if info.current_w and info.current_w > 0 else 1280,
        info.current_h if info.current_h and info.current_h > 0 else 720,
    )


def get_effective_ui_scale(w, h):
    opt = settings.get("view_scale", "AUTO")
    if opt == "AUTO":
        return max(0.75, min(1.35, h / 820.0))
    try:
        return max(0.65, min(1.75, float(opt.rstrip("%")) / 100.0))
    except Exception:
        return 1.0


def rebuild_fonts(w, h):
    global font, font_big, font_med, font_small, font_touch, ui_scale
    ui_scale = get_effective_ui_scale(w, h)
    font = pygame.font.SysFont("Arial", max(18, int(round(26 * ui_scale))), bold=True)
    font_big = pygame.font.SysFont("Arial", max(38, int(round(72 * ui_scale))), bold=True, italic=True)
    font_med = pygame.font.SysFont("Arial", max(20, int(round(34 * ui_scale))), bold=True, italic=True)
    font_small = pygame.font.SysFont("Arial", max(14, int(round(20 * ui_scale))), bold=True)
    font_touch = pygame.font.SysFont("Arial", max(12, int(round(16 * max(0.85, ui_scale)))), bold=True)


def apply_display_settings():
    global WIDTH, HEIGHT, screen
    desk_w, desk_h = get_desktop_size()
    if settings.get("display_mode") == "FULLSCREEN" or IS_ANDROID:
        w, h = desk_w, desk_h
        flags = pygame.FULLSCREEN
    else:
        w = min(1366, max(800, desk_w - 40))
        h = min(780, max(540, desk_h - 80))
        flags = 0
    WIDTH, HEIGHT = int(w), int(h)
    screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
    rebuild_fonts(WIDTH, HEIGHT)


apply_display_settings()
pygame.display.set_caption("GTA San Andreas 2D — Districts & Houses")
clock = pygame.time.Clock()


# --- РАЙОНЫ, СЕТКА И ДОМА В СТИЛЕ GTA SAN ANDREAS ---
grid_size = 76
ROAD_PERIOD = 8
CHUNK_TILES = 4
CHUNK_PX = grid_size * CHUNK_TILES


def get_district_info(x, y):
    if x < 0 and y >= 0:
        return "GROVE & SANTA MARIA", GREEN_GRASS, "grove"
    if x < 0 and y < 0:
        return "LOS SANTOS DOWNTOWN", SA_ROOF_GREY_LIGHT, "downtown"
    if x >= 0 and y < 0:
        return "EAST LOS SANTOS", SA_ROOF_TERRA_LIGHT, "east_ls"
    return "RED COUNTY & HILLS", SAND_COLOR, "country"


def is_road_col(gx):
    return (gx % ROAD_PERIOD) in (0, 1)


def is_road_row(gy):
    return (gy % ROAD_PERIOD) in (0, 1)


def is_sidewalk_col(gx):
    return (gx % ROAD_PERIOD) in (2, 7)


def is_sidewalk_row(gy):
    return (gy % ROAD_PERIOD) in (2, 7)


def _block_origin(gx, gy):
    bx = (gx // ROAD_PERIOD) * ROAD_PERIOD + (3 if ((gx % ROAD_PERIOD) >= 3) else -5)
    by = (gy // ROAD_PERIOD) * ROAD_PERIOD + (3 if ((gy % ROAD_PERIOD) >= 3) else -5)
    return bx, by


def _get_block_houses(bx, by):
    seed = abs(bx * 73856093 ^ by * 19349663) % 100000
    rng = random.Random(seed)
    bw = grid_size * 4
    bh = grid_size * 4

    if rng.random() < 0.14:
        return {
            "kind": "park",
            "houses": [],
            "trees": [
                (rng.randint(48, bw - 48), rng.randint(48, bh - 48), rng.uniform(0.85, 1.15))
                for _ in range(rng.randint(3, 5))
            ],
        }

    houses = []
    if rng.random() < 0.55:
        split_y = rng.randint(116, bh - 116)
        if rng.random() < 0.45:
            w1 = rng.randint(120, bw - 120)
            houses.append((8, 8, w1 - 12, split_y - 14, rng.randint(0, 5)))
            houses.append((8 + w1, 8, bw - w1 - 16, split_y - 14, rng.randint(0, 5)))
        else:
            houses.append((10, 8, bw - 20, split_y - 14, rng.randint(0, 5)))

        rem_h = bh - split_y - 14
        if rem_h > 70:
            if rng.random() < 0.5:
                w2 = rng.randint(110, bw - 110)
                houses.append((8, split_y + 6, w2 - 12, rem_h, rng.randint(0, 5)))
                houses.append((8 + w2, split_y + 6, bw - w2 - 16, rem_h, rng.randint(0, 5)))
            else:
                houses.append((10, split_y + 6, bw - 20, rem_h, rng.randint(0, 5)))
    else:
        split_x = rng.randint(116, bw - 116)
        houses.append((8, 10, split_x - 14, bh - 20, rng.randint(0, 5)))
        if rng.random() < 0.5:
            h2 = rng.randint(105, bh - 105)
            houses.append((split_x + 6, 8, bw - split_x - 14, h2 - 12, rng.randint(0, 5)))
            houses.append((split_x + 6, 8 + h2, bw - split_x - 14, bh - h2 - 16, rng.randint(0, 5)))
        else:
            houses.append((split_x + 6, 10, bw - split_x - 14, bh - 20, rng.randint(0, 5)))

    trees = []
    if rng.random() < 0.65:
        trees.append((rng.randint(32, bw - 32), rng.randint(32, bh - 32), rng.uniform(0.75, 1.0)))

    return {"kind": "houses", "houses": houses, "trees": trees}


def get_tile(gx, gy):
    if is_road_col(gx) or is_road_row(gy):
        return 0
    if is_sidewalk_col(gx) or is_sidewalk_row(gy):
        return 2

    bx, by = _block_origin(gx, gy)
    info = _get_block_houses(bx, by)
    if info["kind"] == "park":
        return 3

    tx_center = (gx - bx) * grid_size + grid_size * 0.5
    ty_center = (gy - by) * grid_size + grid_size * 0.5
    for hx, hy, hw, hh, _ in info["houses"]:
        if hx - 4 <= tx_center <= hx + hw + 4 and hy - 4 <= ty_center <= hy + hh + 4:
            return 1
    return 3


def _snap_to_sidewalk_or_road(tx, ty):
    gx = int(round(tx / grid_size))
    gy = int(round(ty / grid_size))
    if get_tile(gx, gy) == 1:
        for ox, oy in ((0, -2), (0, 2), (-2, 0), (2, 0), (-2, -2), (2, 2)):
            if get_tile(gx + ox, gy + oy) != 1:
                return (gx + ox) * grid_size + grid_size * 0.5, (gy + oy) * grid_size + grid_size * 0.5
    return tx, ty


VENUES = [
    {"id": "gun_1", "kind": "gun", "name": "AMMU-NATION", "sub": "Оружие и броня", "color": RED, "x": -304.0, "y": -228.0},
    {"id": "car_1", "kind": "car", "name": "OTTO'S AUTOS", "sub": "Спорткары и танк", "color": NEON_CYAN, "x": 304.0, "y": -228.0},
    {"id": "gar_1", "kind": "garage", "name": "PAY 'N' SPRAY", "sub": "Ремонт, цвет и нитро", "color": SUNSET_ORANGE, "x": -304.0, "y": 304.0},
    {"id": "cas_1", "kind": "casino", "name": "CALIGULA'S", "sub": "Ставка $100 (шанс x2.5)", "color": GOLD, "x": 304.0, "y": 304.0},
    {"id": "gun_2", "kind": "gun", "name": "EAST ARMS", "sub": "Оружие и броня", "color": RED, "x": 912.0, "y": 608.0},
    {"id": "car_2", "kind": "car", "name": "DOWNTOWN MOTORS", "sub": "Спорткары и танк", "color": NEON_CYAN, "x": -912.0, "y": -608.0},
]

for v in VENUES:
    v["x"], v["y"] = _snap_to_sidewalk_or_road(v["x"], v["y"])


# --- СОСТОЯНИЕ ИГРЫ И РОЗЫСКА ---
camera_x, camera_y = 0.0, 0.0
cam_look_x, cam_look_y = 0.0, 0.0
player_x, player_y = 0.0, 0.0
player_angle = 0.0
in_car = True
current_car = None
owned_weapons = {0: True, 1: True, 2: False, 3: False}
current_weapon_idx = 1
big_map_open = False
shop_modal_open = False
active_venue = None
shop_selected_idx = 0
pause_selected_idx = 0

money = 600
wanted_points = 0.0
stars = 0
cooldown_timer = 0.0
health = 100.0
armor = 50.0
nitro = 100.0
game_over = False
busted = False
invuln_timer = 0.0
muzzle_flash = 0.0
traffic_cycle_timer = 0.0
smooth_fps = 60.0
hud_banner_text = ""
hud_banner_timer = 0.0

bullets = []
cars = []
pedestrians = []


def trigger_banner(text, duration=2.2):
    global hud_banner_text, hud_banner_timer
    hud_banner_text = text
    hud_banner_timer = duration


def add_wanted(pts):
    global wanted_points, stars, cooldown_timer
    wanted_points = min(500.0, wanted_points + pts)
    stars = max(1 if wanted_points > 0 else 0, min(5, int(math.ceil(wanted_points / 100.0))))
    cooldown_timer = 2.5


def update_wanted_cooldown(dt):
    global wanted_points, stars, cooldown_timer
    if wanted_points <= 0.0:
        wanted_points = 0.0
        stars = 0
        cooldown_timer = 0.0
        return
    if cooldown_timer > 0.0:
        cooldown_timer = max(0.0, cooldown_timer - dt)
    else:
        wanted_points = max(0.0, wanted_points - 35.0 * dt)
        stars = max(1 if wanted_points > 0 else 0, min(5, int(math.ceil(wanted_points / 100.0))))


def draw_wanted_stars(x, y):
    star_size = max(10, int(round(13 * ui_scale)))
    gap = star_size + 6
    for i in range(5):
        cx = x + i * gap + star_size
        cy = y + star_size
        filled = i < stars
        pts = []
        for k in range(10):
            ang = -math.pi * 0.5 + k * (math.pi / 5.0)
            rad = star_size if (k % 2 == 0) else star_size * 0.45
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
        if filled:
            pygame.draw.polygon(screen, GOLD, pts)
            pygame.draw.polygon(screen, (220, 130, 35), pts, width=2)
        else:
            pygame.draw.polygon(screen, (72, 78, 92), pts, width=2)


def is_crosswalk_tile(gx, gy):
    if is_road_col(gx) and not is_road_row(gy):
        return (gy % ROAD_PERIOD) in (2, 7)
    if is_road_row(gy) and not is_road_col(gx):
        return (gx % ROAD_PERIOD) in (2, 7)
    return False


def check_collision(x, y, radius=20):
    gx, gy = int(x // grid_size), int(y // grid_size)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            if get_tile(gx + dx, gy + dy) == 1:
                rect = pygame.Rect((gx + dx) * grid_size, (gy + dy) * grid_size, grid_size, grid_size)
                if math.hypot(rect.centerx - x, rect.centery - y) < radius + (grid_size / 2) - 5:
                    return True
    return False


def point_in_car_obb(px, py, car, pad=9.0):
    """Точная проверка столкновения точки (пешехода/игрока) с повернутым кузовом машины."""
    rad = math.radians(car.angle)
    fwd_x, fwd_y = math.sin(rad), -math.cos(rad)
    right_x, right_y = math.cos(rad), math.sin(rad)
    dx, dy = px - car.x, py - car.y
    local_fwd = dx * fwd_x + dy * fwd_y
    local_right = dx * right_x + dy * right_y
    half_l = 26.0 + pad
    half_w = 15.0 + pad
    return abs(local_fwd) < half_l and abs(local_right) < half_w


def resolve_player_car_pushout(px, py, pad=10.0):
    """Не даёт игроку проходить сквозь машины и выталкивает из кузова при наезде."""
    x, y = px, py
    for c in cars:
        if c.state == "exploded":
            continue
        rad = math.radians(c.angle)
        fwd_x, fwd_y = math.sin(rad), -math.cos(rad)
        right_x, right_y = math.cos(rad), math.sin(rad)
        dx, dy = x - c.x, y - c.y
        lf = dx * fwd_x + dy * fwd_y
        lr = dx * right_x + dy * right_y
        half_l = 26.0 + pad
        half_w = 15.0 + pad
        if abs(lf) < half_l and abs(lr) < half_w:
            pen_f = half_l - abs(lf)
            pen_r = half_w - abs(lr)
            if pen_r <= pen_f:
                sign = 1.0 if lr >= 0 else -1.0
                x += right_x * (pen_r + 0.5) * sign
                y += right_y * (pen_r + 0.5) * sign
            else:
                sign = 1.0 if lf >= 0 else -1.0
                x += fwd_x * (pen_f + 0.5) * sign
                y += fwd_y * (pen_f + 0.5) * sign
    return x, y


def check_car_collision_for_ped(x, y, ped_radius=10.0):
    for c in cars:
        if c.state != "exploded" and point_in_car_obb(x, y, c, pad=ped_radius):
            return c
    return None


def car_on_road_only(x, y, angle_deg, margin=3.0):
    rad = math.radians(angle_deg)
    fwd_x, fwd_y = math.sin(rad), -math.cos(rad)
    right_x, right_y = math.cos(rad), math.sin(rad)
    half_l, half_w = 24.0 + margin, 14.0 + margin
    pts = [
        (x + fwd_x * half_l + right_x * half_w, y + fwd_y * half_l + right_y * half_w),
        (x + fwd_x * half_l - right_x * half_w, y + fwd_y * half_l - right_y * half_w),
        (x - fwd_x * half_l + right_x * half_w, y - fwd_y * half_l + right_y * half_w),
        (x - fwd_x * half_l - right_x * half_w, y - fwd_y * half_l - right_y * half_w),
        (x, y),
    ]
    for px, py in pts:
        if get_tile(int(math.floor(px / grid_size)), int(math.floor(py / grid_size))) != 0:
            return False
    return True


def is_sidewalk(x, y, radius=7):
    if check_collision(x, y, radius):
        return False
    for deg in range(0, 360, 90):
        rad = math.radians(deg)
        if get_tile(int((x + math.cos(rad) * radius) // grid_size), int((y + math.sin(rad) * radius) // grid_size)) == 2:
            return True
    return get_tile(int(x // grid_size), int(y // grid_size)) == 2


def is_road_or_sidewalk(x, y, radius=16):
    if check_collision(x, y, radius):
        return False
    pts = [(x, y)] + [
        (x + math.cos(math.radians(deg)) * radius, y + math.sin(math.radians(deg)) * radius)
        for deg in range(0, 360, 45)
    ]
    for px, py in pts:
        if get_tile(int(px // grid_size), int(py // grid_size)) not in (0, 2, 3, 4):
            return False
    return True


def find_safe_spawn(start_x=0.0, start_y=0.0, radius=18, max_steps=80):
    if is_road_or_sidewalk(start_x, start_y, radius) and check_car_collision_for_ped(start_x, start_y, 11.0) is None:
        return float(start_x), float(start_y)
    for step in range(1, max_steps + 1):
        dist = step * 14.0
        for deg in range(0, 360, 20):
            rad = math.radians(deg)
            tx = start_x + math.cos(rad) * dist
            ty = start_y + math.sin(rad) * dist
            if is_road_or_sidewalk(tx, ty, radius) and check_car_collision_for_ped(tx, ty, 11.0) is None:
                return float(tx), float(ty)
    return float(start_x), float(start_y)


def find_road_car_spawn(center_x, center_y, min_dist=0.0, max_tries=130):
    for _ in range(max_tries):
        gx = int(center_x // grid_size) + random.randint(-15, 15)
        gy = int(center_y // grid_size) + random.randint(-13, 13)
        if is_road_col(gx) and not is_road_row(gy):
            ang = 0.0 if (gx % ROAD_PERIOD) == 0 else 180.0
            sx = gx * grid_size + grid_size * 0.5
            sy = gy * grid_size + grid_size * 0.5
            if math.hypot(sx - center_x, sy - center_y) >= min_dist and car_on_road_only(sx, sy, ang, margin=4.0):
                if not any(math.hypot(c.x - sx, c.y - sy) < 62.0 for c in cars):
                    return sx, sy, ang
        elif is_road_row(gy) and not is_road_col(gx):
            ang = 90.0 if (gy % ROAD_PERIOD) == 0 else 270.0
            sx = gx * grid_size + grid_size * 0.5
            sy = gy * grid_size + grid_size * 0.5
            if math.hypot(sx - center_x, sy - center_y) >= min_dist and car_on_road_only(sx, sy, ang, margin=4.0):
                if not any(math.hypot(c.x - sx, c.y - sy) < 62.0 for c in cars):
                    return sx, sy, ang
    return None


def get_nearest_venue(max_dist=88.0):
    best = None
    best_d = max_dist
    for v in VENUES:
        d = math.hypot(player_x - v["x"], player_y - v["y"])
        if d <= best_d:
            best_d = d
            best = v
    return best


def get_shop_items(venue):
    if venue is None:
        return []
    kind = venue["kind"]
    if kind == "gun":
        return [
            {"id": "w_pistol", "title": "Пистолет", "cost": 150, "desc": "Базовый пистолет"},
            {"id": "w_shotgun", "title": "Дробовик", "cost": 450, "desc": "6 картечин в упор"},
            {"id": "w_rifle", "title": "Карабин", "cost": 800, "desc": "Автоматический огонь"},
            {"id": "armor_100", "title": "Бронежилет 100%", "cost": 200, "desc": "Полная броня"},
            {"id": "med_100", "title": "Аптечка HP 100%", "cost": 120, "desc": "Восстановить здоровье"},
        ]
    if kind == "car":
        return [
            {"id": "buy_pink", "title": "Turismo Red", "cost": 500, "desc": "Быстрый спорткар"},
            {"id": "buy_cyan", "title": "Elegy Cyan", "cost": 750, "desc": "Дрифт и скорость"},
            {"id": "buy_gold", "title": "Windsor Gold", "cost": 1100, "desc": "Премиум-купе"},
            {"id": "buy_tank", "title": "Rhino Tank", "cost": 2500, "desc": "Пушка + броня 650"},
        ]
    if kind == "garage":
        return [
            {"id": "fix_car", "title": "Ремонт авто", "cost": 120, "desc": "Починить текущую машину"},
            {"id": "paint_car", "title": "Перекрасить авто", "cost": 90, "desc": "Новый цвет кузова"},
            {"id": "full_nitro", "title": "Заправить нитро", "cost": 80, "desc": "Нитро 100%"},
        ]
    if kind == "casino":
        return [
            {"id": "bet_100", "title": "Рулетка: ставка $100", "cost": 100, "desc": "50% шанс выиграть $250"},
            {"id": "bet_300", "title": "VIP-слот: ставка $300", "cost": 300, "desc": "40% шанс выиграть $800"},
        ]
    return []


def apply_shop_purchase(venue, item):
    global money, armor, health, nitro, current_car, in_car, player_x, player_y, current_weapon_idx
    cost = item["cost"]
    if money < cost:
        trigger_banner("НЕДОСТАТОЧНО ДЕНЕГ!", 1.5)
        return
    iid = item["id"]
    if iid == "w_pistol":
        money -= cost
        owned_weapons[1] = True
        current_weapon_idx = 1
        trigger_banner("КУПЛЕН ПИСТОЛЕТ", 1.5)
    elif iid == "w_shotgun":
        money -= cost
        owned_weapons[2] = True
        current_weapon_idx = 2
        trigger_banner("КУПЛЕН ДРОБОВИК", 1.5)
    elif iid == "w_rifle":
        money -= cost
        owned_weapons[3] = True
        current_weapon_idx = 3
        trigger_banner("КУПЛЕН КАРАБИН", 1.5)
    elif iid == "armor_100":
        money -= cost
        armor = 100.0
        trigger_banner("БРОНЯ ПОПОЛНЕНА", 1.4)
    elif iid == "med_100":
        money -= cost
        health = 100.0
        trigger_banner("ЗДОРОВЬЕ ВОССТАНОВЛЕНО", 1.4)
    elif iid.startswith("buy_"):
        money -= cost
        tx, ty = find_safe_spawn(venue["x"] + 58.0, venue["y"] + 45.0, Car.RADIUS)
        if in_car and current_car is not None:
            current_car.is_player = False
            current_car.stop_completely()
        if iid == "buy_tank":
            veh = Car(tx, ty, ARMY_GREEN, is_police=True, is_player=True, is_tank=True, angle=0.0)
        else:
            col = PLAYER_CAR_COLOR if iid == "buy_pink" else (NEON_CYAN if iid == "buy_cyan" else GOLD)
            veh = Car(tx, ty, col, is_player=True, angle=0.0)
        cars.append(veh)
        current_car = veh
        in_car = True
        player_x, player_y = veh.x, veh.y
        trigger_banner(f"КУПЛЕНО: {item['title']}", 1.8)
    elif iid == "fix_car":
        if current_car is None:
            trigger_banner("СНАЧАЛА СЯДЬТЕ В АВТО", 1.5)
            return
        money -= cost
        current_car.health = 650.0 if current_car.is_tank else 240.0
        current_car.state = "driving" if current_car.is_player else "parked"
        trigger_banner("АВТО ОТРЕМОНТИРОВАНО", 1.4)
    elif iid == "paint_car":
        if current_car is None:
            trigger_banner("СНАЧАЛА СЯДЬТЕ В АВТО", 1.5)
            return
        money -= cost
        current_car.color = random.choice([PLAYER_CAR_COLOR, NEON_CYAN, GOLD, SUNSET_ORANGE, POLICE_STRIPE])
        trigger_banner("КУЗОВ ПЕРЕКРАШЕН", 1.4)
    elif iid == "full_nitro":
        money -= cost
        nitro = 100.0
        trigger_banner("НИТРО ЗАПРАВЛЕНО", 1.4)
    elif iid == "bet_100":
        money -= cost
        if random.random() < 0.50:
            money += 250
            trigger_banner("ВЫИГРЫШ +$250!", 1.8)
        else:
            trigger_banner("СТАВКА $100 ПРОИГРАНА", 1.5)
    elif iid == "bet_300":
        money -= cost
        if random.random() < 0.40:
            money += 800
            trigger_banner("ДЖЕКПОТ +$800!", 1.8)
        else:
            trigger_banner("СТАВКА $300 ПРОИГРАНА", 1.5)


def toggle_venue_shop():
    global shop_modal_open, active_venue, shop_selected_idx
    if game_over or busted:
        return
    if shop_modal_open:
        shop_modal_open = False
        active_venue = None
        return
    v = get_nearest_venue(92.0)
    if v is not None:
        active_venue = v
        shop_selected_idx = 0
        shop_modal_open = True


def get_big_map_rect():
    return pygame.Rect(60, 60, WIDTH - 120, HEIGHT - 120)


def get_map_close_button_rect():
    mr = get_big_map_rect()
    size = max(36, int(round(44 * max(0.85, ui_scale))))
    return pygame.Rect(mr.right - size - 14, mr.top + 14, size, size)


# --- СЕНСОРНОЕ УПРАВЛЕНИЕ ДЛЯ ТЕЛЕФОНА ---
touch_state = {
    "stick_finger_id": None,
    "stick_mouse_active": False,
    "stick_knob": (0.0, 0.0),
    "stick_vec": (0.0, 0.0),
    "fire_held": False,
    "nitro_held": False,
    "aim_pos": None,
    "active_buttons": set(),
}


def get_touch_layout():
    stick_radius = max(52, int(round(min(WIDTH, HEIGHT) * 0.13)))
    knob_radius = max(20, int(round(stick_radius * 0.40)))
    margin_x = max(22, int(round(WIDTH * 0.025)))
    margin_y = max(22, int(round(HEIGHT * 0.04)))

    radar_w = max(170, int(round(220 * ui_scale)))
    stick_cx = (margin_x + radar_w + stick_radius + 24) if settings["show_hud_extras"] else (margin_x + stick_radius + 8)
    stick_cy = HEIGHT - margin_y - stick_radius

    btn_fire_r = max(34, int(round(min(WIDTH, HEIGHT) * 0.072)))
    fire_cx = WIDTH - margin_x - btn_fire_r
    fire_cy = HEIGHT - margin_y - btn_fire_r

    bw = max(78, int(round(96 * max(0.85, ui_scale))))
    bh = max(36, int(round(40 * max(0.85, ui_scale))))
    rx = WIDTH - margin_x - bw

    btn_enter = pygame.Rect(rx, fire_cy - btn_fire_r - bh - 10, bw, bh)
    btn_shop = pygame.Rect(rx - bw - 10, btn_enter.y, bw, bh)
    btn_nitro = pygame.Rect(rx - bw - 10, fire_cy - bh // 2, bw, bh)
    btn_weapon = pygame.Rect(rx, btn_enter.y - bh - 8, bw, bh)
    btn_map = pygame.Rect(rx - bw - 10, btn_weapon.y, bw, bh)
    btn_radio = pygame.Rect(rx, btn_weapon.y - bh - 8, bw, bh)
    btn_menu = pygame.Rect(WIDTH // 2 - bw // 2, 14, bw, max(32, bh - 4))

    return {
        "stick_cx": stick_cx,
        "stick_cy": stick_cy,
        "stick_radius": stick_radius,
        "knob_radius": knob_radius,
        "fire_cx": fire_cx,
        "fire_cy": fire_cy,
        "fire_r": btn_fire_r,
        "buttons": {
            "enter": btn_enter,
            "shop": btn_shop,
            "nitro": btn_nitro,
            "weapon": btn_weapon,
            "map": btn_map,
            "radio": btn_radio,
            "menu": btn_menu,
        },
    }


def _update_stick_from_pos(px, py, layout):
    cx, cy = layout["stick_cx"], layout["stick_cy"]
    max_r = layout["stick_radius"]
    dx, dy = px - cx, py - cy
    dist = math.hypot(dx, dy)
    if dist > max_r and dist > 0.001:
        kx, ky = cx + (dx / dist) * max_r, cy + (dy / dist) * max_r
    else:
        kx, ky = px, py
    touch_state["stick_knob"] = (kx, ky)
    vx = max(-1.0, min(1.0, (kx - cx) / max_r))
    vy = max(-1.0, min(1.0, (ky - cy) / max_r))
    if math.hypot(vx, vy) < 0.12:
        vx, vy = 0.0, 0.0
    touch_state["stick_vec"] = (vx, vy)


def _reset_stick():
    layout = get_touch_layout()
    touch_state["stick_finger_id"] = None
    touch_state["stick_mouse_active"] = False
    touch_state["stick_knob"] = (float(layout["stick_cx"]), float(layout["stick_cy"]))
    touch_state["stick_vec"] = (0.0, 0.0)


def _trigger_touch_action(name):
    global big_map_open, current_weapon_idx, paused
    if name == "enter":
        enter_or_exit_car()
    elif name == "shop":
        toggle_venue_shop()
    elif name == "map" and not game_over and not busted:
        big_map_open = not big_map_open
    elif name == "weapon" and not in_car and not game_over and not busted:
        for step in range(1, len(WEAPONS) + 1):
            nxt = (current_weapon_idx + step) % len(WEAPONS)
            if owned_weapons.get(nxt, False):
                current_weapon_idx = nxt
                break
        trigger_banner(f"ОРУЖИЕ: {WEAPONS[current_weapon_idx]['name']}", 1.3)
    elif name == "radio" and in_car and not game_over and not busted:
        trigger_banner("RADIO LOS SANTOS", 1.4)
    elif name == "menu":
        if big_map_open:
            big_map_open = False
        else:
            paused = not paused


def _handle_pointer_down(px, py, finger_id=None):
    global player_angle, big_map_open
    if big_map_open:
        if get_map_close_button_rect().inflate(12, 12).collidepoint(px, py):
            big_map_open = False
            return True
        return False

    if not settings["touch_controls"] or paused or shop_modal_open or game_over or busted:
        return False
    layout = get_touch_layout()
    cx, cy = layout["stick_cx"], layout["stick_cy"]
    if math.hypot(px - cx, py - cy) <= layout["stick_radius"] * 1.35:
        if finger_id is not None:
            touch_state["stick_finger_id"] = finger_id
        else:
            touch_state["stick_mouse_active"] = True
        _update_stick_from_pos(px, py, layout)
        return True

    fcx, fcy, fr = layout["fire_cx"], layout["fire_cy"], layout["fire_r"]
    if math.hypot(px - fcx, py - fcy) <= fr * 1.2:
        touch_state["fire_held"] = True
        aim_ang = math.radians(player_angle - 90.0)
        if touch_state["aim_pos"] is not None:
            ax, ay = touch_state["aim_pos"]
            aim_ang = math.atan2(ay - HEIGHT // 2, ax - WIDTH // 2)
        if not in_car:
            player_angle = math.degrees(aim_ang) + 90.0
        perform_primary_attack(aim_ang)
        return True

    for b_name, rect in layout["buttons"].items():
        if rect.inflate(10, 10).collidepoint(px, py):
            if b_name == "nitro":
                touch_state["nitro_held"] = True
            else:
                touch_state["active_buttons"].add(b_name)
                _trigger_touch_action(b_name)
            return True

    touch_state["aim_pos"] = (px, py)
    if not in_car:
        player_angle = math.degrees(math.atan2(py - HEIGHT // 2, px - WIDTH // 2)) + 90.0
    return False


def _handle_pointer_move(px, py, finger_id=None):
    global player_angle
    if not settings["touch_controls"]:
        return
    layout = get_touch_layout()
    if finger_id is not None and touch_state["stick_finger_id"] == finger_id:
        _update_stick_from_pos(px, py, layout)
    elif finger_id is None and touch_state["stick_mouse_active"]:
        _update_stick_from_pos(px, py, layout)
    elif touch_state["aim_pos"] is not None:
        fcx, fcy, fr = layout["fire_cx"], layout["fire_cy"], layout["fire_r"]
        if math.hypot(px - fcx, py - fcy) > fr * 1.2:
            touch_state["aim_pos"] = (px, py)
            if not in_car and not paused and not shop_modal_open and not game_over and not busted and not big_map_open:
                player_angle = math.degrees(math.atan2(py - HEIGHT // 2, px - WIDTH // 2)) + 90.0


def _handle_pointer_up(px, py, finger_id=None):
    if finger_id is not None and touch_state["stick_finger_id"] == finger_id:
        _reset_stick()
    elif finger_id is None and touch_state["stick_mouse_active"]:
        _reset_stick()
    layout = get_touch_layout()
    if math.hypot(px - layout["fire_cx"], py - layout["fire_cy"]) <= layout["fire_r"] * 1.35:
        touch_state["fire_held"] = False
    for b_name, rect in layout["buttons"].items():
        if rect.inflate(14, 14).collidepoint(px, py):
            if b_name == "nitro":
                touch_state["nitro_held"] = False
            touch_state["active_buttons"].discard(b_name)


def draw_touch_controls():
    if not settings["touch_controls"] or paused or shop_modal_open or game_over or busted or big_map_open:
        return
    layout = get_touch_layout()
    cx, cy = layout["stick_cx"], layout["stick_cy"]
    r, kr = layout["stick_radius"], layout["knob_radius"]
    if touch_state["stick_finger_id"] is None and not touch_state["stick_mouse_active"]:
        kx, ky = float(cx), float(cy)
    else:
        kx, ky = touch_state["stick_knob"]

    ss = pygame.Surface((r * 2 + 16, r * 2 + 16), pygame.SRCALPHA)
    scx, scy = r + 8, r + 8
    pygame.draw.circle(ss, (18, 22, 36, 130), (scx, scy), r)
    pygame.draw.circle(ss, (*NEON_CYAN, 165), (scx, scy), r, width=2)
    pygame.draw.circle(ss, (42, 48, 72, 195), (int(kx - cx + scx), int(ky - cy + scy)), kr)
    pygame.draw.circle(ss, (*NEON_PINK, 220), (int(kx - cx + scx), int(ky - cy + scy)), kr, width=2)
    screen.blit(ss, (cx - scx, cy - scy))

    fcx, fcy, fr = layout["fire_cx"], layout["fire_cy"], layout["fire_r"]
    fs = pygame.Surface((fr * 2 + 12, fr * 2 + 12), pygame.SRCALPHA)
    pygame.draw.circle(fs, (255, 55, 110, 210) if touch_state["fire_held"] else (220, 40, 85, 145), (fr + 6, fr + 6), fr)
    pygame.draw.circle(fs, (*WHITE, 215), (fr + 6, fr + 6), fr, width=2)
    fl = font_touch.render("ОГОНЬ", True, WHITE)
    fs.blit(fl, (fr + 6 - fl.get_width() // 2, fr + 6 - fl.get_height() // 2))
    screen.blit(fs, (fcx - fr - 6, fcy - fr - 6))

    near_v = get_nearest_venue(92.0)
    labels = {
        "enter": "АВТО",
        "shop": "МАГАЗИН" if near_v else "ТОЧКА",
        "nitro": "НИТРО",
        "weapon": "ОРУЖИЕ",
        "map": "КАРТА",
        "radio": "РАДИО",
        "menu": "МЕНЮ",
    }
    for b_name, rect in layout["buttons"].items():
        pressed = (b_name == "nitro" and touch_state["nitro_held"]) or (b_name in touch_state["active_buttons"])
        bs = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(bs, (65, 45, 95, 215) if pressed else (20, 22, 36, 150), (0, 0, rect.w, rect.h), border_radius=10)
        bd = (*GOLD, 235) if (b_name == "shop" and near_v) else ((*NEON_PINK, 235) if pressed else (*NEON_CYAN, 165))
        pygame.draw.rect(bs, bd, (0, 0, rect.w, rect.h), width=2, border_radius=10)
        txt = font_touch.render(labels[b_name], True, GOLD if (pressed or (b_name == "shop" and near_v)) else WHITE)
        bs.blit(txt, (rect.w // 2 - txt.get_width() // 2, rect.h // 2 - txt.get_height() // 2))
        screen.blit(bs, rect.topleft)


# --- МЕНЮ НАСТРОЕК (КАК В ПК-ВЕРСИИ) ---
def get_pause_options():
    return [
        ("display_mode", f"ЭКРАН: {settings['display_mode']}"),
        ("view_scale", f"МАСШТАБ UI: {settings['view_scale']}"),
        ("density_mode", f"ПЛОТНОСТЬ ТРАФИКА: {settings['density_mode']}"),
        ("touch_controls", f"СЕНСОРНЫЙ ДЖОЙСТИК: {'ВКЛ' if settings['touch_controls'] else 'ВЫКЛ'}"),
        ("show_hud_extras", f"МИНИКАРТА: {'ВКЛ' if settings['show_hud_extras'] else 'ВЫКЛ'}"),
        ("sfx_volume", f"ГРОМКОСТЬ ЗВУКА: {int(round(settings['sfx_volume'] * 100))}%"),
        ("resume", "ПРОДОЛЖИТЬ ИГРУ"),
    ]


def cycle_pause_setting(idx, direction=1):
    global paused
    opts = get_pause_options()
    key, _ = opts[idx]
    if key == "display_mode":
        settings["display_mode"] = "FULLSCREEN" if settings["display_mode"] == "WINDOWED" else "WINDOWED"
        apply_display_settings()
    elif key == "view_scale":
        scales = ["AUTO", "75%", "100%", "125%"]
        cur = scales.index(settings["view_scale"]) if settings["view_scale"] in scales else 0
        settings["view_scale"] = scales[(cur + direction) % len(scales)]
        rebuild_fonts(WIDTH, HEIGHT)
    elif key == "density_mode":
        modes = ["LOW", "NORMAL", "HIGH"]
        cur = modes.index(settings["density_mode"]) if settings["density_mode"] in modes else 1
        settings["density_mode"] = modes[(cur + direction) % len(modes)]
    elif key == "touch_controls":
        settings["touch_controls"] = not settings["touch_controls"]
    elif key == "show_hud_extras":
        settings["show_hud_extras"] = not settings["show_hud_extras"]
    elif key == "sfx_volume":
        v = round(settings["sfx_volume"] + direction * 0.1, 1)
        settings["sfx_volume"] = max(0.0, min(1.0, v))
    elif key == "resume":
        paused = False
    save_settings()


def draw_pause_menu(mx, my):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((12, 14, 22, 185))
    screen.blit(overlay, (0, 0))

    pw, ph = min(620, WIDTH - 48), min(520, HEIGHT - 48)
    px, py = WIDTH // 2 - pw // 2, HEIGHT // 2 - ph // 2
    pygame.draw.rect(screen, (24, 26, 36), (px, py, pw, ph), border_radius=12)
    pygame.draw.rect(screen, SA_TEAL, (px, py, pw, ph), width=3, border_radius=12)

    title = font_med.render("ПАУЗА И НАСТРОЙКИ", True, GOLD)
    screen.blit(title, (px + 24, py + 16))
    sub = font_small.render("Клик или ENTER — переключить, ESC — закрыть", True, NEON_CYAN)
    screen.blit(sub, (px + 24, py + 54))

    opts = get_pause_options()
    for idx, (_, label) in enumerate(opts):
        r = pygame.Rect(px + 24, py + 92 + idx * 54, pw - 48, 46)
        hov = r.collidepoint(mx, my)
        sel = idx == pause_selected_idx or hov
        pygame.draw.rect(screen, (48, 54, 72) if sel else (34, 38, 50), r, border_radius=8)
        pygame.draw.rect(screen, GOLD if hov else (SA_TEAL if idx == pause_selected_idx else (75, 80, 96)), r, width=2 if sel else 1, border_radius=8)
        t_surf = font_small.render(label, True, GOLD if idx == len(opts) - 1 else WHITE)
        screen.blit(t_surf, (r.x + 16, r.centery - t_surf.get_height() // 2))


# --- КЭШ ЧАНКОВ И ДОМОВ В СТИЛЕ GTA SAN ANDREAS ---
_TILE_CHUNK_CACHE = {}
_BLOCK_HOUSES_CACHE = {}
_CAR_BASE_CACHE = {}
_ROTATED_CAR_CACHE = {}
_PED_SPRITE_CACHE = {}


def _shade_color(color, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in color)


def _quantize_angle(angle_deg, step=3):
    return int(round((angle_deg % 360.0) / step) * step) % 360


def _draw_sa_tree(surf, cx, cy, scale=1.0):
    r = max(7, int(round(13 * scale)))
    pygame.draw.circle(surf, (18, 22, 16), (cx + 3, cy + 4), r)
    pygame.draw.circle(surf, TREE_DARK, (cx, cy), r)
    pygame.draw.circle(surf, TREE_LIGHT, (cx - 2, cy - 2), max(4, int(r * 0.72)))


def _render_ground_chunk(cx_idx, cy_idx):
    key = (cx_idx, cy_idx)
    surf = _TILE_CHUNK_CACHE.get(key)
    if surf is not None:
        return surf

    surf = pygame.Surface((CHUNK_PX, CHUNK_PX))
    base_gx = cx_idx * CHUNK_TILES
    base_gy = cy_idx * CHUNK_TILES
    _, _, base_style = get_district_info(base_gx * grid_size + CHUNK_PX * 0.5, base_gy * grid_size + CHUNK_PX * 0.5)
    surf.fill(SAND_COLOR if base_style == "country" else SIDEWALK)

    for ly in range(CHUNK_TILES):
        gy = base_gy + ly
        for lx in range(CHUNK_TILES):
            gx = base_gx + lx
            rect = pygame.Rect(lx * grid_size, ly * grid_size, grid_size, grid_size)
            tile = get_tile(gx, gy)
            if tile == 0:
                is_hwy = (gx % (ROAD_PERIOD * 2)) in (0, 1) or (gy % (ROAD_PERIOD * 2)) in (0, 1)
                pygame.draw.rect(surf, HIGHWAY_ROAD if is_hwy else ROAD, rect)
                if is_crosswalk_tile(gx, gy):
                    if is_road_col(gx) and not is_road_row(gy):
                        for s in range(5):
                            pygame.draw.rect(surf, CROSSWALK, (rect.x + 8 + s * 11, rect.y + 8, 7, rect.h - 16), border_radius=2)
                    elif is_road_row(gy) and not is_road_col(gx):
                        for s in range(5):
                            pygame.draw.rect(surf, CROSSWALK, (rect.x + 8, rect.y + 8 + s * 11, rect.w - 16, 7), border_radius=2)
                else:
                    if (gx % ROAD_PERIOD) == 1 and not is_road_row(gy):
                        pygame.draw.rect(surf, YELLOW_LINE, (rect.x - 2, rect.y, 4, rect.h))
                    elif (gy % ROAD_PERIOD) == 1 and not is_road_col(gx):
                        pygame.draw.rect(surf, YELLOW_LINE, (rect.x, rect.y - 2, rect.w, 4))
            elif tile == 2:
                pygame.draw.rect(surf, SIDEWALK, rect)
            elif tile == 3:
                pygame.draw.rect(surf, GREEN_GRASS, rect)
                pygame.draw.rect(surf, GRASS_DARK, rect.inflate(-18, -18), border_radius=6)
            elif tile == 4:
                pygame.draw.rect(surf, SAND_COLOR, rect)
                pygame.draw.rect(surf, SAND_DARK, rect.inflate(-16, -16), border_radius=6)

    if len(_TILE_CHUNK_CACHE) > 256:
        _TILE_CHUNK_CACHE.clear()
    _TILE_CHUNK_CACHE[key] = surf
    return surf


def _draw_single_sa_house(surf, hx, hy, hw, hh, roof_variant, style):
    if hw < 24 or hh < 24:
        return
    rect = pygame.Rect(hx, hy, hw, hh)
    pygame.draw.rect(surf, (12, 14, 18, 95), rect.move(5, 5), border_radius=3)

    roof_palettes = [
        (SA_ROOF_GREY, SA_ROOF_GREY_DARK, SA_ROOF_GREY_LIGHT),
        (SA_ROOF_BEIGE, SA_ROOF_BEIGE_DARK, SA_ROOF_BEIGE_LIGHT),
        (SA_ROOF_TERRA, SA_ROOF_TERRA_DARK, SA_ROOF_TERRA_LIGHT),
        (SA_ROOF_CHARCOAL, SA_ROOF_CHARCOAL_DARK, SA_ROOF_CHARCOAL_LIGHT),
    ]
    if style == "east_ls":
        idx = roof_variant % 4
    elif style == "grove":
        idx = [1, 2, 0, 1][roof_variant % 4]
    else:
        idx = [0, 3, 1, 0][roof_variant % 4]

    main_col, dark_col, light_col = roof_palettes[idx]

    pygame.draw.rect(surf, dark_col, rect, border_radius=3)
    inner = rect.inflate(-6, -6)
    pygame.draw.rect(surf, main_col, inner, border_radius=2)

    if roof_variant % 2 == 0 and inner.w > 48 and inner.h > 48:
        if inner.w >= inner.h:
            ridge_y = inner.centery
            pygame.draw.line(surf, light_col, (inner.x + 8, ridge_y), (inner.right - 8, ridge_y), 2)
            pygame.draw.line(surf, dark_col, (inner.x + 6, inner.y + 4), (inner.x + 6, inner.bottom - 4), 2)
            pygame.draw.line(surf, dark_col, (inner.right - 6, inner.y + 4), (inner.right - 6, inner.bottom - 4), 2)
        else:
            ridge_x = inner.centerx
            pygame.draw.line(surf, light_col, (ridge_x, inner.y + 8), (ridge_x, inner.bottom - 8), 2)
    else:
        if inner.w > 50 and inner.h > 50:
            ac1 = pygame.Rect(inner.x + 10, inner.y + 10, min(18, inner.w // 4), min(14, inner.h // 4))
            pygame.draw.rect(surf, dark_col, ac1.move(2, 2), border_radius=1)
            pygame.draw.rect(surf, light_col, ac1, border_radius=1)
            if inner.w > 85:
                ac2 = pygame.Rect(inner.right - 26, inner.bottom - 22, 16, 12)
                pygame.draw.rect(surf, dark_col, ac2, border_radius=1)


def _get_block_houses_surface(bx, by, style):
    key = (bx, by, style)
    surf = _BLOCK_HOUSES_CACHE.get(key)
    if surf is None:
        bw = grid_size * 4
        bh = grid_size * 4
        surf = pygame.Surface((bw + 16, bh + 16), pygame.SRCALPHA)
        info = _get_block_houses(bx, by)

        for hx, hy, hw, hh, r_var in info["houses"]:
            _draw_single_sa_house(surf, hx, hy, hw, hh, r_var, style)

        for tx, ty, sc in info["trees"]:
            _draw_sa_tree(surf, tx, ty, sc)

        if len(_BLOCK_HOUSES_CACHE) > 256:
            _BLOCK_HOUSES_CACHE.clear()
        _BLOCK_HOUSES_CACHE[key] = surf
    return surf


def _get_car_base_surface(color, is_player, is_police, braking):
    key = (color, is_player, is_police, braking)
    surf = _CAR_BASE_CACHE.get(key)
    if surf is None:
        surf = pygame.Surface((48, 72), pygame.SRCALPHA)
        cx, cy, cw, ch = 9, 10, 30, 52
        if is_player:
            pygame.draw.rect(surf, (*GOLD, 110), (cx - 3, cy - 3, cw + 6, ch + 6), width=2, border_radius=9)
        pygame.draw.rect(surf, _shade_color(color, 0.7), (cx, cy, cw, ch), border_radius=7)
        pygame.draw.rect(surf, color, (cx + 1, cy + 1, cw - 2, ch - 4), border_radius=6)
        pygame.draw.rect(surf, (22, 34, 50), (cx + 3, cy + 14, cw - 6, 25), border_radius=4)
        pygame.draw.rect(surf, HEADLIGHT, (cx + 2, cy - 1, 7, 4), border_radius=1)
        pygame.draw.rect(surf, HEADLIGHT, (cx + cw - 9, cy - 1, 7, 4), border_radius=1)
        t_col = (255, 50, 70) if braking else (155, 22, 36)
        pygame.draw.rect(surf, t_col, (cx + 2, cy + ch - 2, 7, 4), border_radius=1)
        pygame.draw.rect(surf, t_col, (cx + cw - 9, cy + ch - 2, 7, 4), border_radius=1)
        if is_police:
            pygame.draw.rect(surf, POLICE_STRIPE, (cx + 1, cy + 23, cw - 2, 8))
            pygame.draw.rect(surf, RED, (cx + 4, cy + 25, 8, 4))
            pygame.draw.rect(surf, NEON_CYAN, (cx + cw - 12, cy + 25, 8, 4))
        _CAR_BASE_CACHE[key] = surf
    return surf


def _get_rotated_car(car, braking):
    q_ang = _quantize_angle(car.angle, 3)
    key = (car.color, car.is_player, car.is_police, braking, q_ang)
    rot = _ROTATED_CAR_CACHE.get(key)
    if rot is None:
        rot = pygame.transform.rotate(_get_car_base_surface(car.color, car.is_player, car.is_police, braking), -q_ang)
        if len(_ROTATED_CAR_CACHE) > 800:
            _ROTATED_CAR_CACHE.clear()
        _ROTATED_CAR_CACHE[key] = rot
    return rot


def _get_ped_sprite(shirt_color, is_cop, step_phase=0):
    key = (shirt_color, is_cop, step_phase)
    surf = _PED_SPRITE_CACHE.get(key)
    if surf is None:
        surf = pygame.Surface((24, 24), pygame.SRCALPHA)
        swing = 2 if step_phase == 1 else (-2 if step_phase == 2 else 0)
        pygame.draw.ellipse(surf, (15, 15, 22, 165), (6, 15, 14, 7))
        pygame.draw.line(surf, shirt_color, (6, 13 + swing), (18, 13 - swing), 6)
        pygame.draw.circle(surf, (255, 205, 165), (12, 11), 7)
        if is_cop:
            pygame.draw.rect(surf, (18, 34, 74), (6, 4, 12, 4), border_radius=2)
        _PED_SPRITE_CACHE[key] = surf
    return surf


# --- ЗВУКИ ---
def make_sound(samples, sr=22050):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        out = bytearray()
        for s in samples:
            out.extend(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)))
        wf.writeframes(out)
    buf.seek(0)
    snd = pygame.mixer.Sound(file=buf)
    snd.set_volume(settings.get("sfx_volume", 0.7))
    return snd


def create_shot():
    n = int(22050 * 0.08)
    rng = random.Random(7)
    ph = 0.0
    arr = []
    for i in range(n):
        t = i / 22050
        ph += 2.0 * math.pi * (290.0 * math.exp(-t * 30.0) + 75.0) / 22050
        arr.append((math.sin(ph) * 0.5 + rng.uniform(-1, 1) * 0.7) * ((1.0 - t / 0.08) ** 2.5))
    return make_sound(arr)


def create_boom():
    n = int(22050 * 0.55)
    rng = random.Random(11)
    ph = 0.0
    sm = 0.0
    arr = []
    for i in range(n):
        t = i / 22050
        ph += 2.0 * math.pi * (80.0 * math.exp(-t * 5.0) + 28.0) / 22050
        sm = 0.8 * sm + 0.2 * rng.uniform(-1, 1)
        arr.append((math.sin(ph) * 0.6 + sm * 1.2) * ((1.0 - t / 0.55) ** 1.7))
    return make_sound(arr)


sound_shot = None
sound_boom = None
try:
    sound_shot = create_shot()
    sound_boom = create_boom()
except Exception:
    pass


# --- СУЩНОСТИ ---
class Car:
    RADIUS = 25

    def __init__(self, x, y, color, is_police=False, is_player=False, is_tank=False, angle=0.0):
        self.x, self.y = float(x), float(y)
        self.color = color
        self.is_police = is_police
        self.is_player = is_player
        self.is_tank = is_tank
        self.angle = float(angle)
        self.turret_angle = float(angle)
        self.speed = 0.0
        self.dx, self.dy = 0.0, 0.0
        self.max_speed = 215.0 if is_tank else (290.0 if is_police else (265.0 if is_player else 195.0))
        self.health = 650.0 if is_tank else (240.0 if is_player else 150.0)
        self.state = "driving"
        self.turn_dir = random.choice([-1, 1])
        self.cannon_cd = 0.0

    def stop_completely(self):
        self.speed = 0.0
        self.dx = 0.0
        self.dy = 0.0

    def fire_cannon(self, ang_deg):
        if self.cannon_cd > 0:
            return
        self.cannon_cd = 1.1
        self.turret_angle = ang_deg
        rad = math.radians(ang_deg)
        bullets.append({
            "x": self.x + math.sin(rad) * 32,
            "y": self.y - math.cos(rad) * 32,
            "vx": math.sin(rad) * 600.0,
            "vy": -math.cos(rad) * 600.0,
            "damage": 160.0,
            "from_player": self.is_player,
            "explosive": True,
            "life": 1.3,
        })
        if sound_boom:
            sound_boom.set_volume(settings.get("sfx_volume", 0.7))
            sound_boom.play()

    def update(self, dt):
        global nitro
        if self.cannon_cd > 0:
            self.cannon_cd = max(0.0, self.cannon_cd - dt)
        if self.state == "exploded":
            self.stop_completely()
            return

        if self.is_player:
            keys = pygame.key.get_pressed()
            svx, svy = touch_state["stick_vec"]
            boosting = (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT] or touch_state["nitro_held"]) and nitro > 1.0 and abs(self.speed) > 25.0
            top_spd = self.max_speed * (1.22 if boosting else 1.0)
            if boosting:
                nitro = max(0.0, nitro - 42.0 * dt)
            else:
                nitro = min(100.0, nitro + 18.0 * dt)

            throttle = 0.0
            steer = 0.0
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                throttle += 1.0
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                throttle -= 1.0
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                steer -= 1.0
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                steer += 1.0

            if abs(svx) > 0.05 or abs(svy) > 0.05:
                throttle = max(-1.0, min(1.0, -svy))
                steer = max(-1.0, min(1.0, svx))

            if throttle > 0.05:
                self.speed = min(self.speed + 290.0 * throttle * dt, top_spd)
            elif throttle < -0.05:
                self.speed = max(self.speed + 320.0 * throttle * dt, -self.max_speed * 0.45)
            else:
                self.speed *= 0.14 ** dt
                if abs(self.speed) < 2.5:
                    self.speed = 0.0

            if abs(self.speed) > 9.0 or self.is_tank:
                s_dir = -1.0 if self.speed < -12.0 else 1.0
                self.angle += steer * 175.0 * s_dir * dt

            if self.is_tank and touch_state["fire_held"]:
                self.fire_cannon(self.angle)

            rad = math.radians(self.angle)
            self.dx = math.sin(rad) * self.speed * dt
            self.dy = -math.cos(rad) * self.speed * dt
            nx, ny = self.x + self.dx, self.y + self.dy
            if not check_collision(nx, ny, self.RADIUS):
                self.x, self.y = nx, ny
            else:
                self.speed *= 0.25
        else:
            if not self.is_police:
                target_spd = 175.0
                self.speed += (target_spd - self.speed) * min(1.0, 4.0 * dt)
                rad = math.radians(self.angle)
                self.dx = math.sin(rad) * self.speed * dt
                self.dy = -math.cos(rad) * self.speed * dt
                nx, ny = self.x + self.dx, self.y + self.dy
                if car_on_road_only(nx, ny, self.angle, margin=3.0):
                    self.x, self.y = nx, ny
                else:
                    for turn in (self.turn_dir * 90.0, -self.turn_dir * 90.0, 180.0):
                        cand = (self.angle + turn) % 360.0
                        crad = math.radians(cand)
                        cx_t = self.x + math.sin(crad) * 24.0
                        cy_t = self.y - math.cos(crad) * 24.0
                        if car_on_road_only(cx_t, cy_t, cand, margin=3.0):
                            self.angle = cand
                            self.speed *= 0.65
                            break
                    else:
                        self.speed *= 0.3
                return

            chasing = stars > 0 and math.hypot(player_x - self.x, player_y - self.y) < 1200
            if chasing:
                ang_to_p = (math.degrees(math.atan2(player_y - self.y, player_x - self.x)) + 90.0) % 360.0
                diff = (ang_to_p - self.angle + 180) % 360 - 180
                self.angle = (self.angle + max(min(diff, 190.0 * dt), -190.0 * dt)) % 360.0
                self.speed += (self.max_speed - self.speed) * min(1.0, 5.0 * dt)
            else:
                self.speed += (170.0 - self.speed) * min(1.0, 5.0 * dt)

            rad = math.radians(self.angle)
            self.dx = math.sin(rad) * self.speed * dt
            self.dy = -math.cos(rad) * self.speed * dt
            nx, ny = self.x + self.dx, self.y + self.dy
            if car_on_road_only(nx, ny, self.angle, margin=3.0):
                self.x, self.y = nx, ny
            else:
                self.angle = (self.angle + self.turn_dir * 90.0) % 360.0
                self.speed *= 0.5

        if self.health <= 0 and not self.is_player:
            self.state = "exploded"
            self.stop_completely()
            if sound_boom:
                sound_boom.set_volume(settings.get("sfx_volume", 0.7))
                sound_boom.play()

    def draw(self, cam_x, cam_y):
        sx, sy = int(self.x - cam_x), int(self.y - cam_y)
        if sx < -140 or sx > WIDTH + 140 or sy < -140 or sy > HEIGHT + 140:
            return
        if self.state == "exploded":
            pygame.draw.circle(screen, (30, 28, 34), (sx, sy), 34)
            return
        rot = _get_rotated_car(self, False)
        screen.blit(rot, rot.get_rect(center=(sx, sy)).topleft)
        if self.is_tank:
            trad = math.radians(self.turret_angle)
            pygame.draw.line(screen, ARMY_DARK, (sx, sy), (sx + math.sin(trad) * 32, sy - math.cos(trad) * 32), 7)
            pygame.draw.circle(screen, ARMY_GREEN, (sx, sy), 10)


class Pedestrian:
    def __init__(self, x, y, is_cop=False):
        self.x, self.y = float(x), float(y)
        self.is_cop = is_cop
        self.hp = 65 if is_cop else 35
        ang = random.choice([0.0, math.pi * 0.5, math.pi, math.pi * 1.5])
        self.dx, self.dy = math.cos(ang), math.sin(ang)
        self.shirt = POLICE_STRIPE if is_cop else random.choice([GREEN_GRASS, GOLD, SUNSET_ORANGE, WHITE, NEON_CYAN])
        self.cd = random.uniform(0.7, 1.3)
        self.walk_t = random.uniform(0.0, 10.0)

    def update(self, dt):
        self.walk_t += dt * 9.0
        if self.is_cop and stars > 0:
            ang = math.atan2(player_y - self.y, player_x - self.x)
            dist = math.hypot(player_x - self.x, player_y - self.y)
            if dist > 150.0:
                nx, ny = self.x + math.cos(ang) * 115.0 * dt, self.y + math.sin(ang) * 115.0 * dt
                if not check_collision(nx, ny, 8) and check_car_collision_for_ped(nx, ny, 9.0) is None:
                    self.x, self.y = nx, ny
            if self.cd > 0:
                self.cd -= dt
            elif dist < 360.0:
                self.cd = 1.0
                bullets.append({
                    "x": self.x,
                    "y": self.y,
                    "vx": math.cos(ang) * 560.0,
                    "vy": math.sin(ang) * 560.0,
                    "from_player": False,
                    "explosive": False,
                    "life": 0.7,
                })
            return

        nx, ny = self.x + self.dx * 62.0 * dt, self.y + self.dy * 62.0 * dt
        if is_sidewalk(nx, ny, 7) and check_car_collision_for_ped(nx, ny, 9.0) is None:
            self.x, self.y = nx, ny
        else:
            ang = random.choice([0.0, math.pi * 0.5, math.pi, math.pi * 1.5])
            self.dx, self.dy = math.cos(ang), math.sin(ang)

    def draw(self, cam_x, cam_y):
        sx, sy = int(self.x - cam_x), int(self.y - cam_y)
        if -30 <= sx <= WIDTH + 30 and -30 <= sy <= HEIGHT + 30:
            phase = int(self.walk_t) % 3
            screen.blit(_get_ped_sprite(self.shirt, self.is_cop, phase), (sx - 12, sy - 11))


# --- ДЕЙСТВИЯ ИГРОКА ---
attack_cd = 0.0


def enter_or_exit_car():
    global in_car, current_car, player_x, player_y, invuln_timer
    if game_over or busted:
        return
    if in_car and current_car is not None:
        rad = math.radians(current_car.angle)
        right_x, right_y = math.cos(rad), math.sin(rad)
        # Выходим сбоку от водительской/пассажирской двери, за пределами кузова
        side_x = current_car.x - right_x * 36.0
        side_y = current_car.y - right_y * 36.0
        ex, ey = find_safe_spawn(side_x, side_y, 10)
        player_x, player_y = resolve_player_car_pushout(ex, ey, pad=10.0)
        current_car.stop_completely()
        current_car.is_player = False
        current_car = None
        in_car = False
        invuln_timer = 0.5
    else:
        for c in cars:
            if c.state != "exploded" and math.hypot(c.x - player_x, c.y - player_y) < 72:
                in_car = True
                current_car = c
                c.is_player = True
                c.state = "driving"
                break


def perform_primary_attack(aim_ang):
    global attack_cd, muzzle_flash, money
    if in_car and current_car is not None and current_car.is_tank:
        current_car.fire_cannon(math.degrees(aim_ang) + 90.0)
        return
    w = WEAPONS[current_weapon_idx]
    if attack_cd > 0:
        return
    attack_cd = w["cooldown"]
    muzzle_flash = 0.08
    if w["id"] == "fists":
        for p in pedestrians[:]:
            if math.hypot(p.x - player_x, p.y - player_y) < 52:
                p.hp -= w["damage"]
                if p.hp <= 0:
                    pedestrians.remove(p)
                    money += 60
                    add_wanted(25.0)
                break
        return
    if sound_shot:
        sound_shot.set_volume(settings.get("sfx_volume", 0.7))
        sound_shot.play()
    for _ in range(w["pellets"]):
        ang = aim_ang + random.uniform(-w["spread"], w["spread"])
        bullets.append({
            "x": player_x + math.cos(ang) * 15,
            "y": player_y + math.sin(ang) * 15,
            "vx": math.cos(ang) * w["speed"],
            "vy": math.sin(ang) * w["speed"],
            "damage": w["damage"],
            "from_player": True,
            "explosive": False,
            "life": 0.65,
        })


# --- СТАРТ ---
init_spawn = find_road_car_spawn(0.0, 0.0)
sx, sy, sang = init_spawn if init_spawn else (0.0, 0.0, 0.0)
player_car = Car(sx, sy, PLAYER_CAR_COLOR, is_player=True, angle=sang)
cars.append(player_car)
current_car = player_car
player_x, player_y = player_car.x, player_car.y

for _ in range(28):
    sp = find_road_car_spawn(player_x, player_y, min_dist=110.0)
    if sp:
        cars.append(Car(sp[0], sp[1], random.choice([PLAYER_CAR_COLOR, NEON_CYAN, GOLD, SUNSET_ORANGE, POLICE_STRIPE]), angle=sp[2]))


def draw_venues_world(cam_x, cam_y):
    for v in VENUES:
        vx, vy = int(v["x"] - cam_x), int(v["y"] - cam_y)
        if vx < -180 or vx > WIDTH + 180 or vy < -180 or vy > HEIGHT + 180:
            continue
        pulse = int(6 * math.sin(time.time() * 4.0))
        pygame.draw.circle(screen, (*v["color"], 45), (vx, vy), 34 + pulse)
        pygame.draw.circle(screen, v["color"], (vx, vy), 14)
        pygame.draw.circle(screen, WHITE, (vx, vy), 14, width=2)
        lbl = font_small.render(v["name"], True, WHITE)
        bg = pygame.Rect(vx - lbl.get_width() // 2 - 8, vy - 38, lbl.get_width() + 16, lbl.get_height() + 4)
        pygame.draw.rect(screen, (18, 20, 32), bg, border_radius=6)
        pygame.draw.rect(screen, v["color"], bg, width=1, border_radius=6)
        screen.blit(lbl, (bg.x + 8, bg.y + 2))


def draw_shop_modal(mx, my):
    if not shop_modal_open or active_venue is None:
        return
    items = get_shop_items(active_venue)
    pw, ph = min(640, WIDTH - 48), min(480, HEIGHT - 48)
    px, py = WIDTH // 2 - pw // 2, HEIGHT // 2 - ph // 2
    pygame.draw.rect(screen, (22, 20, 38), (px, py, pw, ph), border_radius=14)
    pygame.draw.rect(screen, active_venue["color"], (px, py, pw, ph), width=3, border_radius=14)

    title = font_med.render(f"{active_venue['name']}  •  ${money}", True, GOLD)
    screen.blit(title, (px + 22, py + 16))
    sub = font_small.render(f"{active_venue['sub']}  |  Клик или ENTER — купить, ESC — закрыть", True, NEON_CYAN)
    screen.blit(sub, (px + 22, py + 54))

    for idx, it in enumerate(items):
        r = pygame.Rect(px + 22, py + 94 + idx * 66, pw - 44, 56)
        hov = r.collidepoint(mx, my)
        sel = idx == shop_selected_idx or hov
        pygame.draw.rect(screen, (48, 38, 72) if sel else (32, 30, 52), r, border_radius=8)
        pygame.draw.rect(screen, NEON_PINK if hov else (NEON_CYAN if idx == shop_selected_idx else (80, 85, 110)), r, width=2 if sel else 1, border_radius=8)
        t_lbl = font_small.render(f"{it['title']} — {it['desc']}", True, WHITE)
        c_lbl = font_small.render(f"${it['cost']}", True, GREEN_GRASS if money >= it["cost"] else RED)
        screen.blit(t_lbl, (r.x + 14, r.centery - t_lbl.get_height() // 2))
        screen.blit(c_lbl, (r.right - c_lbl.get_width() - 14, r.centery - c_lbl.get_height() // 2))


def draw_2d_map(x, y, w, h, radius_world, full=False):
    surf = pygame.Surface((w, h))
    surf.fill(SA_DARK)
    scale = (min(w, h) * 0.5) / radius_world
    rcx, rcy = w * 0.5, h * 0.5
    step_g = max(1, int(grid_size * scale))
    min_gx = int((player_x - radius_world) // grid_size) - 1
    max_gx = int((player_x + radius_world) // grid_size) + 2
    min_gy = int((player_y - radius_world) // grid_size) - 1
    max_gy = int((player_y + radius_world) // grid_size) + 2

    for gy in range(min_gy, max_gy):
        for gx in range(min_gx, max_gx):
            wx, wy = gx * grid_size, gy * grid_size
            mx_p = int(rcx + (wx - player_x) * scale)
            my_p = int(rcy + (wy - player_y) * scale)
            t = get_tile(gx, gy)
            if t == 0:
                pygame.draw.rect(surf, (66, 70, 78), (mx_p, my_p, step_g + 1, step_g + 1))
            elif t == 1:
                pygame.draw.rect(surf, (132, 126, 118), (mx_p, my_p, step_g + 1, step_g + 1))
            elif t == 4:
                pygame.draw.rect(surf, (152, 134, 96), (mx_p, my_p, step_g + 1, step_g + 1))
            elif t == 3:
                pygame.draw.rect(surf, (56, 86, 48), (mx_p, my_p, step_g + 1, step_g + 1))

    for v in VENUES:
        vp_x = int(rcx + (v["x"] - player_x) * scale)
        vp_y = int(rcy + (v["y"] - player_y) * scale)
        if 4 <= vp_x <= w - 4 and 4 <= vp_y <= h - 4:
            pygame.draw.circle(surf, v["color"], (vp_x, vp_y), 5 if full else 3)

    for c in cars:
        if c.state != "exploded":
            cp_x = int(rcx + (c.x - player_x) * scale)
            cp_y = int(rcy + (c.y - player_y) * scale)
            if 4 <= cp_x <= w - 4 and 4 <= cp_y <= h - 4:
                pygame.draw.circle(surf, GOLD if c.is_player else (RED if c.is_police else NEON_CYAN), (cp_x, cp_y), 3)

    pygame.draw.circle(surf, WHITE, (int(rcx), int(rcy)), 5)
    pygame.draw.rect(screen, SA_TEAL, (x, y, w, h), width=3, border_radius=8 if full else 4)
    screen.blit(surf, (x, y))
    if full:
        d_name, d_col, _ = get_district_info(player_x, player_y)
        screen.blit(font_med.render(f"КАРТА SAN ANDREAS • {d_name}", True, d_col), (x + 18, y + 12))

        mx_now, my_now = pygame.mouse.get_pos()
        close_rect = get_map_close_button_rect()
        hovered = close_rect.collidepoint(mx_now, my_now)
        pygame.draw.rect(screen, (235, 35, 65) if hovered else (195, 25, 50), close_rect, border_radius=8)
        pygame.draw.rect(screen, WHITE, close_rect, width=2, border_radius=8)
        pad = max(8, close_rect.w // 4)
        pygame.draw.line(screen, WHITE, (close_rect.left + pad, close_rect.top + pad), (close_rect.right - pad, close_rect.bottom - pad), 3)
        pygame.draw.line(screen, WHITE, (close_rect.right - pad, close_rect.top + pad), (close_rect.left + pad, close_rect.bottom - pad), 3)


# --- ГЛАВНЫЙ ЦИКЛ ---
running = True
paused = False

while running:
    dt = min(clock.tick(60) / 1000.0, 0.05)
    smooth_fps += ((1.0 / max(dt, 1e-4)) - smooth_fps) * min(1.0, dt * 8.0)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.FINGERDOWN:
            _handle_pointer_down(event.x * WIDTH, event.y * HEIGHT, finger_id=event.finger_id)
        elif event.type == pygame.FINGERMOTION:
            _handle_pointer_move(event.x * WIDTH, event.y * HEIGHT, finger_id=event.finger_id)
        elif event.type == pygame.FINGERUP:
            _handle_pointer_up(event.x * WIDTH, event.y * HEIGHT, finger_id=event.finger_id)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = pygame.mouse.get_pos()
            if big_map_open:
                if get_map_close_button_rect().inflate(8, 8).collidepoint(mx, my):
                    big_map_open = False
            elif paused:
                opts = get_pause_options()
                pw, ph = min(620, WIDTH - 48), min(520, HEIGHT - 48)
                px, py = WIDTH // 2 - pw // 2, HEIGHT // 2 - ph // 2
                for idx in range(len(opts)):
                    if pygame.Rect(px + 24, py + 92 + idx * 54, pw - 48, 46).collidepoint(mx, my):
                        pause_selected_idx = idx
                        cycle_pause_setting(idx, 1)
                        break
            elif shop_modal_open and active_venue is not None:
                items = get_shop_items(active_venue)
                pw, ph = min(640, WIDTH - 48), min(480, HEIGHT - 48)
                px, py = WIDTH // 2 - pw // 2, HEIGHT // 2 - ph // 2
                for idx, it in enumerate(items):
                    if pygame.Rect(px + 22, py + 94 + idx * 66, pw - 44, 56).collidepoint(mx, my):
                        shop_selected_idx = idx
                        apply_shop_purchase(active_venue, it)
                        break
            else:
                _handle_pointer_down(mx, my, finger_id=None)
                if not paused and not big_map_open and not game_over and not busted:
                    layout = get_touch_layout()
                    on_ui = (
                        math.hypot(mx - layout["stick_cx"], my - layout["stick_cy"]) <= layout["stick_radius"] * 1.35
                        or math.hypot(mx - layout["fire_cx"], my - layout["fire_cy"]) <= layout["fire_r"] * 1.2
                        or any(r.inflate(10, 10).collidepoint(mx, my) for r in layout["buttons"].values())
                    )
                    if not on_ui and not in_car:
                        perform_primary_attack(math.atan2(my - HEIGHT // 2, mx - WIDTH // 2))
        elif event.type == pygame.MOUSEMOTION:
            if pygame.mouse.get_pressed()[0] or touch_state["stick_mouse_active"]:
                mx, my = pygame.mouse.get_pos()
                _handle_pointer_move(mx, my, finger_id=None)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            mx, my = pygame.mouse.get_pos()
            _handle_pointer_up(mx, my, finger_id=None)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if shop_modal_open:
                    shop_modal_open = False
                    active_venue = None
                elif big_map_open:
                    big_map_open = False
                else:
                    paused = not paused
            elif paused:
                opts = get_pause_options()
                if event.key in (pygame.K_UP, pygame.K_w):
                    pause_selected_idx = (pause_selected_idx - 1) % len(opts)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    pause_selected_idx = (pause_selected_idx + 1) % len(opts)
                elif event.key == pygame.K_LEFT:
                    cycle_pause_setting(pause_selected_idx, -1)
                elif event.key in (pygame.K_RIGHT, pygame.K_RETURN, pygame.K_SPACE):
                    cycle_pause_setting(pause_selected_idx, 1)
            elif shop_modal_open and active_venue is not None:
                items = get_shop_items(active_venue)
                if event.key in (pygame.K_UP, pygame.K_w):
                    shop_selected_idx = (shop_selected_idx - 1) % len(items)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    shop_selected_idx = (shop_selected_idx + 1) % len(items)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e, pygame.K_f):
                    apply_shop_purchase(active_venue, items[shop_selected_idx])
            elif not paused and not big_map_open and not game_over and not busted:
                if event.key in (pygame.K_f, pygame.K_e):
                    enter_or_exit_car()
                elif event.key == pygame.K_b:
                    toggle_venue_shop()
                elif event.key == pygame.K_m:
                    big_map_open = not big_map_open
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                    w_i = event.key - pygame.K_1
                    if owned_weapons.get(w_i, False):
                        current_weapon_idx = w_i

    if not paused and not shop_modal_open and not big_map_open and not game_over and not busted:
        update_wanted_cooldown(dt)
        if hud_banner_timer > 0:
            hud_banner_timer = max(0.0, hud_banner_timer - dt)
        if attack_cd > 0:
            attack_cd = max(0.0, attack_cd - dt)
        if muzzle_flash > 0:
            muzzle_flash = max(0.0, muzzle_flash - dt)
        if invuln_timer > 0:
            invuln_timer = max(0.0, invuln_timer - dt)
        traffic_cycle_timer += dt

        density = settings.get("density_mode", "NORMAL")
        if density == "LOW":
            max_c, max_p = 32, 65
        elif density == "HIGH":
            max_c, max_p = 68, 130
        else:
            max_c, max_p = 52, 100

        if len(pedestrians) < max_p:
            for _ in range(3):
                if len(pedestrians) >= max_p:
                    break
                px_s = random.uniform(player_x - 950, player_x + 950)
                py_s = random.uniform(player_y - 650, player_y + 650)
                if is_sidewalk(px_s, py_s, 7) and check_car_collision_for_ped(px_s, py_s, 10.0) is None:
                    pedestrians.append(Pedestrian(px_s, py_s, is_cop=(stars > 0 and random.random() < 0.35)))

        if len(cars) < max_c:
            for _ in range(3):
                if len(cars) >= max_c:
                    break
                sp = find_road_car_spawn(player_x, player_y, min_dist=180.0)
                if sp:
                    is_pol = stars > 0 and random.random() < 0.45
                    col = POLICE_COLOR if is_pol else random.choice([PLAYER_CAR_COLOR, NEON_CYAN, GOLD, SUNSET_ORANGE, POLICE_STRIPE])
                    cars.append(Car(sp[0], sp[1], col, is_police=is_pol, angle=sp[2]))

        for p in pedestrians[:]:
            p.update(dt)
        for c in cars[:]:
            c.update(dt)
            if c.state == "exploded":
                cars.remove(c)

        if in_car and current_car is not None:
            player_x, player_y = current_car.x, current_car.y
            player_angle = current_car.angle
        else:
            keys = pygame.key.get_pressed()
            svx, svy = touch_state["stick_vec"]
            mx_d = (1.0 if keys[pygame.K_d] or keys[pygame.K_RIGHT] else 0.0) - (1.0 if keys[pygame.K_a] or keys[pygame.K_LEFT] else 0.0)
            my_d = (1.0 if keys[pygame.K_s] or keys[pygame.K_DOWN] else 0.0) - (1.0 if keys[pygame.K_w] or keys[pygame.K_UP] else 0.0)
            if abs(svx) > 0.05 or abs(svy) > 0.05:
                mx_d, my_d = svx, svy
            mag = math.hypot(mx_d, my_d)
            if mag > 0.05:
                nx_d, ny_d = mx_d / max(1.0, mag), my_d / max(1.0, mag)
                tx = player_x + nx_d * 215.0 * dt
                ty = player_y + ny_d * 215.0 * dt
                if not check_collision(tx, player_y, 10) and check_car_collision_for_ped(tx, player_y, 10.0) is None:
                    player_x = tx
                if not check_collision(player_x, ty, 10) and check_car_collision_for_ped(player_x, ty, 10.0) is None:
                    player_y = ty
                if touch_state["aim_pos"] is None:
                    player_angle = math.degrees(math.atan2(ny_d, nx_d)) + 90.0

            # Если машина сама наехала на стоящего игрока — жёстко выталкиваем наружу из кузова
            pushed_x, pushed_y = resolve_player_car_pushout(player_x, player_y, pad=10.0)
            if not check_collision(pushed_x, pushed_y, 10):
                player_x, player_y = pushed_x, pushed_y

            if (touch_state["fire_held"] or pygame.mouse.get_pressed()[0]) and WEAPONS[current_weapon_idx]["auto"]:
                aim_a = math.radians(player_angle - 90.0)
                if touch_state["aim_pos"] is not None:
                    ax, ay = touch_state["aim_pos"]
                    aim_a = math.atan2(ay - HEIGHT // 2, ax - WIDTH // 2)
                perform_primary_attack(aim_a)

        for b in bullets[:]:
            b["x"] += b["vx"] * dt
            b["y"] += b["vy"] * dt
            b["life"] -= dt
            if b["life"] <= 0 or check_collision(b["x"], b["y"], 3):
                if b.get("explosive"):
                    for c in cars[:]:
                        if not c.is_player and math.hypot(c.x - b["x"], c.y - b["y"]) < 78:
                            c.health -= 220
                bullets.remove(b)
                continue
            if b["from_player"]:
                hit = False
                for p in pedestrians[:]:
                    if math.hypot(p.x - b["x"], p.y - b["y"]) < 14:
                        p.hp -= b["damage"]
                        hit = True
                        if p.hp <= 0:
                            pedestrians.remove(p)
                            money += 75
                            add_wanted(45.0)
                        break
                if not hit:
                    for c in cars:
                        if c.state != "exploded" and point_in_car_obb(b["x"], b["y"], c, pad=4.0):
                            c.health -= b["damage"] * 0.5
                            hit = True
                            if c.is_police:
                                add_wanted(55.0)
                            if c.health <= 0:
                                c.state = "exploded"
                                money += 220
                                add_wanted(75.0)
                            break
                if hit:
                    bullets.remove(b)
            elif invuln_timer <= 0:
                target_x, target_y = (current_car.x, current_car.y) if (in_car and current_car) else (player_x, player_y)
                if math.hypot(target_x - b["x"], target_y - b["y"]) < 20:
                    if in_car and current_car and not current_car.is_tank:
                        current_car.health -= 4.0
                    elif not in_car:
                        health -= 8.0
                    bullets.remove(b)

        if health <= 0:
            game_over = True

    # --- РЕНДЕР ---
    cam_lerp = min(1.0, dt * 7.0)
    tx_look = math.sin(math.radians(player_angle)) * (current_car.speed * 0.2 if (in_car and current_car) else 0.0)
    ty_look = -math.cos(math.radians(player_angle)) * (current_car.speed * 0.2 if (in_car and current_car) else 0.0)
    cam_look_x += (tx_look - cam_look_x) * cam_lerp
    cam_look_y += (ty_look - cam_look_y) * cam_lerp
    camera_x = player_x - WIDTH // 2 + cam_look_x
    camera_y = player_y - HEIGHT // 2 + cam_look_y

    scx = int(math.floor(camera_x / CHUNK_PX)) - 1
    ecx = int(math.floor((camera_x + WIDTH) / CHUNK_PX)) + 1
    scy = int(math.floor(camera_y / CHUNK_PX)) - 1
    ecy = int(math.floor((camera_y + HEIGHT) / CHUNK_PX)) + 1

    for cy_i in range(scy, ecy + 1):
        for cx_i in range(scx, ecx + 1):
            screen.blit(_render_ground_chunk(cx_i, cy_i), (int(cx_i * CHUNK_PX - camera_x), int(cy_i * CHUNK_PX - camera_y)))

    draw_venues_world(camera_x, camera_y)

    for p in pedestrians:
        p.draw(camera_x, camera_y)
    for c in cars:
        c.draw(camera_x, camera_y)
    for b in bullets:
        pygame.draw.circle(screen, GOLD if b["from_player"] else RED, (int(b["x"] - camera_x), int(b["y"] - camera_y)), 4)

    if not in_car:
        px_s, py_s = int(player_x - camera_x), int(player_y - camera_y)
        pygame.draw.circle(screen, GOLD, (px_s, py_s), 9)
        rad_a = math.radians(player_angle - 90.0)
        pygame.draw.line(screen, GUN_STEEL, (px_s, py_s), (px_s + math.cos(rad_a) * 16, py_s + math.sin(rad_a) * 16), 4)

    st_bx = int(math.floor(camera_x / (grid_size * ROAD_PERIOD))) - 1
    en_bx = int(math.floor((camera_x + WIDTH) / (grid_size * ROAD_PERIOD))) + 1
    st_by = int(math.floor(camera_y / (grid_size * ROAD_PERIOD))) - 1
    en_by = int(math.floor((camera_y + HEIGHT) / (grid_size * ROAD_PERIOD))) + 1

    for bgy in range(st_by, en_by + 1):
        for bgx in range(st_bx, en_bx + 1):
            for ox, oy in ((3, 3), (-5, 3), (3, -5), (-5, -5)):
                bx = bgx * ROAD_PERIOD + ox
                by = bgy * ROAD_PERIOD + oy
                _, _, b_style = get_district_info(bx * grid_size, by * grid_size)
                b_surf = _get_block_houses_surface(bx, by, b_style)
                screen.blit(b_surf, (int(bx * grid_size - camera_x), int(by * grid_size - camera_y)))

    # --- HUD ---
    d_name, d_col, _ = get_district_info(player_x, player_y)
    screen.blit(font_small.render(d_name, True, d_col), (28, 16))
    screen.blit(font_small.render(f"HP {max(0, int(health))}  |  БРОНЯ {int(armor)}  |  НИТРО {int(nitro)}%", True, WHITE), (28, 42))

    m_surf = font_med.render(f"${money}", True, GREEN_GRASS)
    screen.blit(m_surf, (WIDTH - m_surf.get_width() - 28, 16))

    star_gap = max(10, int(round(13 * ui_scale))) + 6
    stars_w = 5 * star_gap + 10
    draw_wanted_stars(WIDTH - stars_w - 28, 56)

    w_surf = font_small.render(f"ОРУЖИЕ: {WEAPONS[current_weapon_idx]['name']}  |  FPS {int(smooth_fps)}", True, NEON_CYAN)
    screen.blit(w_surf, (WIDTH - w_surf.get_width() - 28, 86))

    near_v = get_nearest_venue(92.0)
    if near_v and not shop_modal_open:
        hint = font_small.render(f"Нажмите МАГАЗИН (или B), чтобы открыть {near_v['name']}", True, GOLD)
        screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 54))

    if hud_banner_timer > 0 and hud_banner_text:
        bn = font_small.render(hud_banner_text, True, GOLD)
        screen.blit(bn, (WIDTH // 2 - bn.get_width() // 2, 84))

    if settings["show_hud_extras"] and not big_map_open:
        rw, rh = max(170, int(round(220 * ui_scale))), max(125, int(round(160 * ui_scale)))
        draw_2d_map(24, HEIGHT - rh - 24, rw, rh, 760.0, full=False)

    if big_map_open:
        mr = get_big_map_rect()
        draw_2d_map(mr.x, mr.y, mr.w, mr.h, 1750.0, full=True)

    draw_touch_controls()
    mx_now, my_now = pygame.mouse.get_pos()
    draw_shop_modal(mx_now, my_now)

    if paused:
        draw_pause_menu(mx_now, my_now)
    elif game_over:
        g_txt = font_big.render("ПОГИБ", True, RED)
        screen.blit(g_txt, (WIDTH // 2 - g_txt.get_width() // 2, HEIGHT // 2 - 40))

    pygame.display.flip()

pygame.quit()
sys.exit()