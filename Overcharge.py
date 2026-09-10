import pygame, sys, random, math, os, json

# === Configuration ===
PLAYER_SIZE = 50
PLAYER_SPEED = 5
BULLET_SPEED = 10
BURST_SPEED = 20        # vitesse pour le tir rapide
MAX_LIFE = 5
MAX_AMMO = 10
RELOAD_TIME = 1000      # ms pour recharger 1 balle
BURST_HOLD_TIME = 3000  # ms pour déclencher le tir rapide
BONUS_SCALE = 50

# Couleurs
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
GRAY = (150, 150, 150)
YELLOW = (255, 255, 0)

pygame.init()

# --- Plein écran ---
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_width(), screen.get_height()
print("Taille écran :", WIDTH, "x", HEIGHT)


pygame.display.set_caption("Overcharge")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 30)

# --- Joueurs ---
player1 = pygame.Rect(100, HEIGHT // 2 - PLAYER_SIZE // 2, PLAYER_SIZE, PLAYER_SIZE)
player2 = pygame.Rect(WIDTH - 150, HEIGHT // 2 - PLAYER_SIZE // 2, PLAYER_SIZE, PLAYER_SIZE)

player1_img = pygame.image.load("player1.png").convert_alpha()
player2_img = pygame.image.load("player2.png").convert_alpha()

# On redimensionne pour que ça corresponde à PLAYER_SIZE
player1_img = pygame.transform.scale(player1_img, (PLAYER_SIZE, PLAYER_SIZE))
player2_img = pygame.transform.scale(player2_img, (PLAYER_SIZE, PLAYER_SIZE))


life1, life2 = MAX_LIFE, MAX_LIFE
screen_shake = 0

reverse1 = reverse2 = False
reverse_timer1 = reverse_timer2 = 0

speed1 = speed2 = False
speed_timer1 = speed_timer2 = 0

sword1 = sword2 = False
sword_timer1 = sword_timer2 = 0

shield1 = shield2 = False  # stocké (pas actif tant qu’on n’appuie pas)
shield_active1 = shield_active2 = False

double_shot1 = double_shot2 = False
double_timer1 = double_timer2 = 0

laser1 = laser2 = False
laser_timer1 = laser_timer2 = 0

# --- Balles et munitions ---
bullets1, bullets2 = [], []
ammo1, ammo2 = MAX_AMMO, MAX_AMMO
reload_timer1, reload_timer2 = 0, 0

# --- Statistiques de match ---
match_stats = {
    1: {"shots_fired": 0, "shots_hit": 0, "damage_dealt": 0, "bonuses_collected": 0, "abilities_used": 0},
    2: {"shots_fired": 0, "shots_hit": 0, "damage_dealt": 0, "bonuses_collected": 0, "abilities_used": 0}
}

# --- Tir maintenu ---
press_time1 = press_time2 = None
burst_fired1 = burst_fired2 = False

# --- Système Automatique de Fonds d'Arène ---
FONDS_DIR = "fonds"
os.makedirs(FONDS_DIR, exist_ok=True)

def scan_background_files():
    """Scanne le dossier 'fonds/' et renvoie un dictionnaire des fonds disponibles."""
    bg_dict = {}

    # Fonds procéduraux intégrés
    bg_dict["Grille Néon Cyber"] = {"type": "PROCEDURAL_GRID", "title": "Grille Néon Cyber"}
    bg_dict["Espace Étoilé"] = {"type": "PROCEDURAL_SPACE", "title": "Espace Étoilé"}
    bg_dict["Hexagones Sci-Fi"] = {"type": "PROCEDURAL_HEX", "title": "Hexagones Sci-Fi"}

    # Détection automatique de toutes les images du dossier 'fonds/'
    valid_exts = (".png", ".jpg", ".jpeg", ".bmp")
    if os.path.exists(FONDS_DIR):
        files = [f for f in os.listdir(FONDS_DIR) if f.lower().endswith(valid_exts)]
        for f in sorted(files):
            name_no_ext = os.path.splitext(f)[0].replace("_", " ").title()
            path = os.path.join(FONDS_DIR, f)
            
            key_full = f"{name_no_ext} (Grande Image)"
            bg_dict[key_full] = {
                "type": "FULL",
                "file": path,
                "title": key_full
            }

            key_pattern = f"{name_no_ext} (Motif Répété)"
            bg_dict[key_pattern] = {
                "type": "PATTERN",
                "file": path,
                "title": key_pattern,
                "tile_size": 140
            }

    return bg_dict

BACKGROUND_PRESETS = scan_background_files()
bg_surfaces_cache = {}
selected_bg_name = list(BACKGROUND_PRESETS.keys())[0] if BACKGROUND_PRESETS else "Grille Néon Cyber"

def generate_background_surface(bg_key):
    """Génère et met en cache la surface pleine résolution (WIDTH, HEIGHT) pour le fond spécifié."""
    global BACKGROUND_PRESETS
    if bg_key not in BACKGROUND_PRESETS:
        BACKGROUND_PRESETS = scan_background_files()

    if bg_key in bg_surfaces_cache:
        return bg_surfaces_cache[bg_key]

    bg_info = BACKGROUND_PRESETS.get(bg_key, list(BACKGROUND_PRESETS.values())[0])
    surf = pygame.Surface((WIDTH, HEIGHT))
    bg_type = bg_info.get("type", "FULL")

    if bg_type == "FULL":
        filepath = bg_info.get("file", "")
        if os.path.exists(filepath):
            try:
                img = pygame.image.load(filepath).convert()
                surf = pygame.transform.scale(img, (WIDTH, HEIGHT))
            except Exception:
                surf.fill((15, 15, 35))
        else:
            surf.fill((15, 15, 35))

    elif bg_type == "PATTERN":
        filepath = bg_info.get("file", "")
        tile_size = bg_info.get("tile_size", 140)
        if os.path.exists(filepath):
            try:
                tile_img = pygame.image.load(filepath).convert()
                tile_scaled = pygame.transform.scale(tile_img, (tile_size, tile_size))
                for x in range(0, WIDTH, tile_size):
                    for y in range(0, HEIGHT, tile_size):
                        surf.blit(tile_scaled, (x, y))
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 90))
                surf.blit(overlay, (0, 0))
            except Exception:
                surf.fill((20, 20, 40))
        else:
            surf.fill((20, 20, 40))

    elif bg_type == "PROCEDURAL_GRID":
        surf.fill((10, 12, 26))
        grid_size = 50
        for x in range(0, WIDTH, grid_size):
            pygame.draw.line(surf, (25, 35, 65), (x, 0), (x, HEIGHT), 1)
        for y in range(0, HEIGHT, grid_size):
            pygame.draw.line(surf, (25, 35, 65), (0, y), (WIDTH, y), 1)
        pygame.draw.line(surf, (0, 200, 255), (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 2)
        pygame.draw.line(surf, (255, 60, 150), (0, HEIGHT // 2), (WIDTH, HEIGHT // 2), 2)

    elif bg_type == "PROCEDURAL_SPACE":
        surf.fill((6, 6, 18))
        rng = random.Random(42)
        for _ in range(120):
            sx = rng.randint(0, WIDTH)
            sy = rng.randint(0, HEIGHT)
            s_radius = rng.randint(1, 3)
            s_bright = rng.randint(150, 255)
            s_color = (s_bright, s_bright, rng.randint(200, 255))
            pygame.draw.circle(surf, s_color, (sx, sy), s_radius)

    elif bg_type == "PROCEDURAL_HEX":
        surf.fill((14, 16, 32))
        hex_radius = 35
        for row in range(-1, HEIGHT // 40 + 2):
            for col in range(-1, WIDTH // 50 + 2):
                cx = col * 55 + (28 if row % 2 else 0)
                cy = row * 48
                pts = []
                for i in range(6):
                    angle_rad = math.pi / 180 * (60 * i + 30)
                    pts.append((cx + hex_radius * math.cos(angle_rad), cy + hex_radius * math.sin(angle_rad)))
                pygame.draw.polygon(surf, (25, 35, 60), pts, 1)

    bg_surfaces_cache[bg_key] = surf
    return surf

def set_active_background(bg_key):
    global selected_bg_name, current_bg_surface, BACKGROUND_PRESETS
    BACKGROUND_PRESETS = scan_background_files()
    if bg_key not in BACKGROUND_PRESETS:
        bg_key = list(BACKGROUND_PRESETS.keys())[0] if BACKGROUND_PRESETS else "Grille Néon Cyber"
    selected_bg_name = bg_key
    current_bg_surface = generate_background_surface(bg_key)

current_bg_surface = generate_background_surface(selected_bg_name)

# --- Système de Cartes & Éditeur ---
CUSTOM_MAPS_FILE = "custom_maps.json"

def load_custom_maps():
    if os.path.exists(CUSTOM_MAPS_FILE):
        try:
            with open(CUSTOM_MAPS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_custom_maps_file(maps_dict):
    try:
        with open(CUSTOM_MAPS_FILE, "w", encoding="utf-8") as f:
            json.dump(maps_dict, f, indent=4)
    except Exception as e:
        print("Erreur sauvegarde custom_maps.json:", e)

custom_maps = load_custom_maps()
selected_map_name = "Classique"

# --- Configuration Mode 1 Joueur VS IA ---
vs_ai_mode = False
ai_difficulty = "MOYEN"

AI_DIFFICULTY_SETTINGS = {
    "FACILE": {
        "align_y_tolerance": 55,
        "reaction_time": 350,
        "avoid_lava": False,
        "use_ability": False,
        "collect_bonuses": False,
        "speed_ratio": 0.75,
        "dodge_bullets": False
    },
    "MOYEN": {
        "align_y_tolerance": 30,
        "reaction_time": 180,
        "avoid_lava": True,
        "use_ability": True,
        "collect_bonuses": True,
        "speed_ratio": 0.9,
        "dodge_bullets": False
    },
    "DIFFICILE": {
        "align_y_tolerance": 12,
        "reaction_time": 60,
        "avoid_lava": True,
        "use_ability": True,
        "collect_bonuses": True,
        "speed_ratio": 1.0,
        "dodge_bullets": True
    },
    "CAUCHEMAR": {
        "align_y_tolerance": 4,
        "reaction_time": 0,
        "avoid_lava": True,
        "use_ability": True,
        "collect_bonuses": True,
        "speed_ratio": 1.1,
        "dodge_bullets": True
    }
}

class KeyWrapper:
    """Wrapper permettant de fusionner les touches physiques et virtuelles simulées par l'IA."""
    def __init__(self, real_keys, ai_keys):
        self.real_keys = real_keys
        self.ai_keys = ai_keys

    def __getitem__(self, item):
        if item in self.ai_keys:
            return self.ai_keys[item]
        return self.real_keys[item]

# --- Constantes IA nommées ---
AI_BULLET_DANGER_RANGE  = 650   # Portée max de détection balle menaçante (px)
AI_BULLET_HIT_MARGIN    = 16    # Marge verticale balle → corps du bot
AI_SHIELD_REFLEX_DIST   = 220   # Distance déclenchement bouclier réflexe (Cauchemar)
AI_BONUS_RUSH_SCORE     = 350   # Score max pour foncer vers un bonus
AI_BONUS_HP_LOW         = 3     # PV en dessous desquels prioriser les bonus vie
AI_OPTIMAL_X_MAX        = 400   # Distance X idéale max avant de s'approcher
AI_OPTIMAL_X_MIN        = 220   # Distance X idéale min avant de reculer
AI_NEAR_EDGE            = 120   # Marge bord d'écran
AI_CLOSE_RANGE          = 150   # Distance X trop proche → reculer
AI_CLOSE_EDGE           = 100   # Marge bord gauche/droit
AI_STUCK_FRAMES         = 20    # Frames immobiles avant urgence anti-blocage
AI_SHOCKWAVE_RANGE      = 650   # Portée onde de choc
AI_SHOCKWAVE_MIN_DIST   = 250   # Distance min déclenchement onde de choc
AI_SHOT_CD_CAUCHEMAR    = 200   # Cooldown tir Cauchemar (ms)
AI_SHOT_CD_DIFFICILE    = 350   # Cooldown tir Difficile (ms)
AI_SHOT_CD_DEFAULT      = 550   # Cooldown tir Facile/Moyen (ms)
AI_STRAFE_MIN_MS        = 500   # Durée min strafe vertical (ms)
AI_STRAFE_MAX_MS        = 900   # Durée max strafe vertical (ms)
AI_OBSTACLE_STEP        = 28    # Anticipation collision obstacles (px) — fixe, vitesse appliquée par le moteur

ai_last_shot_time       = 0
ai_last_decision_time   = 0     # Timestamp de la dernière décision complète (pour reaction_time)
ai_stuck_counter        = 0
ai_last_pos             = None
ai_strafe_dir           = 1
ai_strafe_timer         = 0
ai_is_aligned           = False
ai_target_last_y        = None

ai_target_move = {
    pygame.K_UP: False, pygame.K_DOWN: False,
    pygame.K_LEFT: False, pygame.K_RIGHT: False,
    pygame.K_RCTRL: False, pygame.K_l: False, pygame.K_p: False
}

# ── Sous-fonctions IA ────────────────────────────────────────────────────────

def _ai_select_target(bot, target, bonus_list, settings, life_bot, target_vy=0, difficulty_name="MOYEN"):
    """Choisit la position cible : joueur (avec tir d'anticipation si Difficile/Cauchemar) ou bonus prioritaire."""
    prio_bonus = None
    best_score = 9999
    if settings["collect_bonuses"] and bonus_list:
        for b in bonus_list:
            b_rect = b["rect"]
            dist = math.hypot(bot.centerx - b_rect.centerx, bot.centery - b_rect.centery)
            weight = 1.0
            if b["type"] == "life" and life_bot < AI_BONUS_HP_LOW:
                weight = 0.2
            elif b["type"] in ("shield", "armes", "laser"):
                weight = 0.4
            score = dist * weight
            if score < best_score:
                best_score = score
                prio_bonus = b_rect

    # Anticipation de la trajectoire verticale du joueur (Tir d'anticipation fluide)
    lead_factor = 0.70 if difficulty_name == "CAUCHEMAR" else 0.35 if difficulty_name == "DIFFICILE" else 0.0
    dist_x = abs(bot.centerx - target.centerx)
    bullet_travel_frames = dist_x / BULLET_SPEED
    predicted_y = target.centery + target_vy * bullet_travel_frames * lead_factor
    predicted_y = max(PLAYER_SIZE // 2, min(HEIGHT - PLAYER_SIZE // 2, predicted_y))

    target_x, target_y = target.centerx, int(predicted_y)
    if prio_bonus and (life_bot < AI_BONUS_HP_LOW or best_score < AI_BONUS_RUSH_SCORE):
        target_x, target_y = prio_bonus.centerx, prio_bonus.centery
    return target_x, target_y, prio_bonus, best_score, predicted_y

def _ai_detect_bullet_threat(bot, incoming_bullets):
    """Détecte la balle en trajectoire directe la plus proche, ou (None, 9999)."""
    incoming_threat = None
    closest_dist_x = 9999
    for b in incoming_bullets:
        b_rect = b["rect"]
        vx = b.get("vx", 10)
        moving_toward = (vx > 0 and b_rect.centerx < bot.centerx) or \
                        (vx < 0 and b_rect.centerx > bot.centerx)
        if moving_toward:
            dist_x = abs(b_rect.centerx - bot.centerx)
            dist_y = abs(b_rect.centery - bot.centery)
            if dist_y < PLAYER_SIZE // 2 + AI_BULLET_HIT_MARGIN and dist_x < AI_BULLET_DANGER_RANGE:
                if dist_x < closest_dist_x:
                    closest_dist_x = dist_x
                    incoming_threat = b
    return incoming_threat, closest_dist_x

def _ai_compute_movement(bot, target_x, target_y, prio_bonus, incoming_threat, settings,
                         difficulty_name, shield_bot, closest_dist_x, keys_out):
    """Calcule desired_dx / desired_dy selon la tactique courante."""
    global ai_strafe_dir, ai_strafe_timer, ai_is_aligned, sword1, sword2
    now = pygame.time.get_ticks()
    desired_dx = 0
    desired_dy = 0

    if incoming_threat:
        ai_is_aligned = False
        desired_dy = -1 if bot.centery < incoming_threat["rect"].centery else 1
        if shield_bot and closest_dist_x < 450:
            keys_out[pygame.K_p] = True
    else:
        y_diff = target_y - bot.centery
        abs_y = abs(y_diff)
        align_tol = settings["align_y_tolerance"]

        # Hystérésis d'alignement pour éliminer le tremblement haute fréquence :
        # - Ne perd le statut aligné que si l'écart dépasse (align_tol + 24px)
        if abs_y > align_tol + 24:
            ai_is_aligned = False
        # - Entre en alignement dès que l'écart est <= align_tol
        elif abs_y <= align_tol:
            ai_is_aligned = True

        if ai_is_aligned:
            # Deadzone : immobile verticalement si très proche (<= 12px) pour bloquer l'overshoot 60Hz
            if abs_y <= 12:
                desired_dy = 0
            else:
                desired_dy = 1 if y_diff > 0 else -1
        else:
            desired_dy = 1 if y_diff > 0 else -1

    x_diff = target_x - bot.centerx
    opponent_has_sword = sword1 if bot == player2 else sword2

    if opponent_has_sword and abs(x_diff) < 450:
        # Fuite OBLIGATOIRE : ne pas laisser l'adversaire avec l'épée approcher !
        desired_dx = -1 if x_diff > 0 else 1
        ai_is_aligned = False
    elif prio_bonus:
        if abs(x_diff) > 15:
            desired_dx = 1 if x_diff > 0 else -1
    else:
        if x_diff > AI_OPTIMAL_X_MAX:
            desired_dx = 1
        elif x_diff < AI_OPTIMAL_X_MIN and bot.x < WIDTH - AI_NEAR_EDGE:
            desired_dx = 1
        elif abs(x_diff) < AI_CLOSE_RANGE and bot.x > AI_CLOSE_EDGE:
            desired_dx = -1
        # Sinon : rester en place sur X → plus de micro-oscillation robotique

    return desired_dx, desired_dy

def _ai_avoid_obstacles(bot, desired_dx, desired_dy, walls, lava_blocks, settings):
    """Annule les directions qui causent une collision avec un mur ou de la lave."""
    step = AI_OBSTACLE_STEP
    if settings["avoid_lava"]:
        if desired_dy != 0:
            test_y = bot.copy()
            test_y.y += desired_dy * step
            if any(test_y.colliderect(l.inflate(16, 16)) for l in lava_blocks) or \
               any(test_y.colliderect(w) for w in walls):
                desired_dy = 0
                if desired_dx == 0:
                    desired_dx = 1 if bot.centerx < WIDTH // 2 else -1
        if desired_dx != 0:
            test_x = bot.copy()
            test_x.x += desired_dx * step
            if any(test_x.colliderect(l.inflate(16, 16)) for l in lava_blocks) or \
               any(test_x.colliderect(w) for w in walls):
                desired_dx = 0
                if desired_dy == 0:
                    desired_dy = 1 if bot.centery < HEIGHT // 2 else -1
    return desired_dx, desired_dy

# ── Fonction principale IA ───────────────────────────────────────────────────

def update_tactical_ai(bot, target, walls, lava_blocks, bonus_list, difficulty_name, safe_rect=None):
    global ai_last_shot_time, ai_last_decision_time, ai_target_move
    global life1, life2, index2, ability_cooldown2, ammo2, player2_max_health
    global ai_stuck_counter, ai_last_pos, ai_target_last_y
    global player1_invisible, player2_invisible
    global shield2, shield_active2, sword1, sword2, bullets1, bullets2

    now = pygame.time.get_ticks()
    settings = AI_DIFFICULTY_SETTINGS.get(difficulty_name, AI_DIFFICULTY_SETTINGS["MOYEN"])
    reaction_time = settings["reaction_time"]

    keys_out = {
        pygame.K_UP: False, pygame.K_DOWN: False,
        pygame.K_LEFT: False, pygame.K_RIGHT: False,
        pygame.K_RCTRL: False, pygame.K_l: False, pygame.K_p: False
    }

    # --- 0. URGENCE ZONE RÉTRÉCIE (Sudden Death) — ignore le temps de réaction ---
    if safe_rect:
        safe_margin = safe_rect.inflate(-40, -40)
        if not safe_margin.contains(bot):
            desired_dx = desired_dy = 0
            if bot.centerx < safe_rect.centerx - 20: desired_dx = 1
            elif bot.centerx > safe_rect.centerx + 20: desired_dx = -1
            if bot.centery < safe_rect.centery - 20: desired_dy = 1
            elif bot.centery > safe_rect.centery + 20: desired_dy = -1
            if desired_dy < 0: keys_out[pygame.K_UP] = True
            elif desired_dy > 0: keys_out[pygame.K_DOWN] = True
            if desired_dx < 0: keys_out[pygame.K_LEFT] = True
            elif desired_dx > 0: keys_out[pygame.K_RIGHT] = True
            ai_target_move = keys_out
            return keys_out

    # --- TEMPS DE RÉACTION : rejouer la dernière décision pendant reaction_time ms ---
    if reaction_time > 0 and (now - ai_last_decision_time) < reaction_time:
        keys_out.update({k: v for k, v in ai_target_move.items()
                         if k in (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT)})
        # Les tirs sont toujours recalculés (pas bloqués par le temps de réaction)
        target_is_invisible = player1_invisible if bot == player2 else player2_invisible
        if not target_is_invisible and ammo2 > 0:
            y_dist = abs(bot.centery - target.centery)
            align_tol = settings["align_y_tolerance"]
            shot_cd = (AI_SHOT_CD_CAUCHEMAR if difficulty_name == "CAUCHEMAR"
                       else AI_SHOT_CD_DIFFICILE if difficulty_name == "DIFFICILE"
                       else AI_SHOT_CD_DEFAULT)
            if y_dist <= align_tol + 20 and now - ai_last_shot_time > shot_cd:
                keys_out[pygame.K_RCTRL] = True
                ai_last_shot_time = now
        return keys_out

    # ── Calcul vélocité du joueur pour l'anticipation ─────────────────────────
    if ai_target_last_y is None:
        target_vy = 0
    else:
        target_vy = target.centery - ai_target_last_y
    ai_target_last_y = target.centery

    # ── Nouvelle décision de mouvement ──────────────────────────────────────
    ai_last_decision_time = now
    target_is_invisible = player1_invisible if bot == player2 else player2_invisible
    align_tol = settings["align_y_tolerance"]

    # --- 0.5. DÉTECTION BALLE MENAÇANTE ---
    incoming_bullets = bullets1 if bot == player2 else bullets2
    if settings.get("dodge_bullets", False) and incoming_bullets:
        incoming_threat, closest_dist_x = _ai_detect_bullet_threat(bot, incoming_bullets)
    else:
        incoming_threat, closest_dist_x = None, 9999

    # --- 1. SÉLECTION CIBLE (avec prédiction de trajectoire) ---
    if target_is_invisible:
        prio_bonus = None
        if settings["collect_bonuses"] and bonus_list:
            _, _, prio_bonus, _, _ = _ai_select_target(bot, target, bonus_list, settings, life2, target_vy, difficulty_name)
        target_x = prio_bonus.centerx if prio_bonus else bot.centerx
        target_y = prio_bonus.centery if prio_bonus else bot.centery
        predicted_y = target_y
    else:
        target_x, target_y, prio_bonus, _, predicted_y = _ai_select_target(bot, target, bonus_list, settings, life2, target_vy, difficulty_name)

    # --- 2. CALCUL DÉPLACEMENT ---
    desired_dx, desired_dy = _ai_compute_movement(
        bot, target_x, target_y, prio_bonus,
        incoming_threat, settings, difficulty_name, shield2, closest_dist_x, keys_out
    )

    # --- 3. ANTI-BLOCAGE ---
    current_pos = (bot.x, bot.y)
    if ai_last_pos and current_pos == ai_last_pos and (desired_dx != 0 or desired_dy != 0):
        ai_stuck_counter += 1
    else:
        ai_stuck_counter = 0
    ai_last_pos = current_pos
    if ai_stuck_counter > AI_STUCK_FRAMES:
        desired_dy = random.choice([-1, 1])
        desired_dx = random.choice([-1, 1])

    # --- 4. ÉVITEMENT OBSTACLES ---
    desired_dx, desired_dy = _ai_avoid_obstacles(bot, desired_dx, desired_dy, walls, lava_blocks, settings)

    if desired_dy < 0: keys_out[pygame.K_UP] = True
    elif desired_dy > 0: keys_out[pygame.K_DOWN] = True
    if desired_dx < 0: keys_out[pygame.K_LEFT] = True
    elif desired_dx > 0: keys_out[pygame.K_RIGHT] = True

    # --- 5. TIRS & CAPACITÉS ---
    if not target_is_invisible:
        y_dist = abs(bot.centery - predicted_y)
        bullet_line = pygame.Rect(
            min(bot.centerx, target.centerx),
            bot.centery - 6,
            abs(bot.centerx - target.centerx),
            12
        )
        has_line_of_sight = not any(bullet_line.colliderect(w) for w in walls)

        shot_cd = (AI_SHOT_CD_CAUCHEMAR if difficulty_name == "CAUCHEMAR"
                   else AI_SHOT_CD_DIFFICILE if difficulty_name == "DIFFICILE"
                   else AI_SHOT_CD_DEFAULT)
        if y_dist <= align_tol + 20 and has_line_of_sight and ammo2 > 0:
            if now - ai_last_shot_time > shot_cd:
                keys_out[pygame.K_RCTRL] = True
                ai_last_shot_time = now

        # --- Activation du bouclier stocké (ramassé via bonus) ---
        if shield2 and not shield_active2:
            if incoming_threat and closest_dist_x < 450:
                keys_out[pygame.K_p] = True
            elif life2 <= 1 and y_dist <= align_tol + 40:
                keys_out[pygame.K_p] = True
            elif settings["use_ability"] and y_dist <= align_tol + 20 and has_line_of_sight:
                keys_out[pygame.K_p] = True

        # --- Activation des capacités de classe selon l'index2 ---
        if settings["use_ability"] and ability_cooldown2 <= 0:
            if index2 == 1:  # Creeper vert : bouclier léger
                if life2 <= 2 or len(bullets1) > 2 or (has_line_of_sight and y_dist <= align_tol + 30):
                    keys_out[pygame.K_l] = True
                    keys_out[pygame.K_p] = True

            elif index2 == 2:  # Futuriste bleu : téléportation 180px
                dist_to_player = math.hypot(bot.centerx - target.centerx, bot.centery - target.centery)
                opponent_has_sword = sword1 if bot == player2 else sword2

                # OBLIGATOIRE : Si l'adversaire a l'épée et s'approche (dist < 350px), téléportation de fuite immédiate !
                if opponent_has_sword and dist_to_player < 350:
                    keys_out[pygame.K_l] = True
                elif incoming_threat and closest_dist_x < 220:
                    keys_out[pygame.K_l] = True
                elif safe_rect and not safe_rect.contains(bot):
                    keys_out[pygame.K_l] = True
                elif life1 <= 1 and dist_to_player < 300:
                    keys_out[pygame.K_l] = True

            elif index2 == 4:  # Creeper rose : soin léger (+2 HP)
                if life2 <= player2_max_health - 2:
                    keys_out[pygame.K_l] = True

            elif index2 == 5:  # Futuriste rouge : double tir (3s)
                if has_line_of_sight and y_dist <= align_tol + 30 and ammo2 >= 2:
                    keys_out[pygame.K_l] = True

            elif index2 == 6:  # Ninja noir : invisibilité (3s)
                dist_to_target = math.hypot(bot.centerx - target.centerx, bot.centery - target.centery)
                if dist_to_target < 450 or life2 <= 2:
                    keys_out[pygame.K_l] = True

            elif index2 == 7:  # Soldat : onde de choc
                dx = target.centerx - bot.centerx
                dy = target.centery - bot.centery
                dist = math.hypot(dx, dy)
                if dist < AI_SHOCKWAVE_RANGE:
                    push_dist = min(450, (AI_SHOCKWAVE_RANGE - dist) * 0.9)
                    proj_x = target.centerx + (dx / max(1, dist)) * push_dist
                    proj_y = target.centery + (dy / max(1, dist)) * push_dist
                    proj_rect = pygame.Rect(proj_x - 20, proj_y - 20, 40, 40)
                    if any(proj_rect.colliderect(l) for l in lava_blocks) or dist < AI_SHOCKWAVE_MIN_DIST:
                        keys_out[pygame.K_l] = True

    ai_target_move = keys_out
    return keys_out


def get_preset_maps():
    return {
        "Classique": [
            [WIDTH // 2 - 100, 60, 100, HEIGHT // 2 - 50],
            [WIDTH // 2 + 100, HEIGHT // 2 - 50, 100, HEIGHT // 2 - 50]
        ],
        "Croix Centrale": [
            [WIDTH // 2 - 50, HEIGHT // 2 - 140, 100, 280],
            [WIDTH // 2 - 180, HEIGHT // 2 - 40, 360, 80]
        ],
        "4 Piliers": [
            [WIDTH // 4 - 45, HEIGHT // 4 - 45, 90, 90],
            [WIDTH // 4 - 45, 3 * HEIGHT // 4 - 45, 90, 90],
            [3 * WIDTH // 4 - 45, HEIGHT // 4 - 45, 90, 90],
            [3 * WIDTH // 4 - 45, 3 * HEIGHT // 4 - 45, 90, 90]
        ],
        "Labyrinthe": [
            [WIDTH // 4, 120, 40, HEIGHT // 2],
            [3 * WIDTH // 4 - 40, HEIGHT // 2 - 120, 40, HEIGHT // 2],
            [WIDTH // 2 - 120, HEIGHT // 2 - 20, 240, 40]
        ],
        "Champ Ouvert": []
    }

walls = []
lava_blocks = []
player1_knockback = [0.0, 0.0]
player2_knockback = [0.0, 0.0]

MAP_WEATHER_MODES = ["AUCUN", "PLUIE Néon", "CENDRES Lave", "BROUILLARD Plasma", "NEIGE Cyber"]
current_map_weather = "AUCUN"
weather_particles = []

def init_map_weather_particles(weather_type):
    """Initialise le système de particules météo d'ambiance pour la carte."""
    global weather_particles
    weather_particles = []

    if weather_type == "AUCUN":
        return

    count = 90 if weather_type == "PLUIE Néon" else (60 if weather_type in ("CENDRES Lave", "NEIGE Cyber") else 25)
    for _ in range(count):
        if weather_type == "PLUIE Néon":
            weather_particles.append({
                "x": random.randint(0, WIDTH),
                "y": random.randint(-HEIGHT, HEIGHT),
                "speed": random.uniform(14, 22),
                "length": random.randint(15, 30),
                "color": random.choice([(0, 240, 255), (255, 0, 220), (0, 200, 255)]),
                "alpha": random.randint(140, 240)
            })
        elif weather_type == "CENDRES Lave":
            weather_particles.append({
                "x": random.randint(0, WIDTH),
                "y": random.randint(0, HEIGHT),
                "vy": random.uniform(-0.8, -2.2),
                "vx": random.uniform(-0.4, 0.4),
                "size": random.randint(2, 5),
                "phase": random.uniform(0, math.pi * 2),
                "color": random.choice([(255, 120, 0), (255, 60, 0), (255, 200, 40)]),
                "alpha": random.randint(120, 230)
            })
        elif weather_type == "BROUILLARD Plasma":
            weather_particles.append({
                "x": random.randint(-200, WIDTH),
                "y": random.randint(50, HEIGHT - 50),
                "vx": random.uniform(0.3, 0.9),
                "radius": random.randint(90, 180),
                "color": random.choice([(0, 180, 255), (180, 0, 255), (0, 255, 200)]),
                "alpha": random.randint(20, 45)
            })
        elif weather_type == "NEIGE Cyber":
            weather_particles.append({
                "x": random.randint(0, WIDTH),
                "y": random.randint(-HEIGHT, HEIGHT),
                "speed": random.uniform(1.2, 3.0),
                "drift_phase": random.uniform(0, math.pi * 2),
                "size": random.randint(3, 7),
                "color": random.choice([(200, 240, 255), (150, 220, 255), (255, 255, 255)]),
                "alpha": random.randint(150, 230)
            })

def draw_map_weather():
    """Dessine et met à jour les effets météo d'ambiance de la carte."""
    global weather_particles, current_map_weather
    if current_map_weather == "AUCUN" or not weather_particles:
        return

    now = pygame.time.get_ticks()

    if current_map_weather == "PLUIE Néon":
        for p in weather_particles:
            p["y"] += p["speed"]
            p["x"] += 1.5
            if p["y"] > HEIGHT:
                p["y"] = random.randint(-40, -10)
                p["x"] = random.randint(-100, WIDTH)

            surf = pygame.Surface((3, p["length"]), pygame.SRCALPHA)
            surf.fill((*p["color"], p["alpha"]))
            screen.blit(surf, (int(p["x"]), int(p["y"])))

    elif current_map_weather == "CENDRES Lave":
        for p in weather_particles:
            p["y"] += p["vy"]
            p["x"] += math.sin(now * 0.003 + p["phase"]) * 0.6
            if p["y"] < -10:
                p["y"] = HEIGHT + random.randint(5, 30)
                p["x"] = random.randint(0, WIDTH)

            glow_size = p["size"] + 3
            surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*p["color"], int(p["alpha"] * 0.4)), (glow_size, glow_size), glow_size)
            pygame.draw.circle(surf, (255, 255, 200, p["alpha"]), (glow_size, glow_size), p["size"])
            screen.blit(surf, (int(p["x"]) - glow_size, int(p["y"]) - glow_size))

    elif current_map_weather == "BROUILLARD Plasma":
        for p in weather_particles:
            p["x"] += p["vx"]
            if p["x"] - p["radius"] > WIDTH:
                p["x"] = -p["radius"] * 2
                p["y"] = random.randint(50, HEIGHT - 50)

            surf = pygame.Surface((p["radius"] * 2, p["radius"] * 2), pygame.SRCALPHA)
            pulse_alpha = int(p["alpha"] + math.sin(now * 0.002 + p["x"]) * 8)
            pygame.draw.circle(surf, (*p["color"], max(5, pulse_alpha)), (p["radius"], p["radius"]), p["radius"])
            screen.blit(surf, (int(p["x"]) - p["radius"], int(p["y"]) - p["radius"]))

    elif current_map_weather == "NEIGE Cyber":
        for p in weather_particles:
            p["y"] += p["speed"]
            p["x"] += math.sin(now * 0.002 + p["drift_phase"]) * 1.2
            if p["y"] > HEIGHT:
                p["y"] = random.randint(-30, -5)
                p["x"] = random.randint(0, WIDTH)

            surf = pygame.Surface((p["size"] * 2, p["size"] * 2), pygame.SRCALPHA)
            pygame.draw.rect(surf, (*p["color"], p["alpha"]), (0, 0, p["size"], p["size"]))
            screen.blit(surf, (int(p["x"]), int(p["y"])))

def apply_map(map_name=None):
    global walls, lava_blocks, selected_map_name, BACKGROUND_PRESETS
    global player1_knockback, player2_knockback, current_map_weather
    player1_knockback = [0.0, 0.0]
    player2_knockback = [0.0, 0.0]
    BACKGROUND_PRESETS = scan_background_files()
    if map_name is None:
        map_name = selected_map_name

    presets = get_preset_maps()
    all_maps = {**presets, **custom_maps}

    chosen_name = map_name
    if map_name == "Aleatoire" or map_name not in all_maps:
        keys = list(all_maps.keys())
        chosen_name = random.choice(keys) if keys else "Classique"

    map_data = all_maps.get(chosen_name, presets["Classique"])
    lava_data_list = []
    weather_choice = "AUCUN"

    if isinstance(map_data, dict):
        rect_data_list = map_data.get("walls", [])
        lava_data_list = map_data.get("lava", [])
        bg_choice = map_data.get("bg", selected_bg_name)
        weather_choice = map_data.get("weather", "AUCUN")
        set_active_background(bg_choice)
    else:
        rect_data_list = map_data
        fallback_keys = list(BACKGROUND_PRESETS.keys())
        default_bg = fallback_keys[0] if fallback_keys else "Grille Néon Cyber"
        preset_bgs = {
            "Classique": "Fond Spatial (Grande Image)" if "Fond Spatial (Grande Image)" in BACKGROUND_PRESETS else default_bg,
            "Croix Centrale": "Grille Cyber (Grande Image)" if "Grille Cyber (Grande Image)" in BACKGROUND_PRESETS else default_bg,
            "4 Piliers": "Grille Néon Cyber",
            "Labyrinthe": "Arene Sombre (Grande Image)" if "Arene Sombre (Grande Image)" in BACKGROUND_PRESETS else default_bg,
            "Champ Ouvert": "Espace Étoilé"
        }
        preset_weathers = {
            "Classique": "PLUIE Néon",
            "Croix Centrale": "BROUILLARD Plasma",
            "4 Piliers": "CENDRES Lave",
            "Labyrinthe": "NEIGE Cyber",
            "Champ Ouvert": "AUCUN"
        }
        set_active_background(preset_bgs.get(chosen_name, default_bg))
        weather_choice = preset_weathers.get(chosen_name, "AUCUN")

    walls = [pygame.Rect(r[0], r[1], r[2], r[3]) for r in rect_data_list]
    lava_blocks = [pygame.Rect(r[0], r[1], r[2], r[3]) for r in lava_data_list]
    current_map_weather = weather_choice
    init_map_weather_particles(current_map_weather)

def draw_lava_blocks(surface):
    """Dessine les blocs de lave sous forme de surface fluide fusionnée (Connected Textures)."""
    if not lava_blocks:
        return
    now = pygame.time.get_ticks()
    pulse = math.sin(now * 0.005) * 20
    base_col = (max(0, min(255, 220 + int(pulse))), 50, 0)
    glow_col = (255, max(0, min(255, 130 + int(pulse * 2))), 0)
    border_col = (255, 210, 40)

    lava_coords = {(l_rect.x // 40, l_rect.y // 40) for l_rect in lava_blocks}

    for l_rect in lava_blocks:
        rx, ry = l_rect.x, l_rect.y
        c, r = rx // 40, ry // 40

        # Remplissage du fond de lave
        pygame.draw.rect(surface, base_col, l_rect)

        # Fond interne fusionné avec les voisins
        pad_top = 0 if (c, r - 1) in lava_coords else 4
        pad_bottom = 0 if (c, r + 1) in lava_coords else 4
        pad_left = 0 if (c - 1, r) in lava_coords else 4
        pad_right = 0 if (c + 1, r) in lava_coords else 4

        w = l_rect.width - (pad_left + pad_right)
        h = l_rect.height - (pad_top + pad_bottom)
        if w > 0 and h > 0:
            inner_rect = pygame.Rect(rx + pad_left, ry + pad_top, w, h)
            pygame.draw.rect(surface, glow_col, inner_rect)

        # Contours extérieurs fusionnés (seulement si le voisin n'est pas de la lave)
        if (c, r - 1) not in lava_coords:
            pygame.draw.line(surface, border_col, (rx, ry), (rx + 40, ry), 2)
        if (c, r + 1) not in lava_coords:
            pygame.draw.line(surface, border_col, (rx, ry + 40), (rx + 40, ry + 40), 2)
        if (c - 1, r) not in lava_coords:
            pygame.draw.line(surface, border_col, (rx, ry), (rx, ry + 40), 2)
        if (c + 1, r) not in lava_coords:
            pygame.draw.line(surface, border_col, (rx + 40, ry), (rx + 40, ry + 40), 2)

        # Particules d'étincelles
        if random.random() < 0.12:
            px = random.randint(rx, rx + 40)
            py = random.randint(ry, ry + 40)
            particles.append({
                "x": px, "y": py,
                "vx": random.uniform(-0.5, 0.5), "vy": random.uniform(-1.5, -0.4),
                "size": random.randint(2, 4), "color": (255, random.randint(120, 240), 0),
                "lifetime": random.randint(10, 20)
            })

apply_map("Classique")

# --- Bonus ---
bonus_list = []
BONUS_SIZE = 30
bonus_timer = 0

# === Chargement des textures ===
heart_img = pygame.image.load("coeur.png").convert_alpha()
ammo_img = pygame.image.load("munitions.png").convert_alpha()
reverse_img = pygame.image.load("changement.png").convert_alpha()
speed_img = pygame.image.load("speed.png").convert_alpha()
sword_img = pygame.image.load("épée.png").convert_alpha()
shield_img = pygame.image.load("bouclier.png").convert_alpha()
armes_img = pygame.image.load("armes.png").convert_alpha()
laser_img = pygame.image.load("laser.png").convert_alpha()

armes_bonus = pygame.transform.scale(armes_img, (BONUS_SIZE, BONUS_SIZE))
reverse_bonus = pygame.transform.scale(reverse_img, (BONUS_SIZE, BONUS_SIZE))
speed_bonus = pygame.transform.scale(speed_img, (BONUS_SIZE, BONUS_SIZE))
sword_bonus = pygame.transform.scale(sword_img, (BONUS_SIZE, BONUS_SIZE))
shield_bonus = pygame.transform.scale(shield_img, (BONUS_SIZE, BONUS_SIZE))
laser_bonus = pygame.transform.scale(laser_img, (BONUS_SIZE, BONUS_SIZE))

swap_img = pygame.image.load("swap.png").convert_alpha()

swap_bonus = pygame.transform.scale(swap_img, (BONUS_SIZE, BONUS_SIZE))

# === Images de balles ===
bullet_img = pygame.image.load("balle_classique.png").convert_alpha()
burst_img = pygame.image.load("balle_puissante.png").convert_alpha()

# On les redimensionnera au moment du tir pour s’adapter automatiquement


# Redimensionner pour les bonus
heart_bonus = pygame.transform.scale(heart_img, (BONUS_SIZE, BONUS_SIZE))
ammo_bonus = pygame.transform.scale(ammo_img, (BONUS_SIZE, BONUS_SIZE))

# Redimensionner pour l'interface des vies
HEART_UI_SIZE = 40
heart_ui = pygame.transform.scale(heart_img, (HEART_UI_SIZE, HEART_UI_SIZE))

# Charger et redimensionner l'image de fond
background = pygame.image.load("fond_map.jpg").convert()
background = pygame.transform.scale(background, (WIDTH, HEIGHT))


# Charger et redimensionner l'image de fond
background_2 = pygame.image.load("00322.jpg").convert()
background_2 = pygame.transform.scale(background_2, (WIDTH, HEIGHT))

# Avant la boucle principale
wall_img_original = pygame.image.load("wall.webp").convert_alpha()  # Charge l'image une seule fois


# Initialisation du mixer
pygame.mixer.init()

# Sons
shot_sound = pygame.mixer.Sound("sounds/shot.mp3")        # tir classique
burst_sound = pygame.mixer.Sound("sounds/burst.mp3")      # tir puissant / burst
laser_sound = pygame.mixer.Sound("sounds/laser.ogg")      # tir laser
sword_sound = pygame.mixer.Sound("sounds/sword.mp3")      # attaque épée
shield_sound = pygame.mixer.Sound("sounds/shield.mp3")      # protection bouclié

menu_music_list = [
    "sounds/lost.wav",
    "sounds/looking.wav",
    "sounds/ride.wav",
    "sounds/empire.wav",
    "sounds/fire.wav",
    "sounds/glass.wav",
    "sounds/huntar.wav",
    "sounds/kygo.wav",
    "sounds/lola.wav",
    "sounds/adv.mp3",
    "sounds/feet.mp3"
]

current_track_index = random.randint(0, len(menu_music_list)-1)

def play_menu_music():
    global current_track_index
    if not pygame.mixer.music.get_busy():
        pygame.mixer.music.load(menu_music_list[current_track_index])
        pygame.mixer.music.play()  # sans boucle infinie

def update_menu_music():
    global current_track_index
    if not pygame.mixer.music.get_busy():
        next_index = current_track_index
        while next_index == current_track_index:  # éviter répétition immédiate
            next_index = random.randint(0, len(menu_music_list)-1)
        current_track_index = next_index
        pygame.mixer.music.load(menu_music_list[current_track_index])
        pygame.mixer.music.play()


# --- Halo bouclier actif amélioré ---
def draw_shield(player, time):
    """Dessine un halo pulsant autour du joueur."""
    pulse = 5 * math.sin(time * 0.01)  # taille qui pulse
    radius = PLAYER_SIZE + 15 + int(pulse)
    color = (0, 200, 255)  # bleu électrique
    pygame.draw.circle(screen, color, player.center, radius, 4)

    # particules scintillantes
    for _ in range(5):
        angle = random.uniform(0, 2*math.pi)
        dist = random.randint(radius-5, radius+5)
        x = int(player.centerx + math.cos(angle)*dist)
        y = int(player.centery + math.sin(angle)*dist)
        pygame.draw.circle(screen, color, (x, y), 2)

def spawn_bonus():
    """Fait apparaître un bonus à une position aléatoire, évitant murs et joueurs."""
    max_attempts = 100  # plus d'essais pour trouver un emplacement libre

    for _ in range(max_attempts):
        x = random.randint(50, WIDTH - 50 - BONUS_SIZE)
        y = random.randint(50, HEIGHT - 50 - BONUS_SIZE)
        rect = pygame.Rect(x, y, BONUS_SIZE, BONUS_SIZE)

        # Éviter collision avec joueurs
        if rect.colliderect(player1) or rect.colliderect(player2):
            continue

        # Éviter collision avec murs (légèrement réduit pour faciliter le spawn)
        if any(rect.colliderect(w.inflate(-5, -5)) for w in walls):
            continue

        # Éviter collision avec la lave (les bonus ne doivent pas spawner dans la lave)
        if any(rect.colliderect(l_rect) for l_rect in lava_blocks):
            continue

        # Types de bonus et probabilités
        types = ["ammo", "life", "reverse", "speed", "sword", "shield", "armes", "swap", "laser"]
        weights = [25, 15, 10, 10, 10, 10, 10, 5, 5]

        typ = random.choices(types, weights=weights)[0]

        bonus_list.append({
            "rect": rect,
            "type": typ,
            "glow_phase": random.uniform(0, 2 * math.pi),
            "particles": []
        })
        print("Bonus spawned:", typ, "at", x, y)  # debug
        break
    else:
        print("Impossible de spawn un bonus après", max_attempts, "essais")



def create_blue_explosion(x, y):
    """Explosion de particules bleues quand le shield est détruit."""
    for _ in range(25):
        angle = random.uniform(0, 2*math.pi)
        speed = random.uniform(2, 5)
        size = random.randint(3, 6)
        lifetime = random.randint(20, 40)
        particles.append({
            "x": x,
            "y": y,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "size": size,
            "color": (50, 150, 255),
            "lifetime": lifetime,
            "shrink": 0.95,
            "gravity": 0.05
        })



def draw_bonuses():
    """Dessine les bonus avec glow et particules flottantes."""
    for b in bonus_list:
        # --- Glow clignotant ---
        glow_strength = 128 + int(127 * math.sin(pygame.time.get_ticks()/300 + b["glow_phase"]))
        glow_surf = pygame.Surface((BONUS_SIZE*2, BONUS_SIZE*2), pygame.SRCALPHA)

        # Couleur du glow selon le type de bonus
        if b["type"] == "life":
            color = (255, 100, 100, glow_strength)
        elif b["type"] == "ammo":
            color = (255, 255, 100, glow_strength)
        elif b["type"] == "reverse":
            color = (150, 0, 255, glow_strength)
        elif b["type"] == "speed":
            color = (0, 255, 255, glow_strength)
        elif b["type"] == "sword":
            color = (255, 150, 0, glow_strength)
        elif b["type"] == "shield":
            color = (0, 150, 255, glow_strength)
        elif b["type"] == "armes":
            color = (0, 150, 255, glow_strength)
        elif b["type"] == "swap":
            color = (255, 0, 150, glow_strength)  # rose violacé pour swap
        elif b["type"] == "laser":
            color = (0, 255, 255, glow_strength)  # rose violacé pour swap

        else:
            color = (255, 255, 255, glow_strength)  # fallback

        pygame.draw.ellipse(glow_surf, color, (0, 0, BONUS_SIZE*2, BONUS_SIZE*2))
        screen.blit(glow_surf, (b["rect"].x - BONUS_SIZE//2, b["rect"].y - BONUS_SIZE//2))

        # --- Bonus principal ---
        if b["type"] == "life":
            img = heart_bonus
        elif b["type"] == "ammo":
            img = ammo_bonus
        elif b["type"] == "reverse":
            img = reverse_bonus
        elif b["type"] == "speed":
            img = speed_bonus
        elif b["type"] == "sword":
            img = sword_bonus
        elif b["type"] == "shield":
            img = shield_bonus
        elif b["type"] == "armes":
            img = armes_bonus
        elif b["type"] == "swap":
            img = swap_bonus
        elif b["type"] == "laser":
            img = laser_bonus
        else:
            img = ammo_bonus  # fallback
        screen.blit(img, b["rect"])

        # --- Petites particules flottantes autour du bonus ---
        if not b["particles"]:
            for _ in range(3):
                b["particles"].append({
                    "x": b["rect"].centerx,
                    "y": b["rect"].centery,
                    "vx": random.uniform(-0.3, 0.3),
                    "vy": random.uniform(-0.5, -0.1),
                    "size": random.randint(1, 3),
                    "color": img.get_at((0,0)),
                    "lifetime": random.randint(20, 40)
                })

        for p in b["particles"][:]:
            pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), p["size"])
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["lifetime"] -= 1
            if p["lifetime"] <= 0:
                b["particles"].remove(p)

def draw_text(text, x, y, size=36, color=BLACK, background=None):
    font = pygame.font.Font(None, size)
    text_surface = font.render(text, True, color)
    
    # Si un fond est spécifié, on dessine le fond derrière le texte
    if background:
        background_rect = text_surface.get_rect(topleft=(x - 10, y - 5))
        pygame.draw.rect(screen, background, background_rect)
        screen.blit(text_surface, (x, y))
    else:
        screen.blit(text_surface, (x, y))




def draw_text_center(surface, text, y, font, color=WHITE):
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=(WIDTH//2, y))
    surface.blit(rendered, rect)

def draw_button(surface, y, text, width=200, height=60, color=(0,128,0), hover_color=(0,255,0), x=None):
    """
    Dessine un bouton et retourne son rect.
    - y : position verticale (top)
    - x : position horizontale (optionnelle, centré si None)
    """
    mx, my = pygame.mouse.get_pos()
    rect = pygame.Rect(0, 0, width, height)
    
    if x is None:
        rect.center = (WIDTH//2, y + height//2)
    else:
        rect.topleft = (x, y)
    
    border_rad = min(12, height // 2)

    # Changer la couleur au survol
    if rect.collidepoint(mx, my):
        pygame.draw.rect(surface, hover_color, rect, border_radius=border_rad)
    else:
        pygame.draw.rect(surface, color, rect, border_radius=border_rad)
    
    # Adapte la taille de la police selon la hauteur du bouton
    font_size = max(12, int(height * 0.52))
    btn_font = pygame.font.SysFont("consolas", font_size, bold=True)
    text_render = btn_font.render(text, True, WHITE)

    max_w = width - 10
    max_h = height - 6
    if text_render.get_width() > max_w or text_render.get_height() > max_h:
        scale = min(max_w / max(1, text_render.get_width()), max_h / max(1, text_render.get_height()))
        nw = max(1, int(text_render.get_width() * scale))
        nh = max(1, int(text_render.get_height() * scale))
        text_render = pygame.transform.smoothscale(text_render, (nw, nh))

    text_rect = text_render.get_rect(center=rect.center)
    surface.blit(text_render, text_rect)
    
    return rect

color_ja = RED
color_jb = BLUE
MENU_FONT = pygame.font.SysFont("Arial", 30)  # taille 30, police Arial
def draw_button_futuriste(surface, y, text, width=200, height=60, x=None):
    """
    Bouton futuriste avec néon et effet 3D.
    - y : position verticale (top)
    - x : position horizontale (optionnelle)
    """
    mx, my = pygame.mouse.get_pos()
    rect = pygame.Rect(0, 0, width, height)
    
    if x is None:
        rect.center = (WIDTH//2, y + height//2)
    else:
        rect.topleft = (x, y)
    
    # Couleurs néon
    base_color = (30, 30, 60)
    neon_color = (0, 255, 200)
    border_rad = min(12, height // 2)
    
    # Glow si survol
    glow = pygame.Surface((rect.width+20, rect.height+20), pygame.SRCALPHA)
    if rect.collidepoint(mx, my):
        for i in range(10, 0, -2):
            alpha = 20 + i*10
            pygame.draw.rect(glow, (*neon_color, alpha), (10-i, 10-i, rect.width+i*2, rect.height+i*2), border_radius=border_rad)
        surface.blit(glow, (rect.x-10, rect.y-10))
    
    # Bouton principal avec léger dégradé
    pygame.draw.rect(surface, base_color, rect, border_radius=border_rad)
    pygame.draw.rect(surface, neon_color, rect, 2 if height < 35 else 3, border_radius=border_rad)  # contour néon
    
    # Adapte la taille de la police selon la hauteur du bouton
    font_size = max(12, int(height * 0.52))
    btn_font = pygame.font.SysFont("consolas", font_size, bold=True)
    text_render = btn_font.render(text, True, neon_color)

    # Redimensionnement automatique si le texte dépasse du bouton
    max_w = width - 12
    max_h = height - 6
    if text_render.get_width() > max_w or text_render.get_height() > max_h:
        scale = min(max_w / max(1, text_render.get_width()), max_h / max(1, text_render.get_height()))
        nw = max(1, int(text_render.get_width() * scale))
        nh = max(1, int(text_render.get_height() * scale))
        text_render = pygame.transform.smoothscale(text_render, (nw, nh))

    text_rect = text_render.get_rect(center=rect.center)
    surface.blit(text_render, text_rect)
    
    return rect


# --- Initialisation des variables globales ---
index1 = 0
index2 = 3

player1_skin_filename = "player1.png"
player2_skin_filename = "player2.png"

# Stats de base
PLAYER_SPEED = 5
MAX_LIFE = 5
PLAYER_SIZE = 64  # exemple

player1_speed = PLAYER_SPEED
player1_max_health = MAX_LIFE
player2_speed = PLAYER_SPEED
player2_max_health = MAX_LIFE
life1 = player1_max_health
life2 = player2_max_health

# Variables pour capacités activables
ability_cooldown1 = 0
ability_cooldown2 = 0
ability_active1 = False
ability_active2 = False
ability_timer1 = 0
ability_timer2 = 0
player1_invisible = False
player2_invisible = False
player1_shield = 0
player2_shield = 0

# Stats équilibrées par skin
SKIN_STATS = {
    0: {"speed": 5, "health": 5},  # Classique bleue
    1: {"speed": 4, "health": 6},  # Creeper vert
    2: {"speed": 6, "health": 4},  # Futuriste bleue
    3: {"speed": 5, "health": 5},  # Classique rouge
    4: {"speed": 4, "health": 6},  # Creeper rose
    5: {"speed": 6, "health": 4},  # Futuriste rouge
    6: {"speed": 6, "health": 4},  # Ninja Noir
    7: {"speed": 3, "health": 7},  # Soldat
}

def get_skin_description(index):
    """Retourne la description des capacités pour un skin donné."""
    descriptions = {
        0: "Classique bleue: Équilibré, aucune capacité spéciale.",
        1: "Creeper vert : -1 Vitesse | +1 Vie | Capacité : Bouclier",
        2: "Futuriste bleue: +1 Vitesse | -1 Vie | Capacité : Téléportation courte porté",
        3: "Classique rouge : Équilibré, aucune capacité spéciale.",
        4: "Creeper rose : -1 Vitesse | +1 Vie | Capacité : Soin",
        5: "Futuriste rouge : +1 Vitesse | -1 Vie | Capacité : Double tir",
        6: "Ninja Noir : +0 Vitesse | -1 Vie | Capacité : Invisibilité",
        7: "Soldat : -2 Vitesse | +2 Vie | Capacité : Onde de choc",
    }
    return descriptions.get(index, "Aucune capacité spéciale.")



SUBTITLE_FONT = pygame.font.Font(None, 32)  # 32 = taille du texte, tu peux changer
def draw_multiline_text(surface, text, x, y, font, color=(255, 255, 255), line_spacing=25, max_width=300):
    """Affiche du texte avec retour à la ligne automatique si la largeur dépasse max_width."""
    words = text.split(" ")
    lines = []
    current_line = ""

    for word in words:
        test_line = current_line + word + " "
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word + " "

    # Ajouter la dernière ligne
    if current_line:
        lines.append(current_line)

    # Affichage ligne par ligne
    for i, line in enumerate(lines):
        draw_text(line.strip(), x, y + i * line_spacing, size=28, color=color)

SPACING = 120

def perso():
    global player1_img, player2_img, player1_skin_filename, player2_skin_filename
    global index1, index2, frame_index, last_frame_time
    global player1_speed, player1_max_health, player2_speed, player2_max_health
    global life1, life2

    # 📁 Liste de tous les skins
    skins = [
        {"nom": "Classique bleu", "fichier": "player1.png"},
        {"nom": "Creeper vert", "fichier": "creeper.jpg"},
        {"nom": "Futuriste bleue", "fichier": "futurist.png"},
        {"nom": "Classique rouge", "fichier": "player2.png"},
        {"nom": "Creeper rose", "fichier": "creeperpink.jpg"},
        {"nom": "Futuriste rouge", "fichier": "futurist_red.png"},
        {"nom": "Ninja Noir", "fichier": "dark_ninja.png"},
        {"nom": "Soldat", "fichier": "halo.png"},
    ]

    SKIN_SIZE = 80
    SPACING = 120
    LINE_SPACING = 20
    BORDER_RADIUS = 12
    SKINS_PER_ROW = 3

    # ✅ Précharger toutes les images à la bonne taille pour éviter les rechargements constants
    for skin in skins:
        skin["image"] = pygame.transform.scale(
            pygame.image.load(skin["fichier"]).convert_alpha(),
            (SKIN_SIZE, SKIN_SIZE)
        )

    while True:
        # --- Animation fond ---
        now = pygame.time.get_ticks()
        if now - last_frame_time >= FRAME_INTERVAL:
            frame_index = (frame_index + 1) % len(frames)
            last_frame_time = now
        screen.blit(frames[frame_index], (0, 0))

        # --- Titre ---
        title_y = HEIGHT // 12
        draw_text_center(screen, "Personnalisation des Joueurs", title_y + 5, TITLE_FONT, color=(200, 200, 255))
        draw_text_center(screen, "Personnalisation des Joueurs", title_y, TITLE_FONT, color=WHITE)

        # --- Fonction utilitaire pour dessiner les cases (réutilisée pour J1 et J2) ---
        def draw_skin_grid(start_x_base, selected_index, highlight_color):
            rects = []
            for i, skin in enumerate(skins):
                row = i // SKINS_PER_ROW
                col = i % SKINS_PER_ROW
                start_x = start_x_base - ((min(SKINS_PER_ROW, len(skins)) - 1) * SPACING) // 2
                x = start_x + col * SPACING
                y = HEIGHT // 3 + row * (SKIN_SIZE + LINE_SPACING)

                rect = pygame.Rect(x, y, SKIN_SIZE, SKIN_SIZE)
                rects.append(rect)

                # Fond arrondi
                pygame.draw.rect(screen, (30, 30, 60), rect, border_radius=BORDER_RADIUS)

                # Surface temporaire pour arrondir l’image
                temp_surface = pygame.Surface((SKIN_SIZE, SKIN_SIZE), pygame.SRCALPHA)
                pygame.draw.rect(temp_surface, (255, 255, 255, 255),
                                 temp_surface.get_rect(), border_radius=BORDER_RADIUS)
                temp_surface.blit(skin["image"], (0, 0), special_flags=pygame.BLEND_RGBA_MIN)

                # Affichage dans la grille
                screen.blit(temp_surface, rect.topleft)

                # Bordure de sélection
                pygame.draw.rect(screen,
                                 highlight_color if i == selected_index else (100, 100, 100),
                                 rect,
                                 4 if i == selected_index else 3,
                                 border_radius=BORDER_RADIUS)
            return rects

        # --- Joueur 1 ---
        rects_j1 = draw_skin_grid(WIDTH // 4, index1, (0, 255, 200))
        # --- Joueur 2 ---
        rects_j2 = draw_skin_grid(3 * WIDTH // 4, index2, (255, 100, 100))

        # --- Cartes d’infos ---
        CARD_WIDTH, CARD_HEIGHT = 340, 170

        def draw_info_card(x, y, title, desc, title_color, text_color):
            card = pygame.Surface((CARD_WIDTH, CARD_HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(card, (30, 30, 60, 220), (0, 0, CARD_WIDTH, CARD_HEIGHT), border_radius=25)
            pygame.draw.rect(card, (*title_color, 120), (0, 0, CARD_WIDTH, CARD_HEIGHT), 3, border_radius=25)
            screen.blit(card, (x, y))

            draw_text(title, x + 20, y + 20, size=36, color=title_color)
            pygame.draw.line(screen, title_color, (x + 20, y + 60), (x + CARD_WIDTH - 20, y + 60), 2)
            draw_multiline_text(screen, desc, x + 20, y + 80, font=SUBTITLE_FONT, color=text_color)

        draw_info_card(
            60, HEIGHT - 220,
            skins[index1]["nom"],
            get_skin_description(index1),
            (0, 255, 200),
            (180, 255, 220)
        )

        draw_info_card(
            WIDTH - CARD_WIDTH - 60, HEIGHT - 220,
            skins[index2]["nom"],
            get_skin_description(index2),
            (255, 100, 100),
            (255, 200, 200)
        )

        # --- Bouton Valider ---
        menu_button = draw_button_futuriste(screen, HEIGHT - 80, "Valider", width=400, height=60, x=WIDTH // 2 - 200)

        pygame.display.flip()

        # --- Gestion des événements ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, rect in enumerate(rects_j1):
                    if rect.collidepoint(event.pos):
                        index1 = i
                for i, rect in enumerate(rects_j2):
                    if rect.collidepoint(event.pos):
                        index2 = i

                if menu_button.collidepoint(event.pos):
                    player1_skin_filename = skins[index1]["fichier"]
                    player2_skin_filename = skins[index2]["fichier"]

                    player1_img = pygame.transform.scale(
                        pygame.image.load(player1_skin_filename).convert_alpha(),
                        (PLAYER_SIZE, PLAYER_SIZE)
                    )
                    player2_img = pygame.transform.scale(
                        pygame.image.load(player2_skin_filename).convert_alpha(),
                        (PLAYER_SIZE, PLAYER_SIZE)
                    )

                    player1_speed = PLAYER_SPEED
                    player1_max_health = MAX_LIFE
                    player2_speed = PLAYER_SPEED
                    player2_max_health = MAX_LIFE

                    apply_skin_effects()
                    life1 = player1_max_health
                    life2 = player2_max_health

                    return

def apply_skin_effects():
    """Applique les stats de base pour chaque joueur selon le skin choisi."""
    global player1_speed, player1_max_health, player2_speed, player2_max_health
    global life1, life2
    global ability_cooldown1, ability_cooldown2
    global ability_active1, ability_active2

    # Joueur 1
    stats1 = SKIN_STATS.get(index1, {"speed": PLAYER_SPEED, "health": MAX_LIFE})
    player1_speed = stats1["speed"]
    player1_max_health = stats1["health"]
    life1 = player1_max_health
    ability_cooldown1 = 0
    ability_active1 = False

    # Joueur 2
    stats2 = SKIN_STATS.get(index2, {"speed": PLAYER_SPEED, "health": MAX_LIFE})
    player2_speed = stats2["speed"]
    player2_max_health = stats2["health"]
    life2 = player2_max_health
    ability_cooldown2 = 0
    ability_active2 = False


# --- Fond animé ---
VIDEO_FPS = 30
FRAME_INTERVAL = 1000 // VIDEO_FPS  # ms entre chaque frame

last_frame_time = pygame.time.get_ticks()
frame_index = 0

def load_frames_with_loading_screen():
    frames = []

    # ⚡ Deux dossiers possibles avec leurs animations
    folders = ["images_bg", "images_bg2"]
    chosen_folder = random.choice(folders)  # on choisit aléatoirement un des deux

    # On récupère toutes les images du dossier choisi avec sous-échantillonnage (1 sur 2)
    all_image_files = sorted([f for f in os.listdir(chosen_folder) if f.endswith(".jpg")])
    image_files = all_image_files[::2]  # 180 frames au lieu de 360 (chargement 2x plus rapide)
    total = len(image_files)

    pygame.font.init()
    font_loading = pygame.font.SysFont("consolas", 36)

    # Charger logo
    logo_img = pygame.image.load("logo.png").convert_alpha()
    logo_width, logo_height = logo_img.get_size()
    scale_factor = 0.4
    logo_img = pygame.transform.scale(logo_img, (int(logo_width*scale_factor), int(logo_height*scale_factor)))

    # Particules
    particles = [{"x": random.randint(0, WIDTH),
                  "y": random.randint(0, HEIGHT),
                  "vx": random.uniform(-0.3, 0.3),
                  "vy": random.uniform(0.4, 1.0),
                  "radius": random.randint(2, 5)} for _ in range(60)]

    for i, filename in enumerate(image_files):
        # Charger et scale l'image
        img = pygame.image.load(os.path.join(chosen_folder, filename)).convert()
        img = pygame.transform.scale(img, (WIDTH, HEIGHT))
        frames.append(img)

        # Mouvement fluide des particules à chaque étape
        for p in particles:
            p["x"] += p["vx"] * 2.5
            p["y"] += p["vy"] * 2.5
            if p["x"] < 0 or p["x"] > WIDTH: p["vx"] *= -1
            if p["y"] > HEIGHT:
                p["y"] = 0
                p["x"] = random.randint(0, WIDTH)

        # Actualiser l'interface UI toutes les 2 frames pour un rendu parfaitement fluide
        if i % 2 == 0 or i == total - 1:
            screen.fill((5, 5, 15))  # fond

            # Dessin des particules avec double cercle néon
            for p in particles:
                pygame.draw.circle(screen, (0, 150, 220), (int(p["x"]), int(p["y"])), p["radius"] + 1)
                pygame.draw.circle(screen, (120, 230, 255), (int(p["x"]), int(p["y"])), max(1, p["radius"] - 1))

            # Logo
            logo_rect = logo_img.get_rect(center=(WIDTH // 2, HEIGHT // 3))
            screen.blit(logo_img, logo_rect)

            # Barre de chargement
            progress = (i + 1) / total
            load_text = font_loading.render(f"Chargement... {int(progress*100)}%", True, (200, 200, 200))
            load_rect = load_text.get_rect(center=(WIDTH//2, HEIGHT//1.8 + 120))
            screen.blit(load_text, load_rect)

            bar_width, bar_height = int(WIDTH*0.6), 25
            bar_x, bar_y = (WIDTH-bar_width)//2, HEIGHT//1.8 + 160
            pygame.draw.rect(screen, (50, 50, 80), (bar_x-2, bar_y-2, bar_width+4, bar_height+4), border_radius=20)
            pygame.draw.rect(screen, (30,30,60), (bar_x, bar_y, bar_width, bar_height), border_radius=20)
            neon_bar_color = (0, 200, 255)
            pygame.draw.rect(screen, neon_bar_color, (bar_x, bar_y, int(bar_width*progress), bar_height), border_radius=20)
            glow_rect = pygame.Rect(bar_x-3, bar_y-3, int(bar_width*progress)+6, bar_height+6)
            pygame.draw.rect(screen, neon_bar_color, glow_rect, 2, border_radius=22)

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()

    print(f"{len(frames)} frames chargées depuis {chosen_folder} ✅")
    return frames

def create_shock_effect(x, y):
    """Ajoute un effet de fissures ou ondes de choc qui durera quelques frames."""
    effect = {
        "x": x,
        "y": y,
        "duration": 15,        # durée restante
        "max_duration": 15     # durée initiale pour calculs
    }
    shock_effects.append(effect)



def draw_sudden_death_zone(safe_rect):
    """Dessine la zone dangereuse enflammée et le contour néon de sécurité."""
    outside_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    outside_surf.fill((160, 20, 0, 95))
    pygame.draw.rect(outside_surf, (0, 0, 0, 0), safe_rect)
    screen.blit(outside_surf, (0, 0))

    now = pygame.time.get_ticks()
    pulse = int(50 * math.sin(now * 0.01))
    border_color = (255, max(50, 80 + pulse), 0)
    pygame.draw.rect(screen, border_color, safe_rect, 4, border_radius=12)

    font_zone = pygame.font.SysFont("consolas", 18, bold=True)
    zone_text = font_zone.render("ZONE RÉTRÉCIE ! RESTES DANS LA ZONE SAFE", True, (255, 100, 100))
    bg_txt = pygame.Surface((zone_text.get_width() + 20, 28), pygame.SRCALPHA)
    pygame.draw.rect(bg_txt, (30, 10, 10, 200), (0, 0, zone_text.get_width() + 20, 28), border_radius=8)
    pygame.draw.rect(bg_txt, (255, 50, 50, 150), (0, 0, zone_text.get_width() + 20, 28), 2, border_radius=8)
    screen.blit(bg_txt, (WIDTH // 2 - (zone_text.get_width() + 20) // 2, 8))
    screen.blit(zone_text, (WIDTH // 2 - zone_text.get_width() // 2, 12))


def draw_bo3_hud(bo3_wins):
    """Affiche le score des manches BO3 au centre haut de l'écran."""
    font_bo3 = pygame.font.SysFont("consolas", 20, bold=True)
    score_str = f"BO3 : J1 [{bo3_wins[1]}/2]  -  [{bo3_wins[2]}/2] J2"
    txt = font_bo3.render(score_str, True, (0, 255, 200))
    bg = pygame.Surface((txt.get_width() + 30, 32), pygame.SRCALPHA)
    pygame.draw.rect(bg, (20, 20, 50, 210), (0, 0, txt.get_width() + 30, 32), border_radius=10)
    pygame.draw.rect(bg, (0, 200, 255, 160), (0, 0, txt.get_width() + 30, 32), 2, border_radius=10)
    screen.blit(bg, (WIDTH // 2 - (txt.get_width() + 30) // 2, 8))
    screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, 13))


shock_rings = []

def create_shock_effect(x, y):
    """Génère une impressionnante animation d'onde de choc (anneaux expansifs cyan/orange + projection de particules)."""
    global shock_rings, particles
    for i in range(3):
        shock_rings.append({
            "x": x,
            "y": y,
            "radius": 15.0 + i * 25.0,
            "max_radius": 600.0,
            "speed": 24.0 + i * 6.0,
            "width": 14 - i * 3,
            "color": (0, 240, 255) if i % 2 == 0 else (255, 160, 0),
            "alpha": 255
        })

    for _ in range(60):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(6.0, 26.0)
        particles.append({
            "x": x,
            "y": y,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "size": random.randint(5, 12),
            "color": random.choice([(0, 255, 255), (255, 180, 0), (255, 255, 255), (0, 200, 255)]),
            "lifetime": random.randint(25, 45),
            "shrink": 0.94,
            "gravity": 0.05
        })

def draw_shock_effects():
    """Dessine et met à jour les anneaux d'onde de choc expansifs."""
    global shock_rings
    for ring in shock_rings[:]:
        ring["radius"] += ring["speed"]
        ring["alpha"] = max(0, int(255 * (1.0 - (ring["radius"] / ring["max_radius"]))))

        if ring["alpha"] <= 0 or ring["radius"] >= ring["max_radius"]:
            shock_rings.remove(ring)
            continue

        surf = pygame.Surface((int(ring["radius"] * 2 + 30), int(ring["radius"] * 2 + 30)), pygame.SRCALPHA)
        center = (surf.get_width() // 2, surf.get_height() // 2)
        color_with_alpha = (*ring["color"], ring["alpha"])
        pygame.draw.circle(surf, color_with_alpha, center, int(ring["radius"]), ring["width"])
        screen.blit(surf, (ring["x"] - center[0], ring["y"] - center[1]))

def draw_window(safe_rect=None, bo3_wins=None):
    """Dessine tous les éléments du jeu et de l'interface séparément."""
    global particles, glows, life1, life2
    global ability_cooldown1, ability_cooldown2
    global player1, player2  # Rect des joueurs
    global player1_invisible, player2_invisible

    # Fond dynamique
    screen.blit(current_bg_surface, (0, 0))

    # Effets météo d'ambiance de la carte (Pluie Néon, Cendres, Brouillard, Neige)
    draw_map_weather()
    
    # --- Bonus ---
    draw_bonuses()
    
    if 'shield1_halo' in globals() and 'shield2_halo' in globals():
        shield1_halo.player = player1
        shield2_halo.player = player2
        if shield_active1: shield1_halo.update(); shield1_halo.draw(screen)
        if shield_active2: shield2_halo.update(); shield2_halo.draw(screen)

    # --- Redimensionner les persos pour correspondre au Rect ---
    if not player1_invisible:
        player1_img_scaled = pygame.transform.scale(player1_img, (player1.width, player1.height))
        screen.blit(player1_img_scaled, player1.topleft)
    if not player2_invisible:
        player2_img_scaled = pygame.transform.scale(player2_img, (player2.width, player2.height))
        screen.blit(player2_img_scaled, player2.topleft)

    # Balles et particules
    draw_bullets_and_particles()

    # Anneaux d'onde de choc expansifs
    draw_shock_effects()

    # Blocs de lave hazard
    draw_lava_blocks(screen)

    # Murs
    for w in walls:
        wall_img_scaled = pygame.transform.scale(wall_img_original, (w.width, w.height))
        screen.blit(wall_img_scaled, (w.x, w.y))
        
    # Zone Sudden Death (si active)
    if safe_rect is not None:
        draw_sudden_death_zone(safe_rect)

    # UI barre (vies, munitions, bonus, cooldown)
    draw_ui_bar(bo3_wins=bo3_wins)

    pygame.display.flip()

def draw_ui_bar(bo3_wins=None):
    """Dessine la barre UI avec vies, munitions, bonus et cooldown."""
    PADDING = 20
    SPACING = 10
    BONUS_Y = 110

    if bo3_wins is not None:
        draw_bo3_hud(bo3_wins)

    # --- VIES ---
    life1_display = min(life1, player1_max_health)
    life2_display = min(life2, player2_max_health)

    for i in range(player1_max_health):
        pos = (PADDING + i * (HEART_UI_SIZE + SPACING), 10)
        img = heart_ui if i < life1_display else dimmed_heart(heart_ui)
        screen.blit(img, pos)

    for i in range(player2_max_health):
        x_pos = WIDTH - PADDING - (i + 1) * (HEART_UI_SIZE + SPACING)
        pos = (x_pos, 10)
        img = heart_ui if i < life2_display else dimmed_heart(heart_ui)
        screen.blit(img, pos)

    # --- MUNITIONS ---
    for i in range(ammo1):
        screen.blit(ammo_bonus, (PADDING + i * (BONUS_SIZE + SPACING), 60))
    for i in range(ammo2):
        screen.blit(ammo_bonus, (WIDTH - PADDING - (i + 1) * (BONUS_SIZE + SPACING), 60))

    # --- BONUS ---
    # Joueur 1
    draw_player_bonuses(BONUS_Y, is_player1=True)

    # Joueur 2
    draw_player_bonuses(BONUS_Y, is_player1=False)


    # --- COOLDOWN CAPACITÉ ---
    font = pygame.font.SysFont("consolas", 20, bold=True)
    now = pygame.time.get_ticks()

    def draw_cooldown_text(x, timer_end, active, cooldown):
        """Affiche le cooldown avec animation de recharge si nécessaire."""
        y = 110
        remaining = max(timer_end - now, 0)

        if active:  # capacité activée → afficher le temps restant
            seconds = math.ceil(remaining / 1000)
            text_str = f"{seconds}s"
            color = (255, 255, 0)
        elif cooldown <= 0:  # capacité prête
            text_str = "PRÊT"
            color = (0, 255, 0)
        else:  # en recharge → temps restant + animation "..."
            seconds = math.ceil(cooldown / 1000)
            dot_index = (int(now / 500) % 4)
            dots = "." * dot_index
            text_str = f"{seconds}s {dots}"
            color = (255, 255, 0)

        text = font.render(text_str, True, color)
        screen.blit(text, (x - text.get_width() // 2, y))

    # Joueur 1 : cooldown à gauche
        # Joueur 1 : cooldown à gauche
    draw_cooldown_text(PADDING + 50, ability_timer1, ability_active1, ability_cooldown1)

    # Joueur 2 : cooldown à droite
    draw_cooldown_text(WIDTH - PADDING - 50, ability_timer2, ability_active2, ability_cooldown2)





def draw_bullets_and_particles():
    """Dessine les balles, glow et particules."""
    skin_colors = {
        "player1.png": (50, 150, 255),
        "creeper.jpg": (0, 255, 0),
        "futurist.png": (0, 13, 153),
        "player2.png": (255, 50, 50),
        "creeperpink.jpg": (255, 100, 200),
        "futurist_red.png": (204, 0, 0),
        "dark_ninja.png": (10, 0, 10),
        "halo.png": (0, 100, 0),
    }

    for bullet in bullets1 + bullets2:
        x, y = bullet["rect"].center
        direction = 1 if bullet in bullets1 else -1
        color = (0, 255, 255) if bullet.get("laser") else skin_colors.get(
            player1_skin_filename if bullet in bullets1 else player2_skin_filename,
            (150, 255, 150)
        )

        # Glow
        glow_size = random.randint(15, 25) if not bullet.get("burst") else random.randint(25, 40)
        glow_color = (*color, 80) if not bullet.get("burst") else (*color, 120)
        glows.append({"x": x, "y": y, "size": glow_size, "color": glow_color, "lifetime": 10})

        # Particules
        for _ in range(3 if not bullet.get("burst") else 8):
            px = x - random.randint(0, 12) if direction == 1 else x + random.randint(0, 12)
            py = y + random.randint(-6, 6)
            size = random.randint(2, 4) if not bullet.get("burst") else random.randint(4, 7)
            lifetime = random.randint(10, 20)
            particle_color = (0, 255, 255) if bullet.get("laser") else color
            particles.append({"x": px, "y": py, "size": size, "color": particle_color, "lifetime": lifetime})

        # Dessin de la balle
        img = burst_img if bullet.get("burst") else bullet_img
        img = pygame.transform.scale(img, (30, 20) if bullet.get("burst") else (30, 10))
        rotated_img = pygame.transform.rotate(img, -math.degrees(bullet.get("angle", 0)))
        screen.blit(rotated_img, rotated_img.get_rect(center=bullet["rect"].center))

    # --- Glows ---
    for glow in glows[:]:
        surf = pygame.Surface((glow["size"]*2, glow["size"]*2), pygame.SRCALPHA)
        pygame.draw.circle(surf, glow["color"], (glow["size"], glow["size"]), glow["size"])
        screen.blit(surf, (glow["x"]-glow["size"], glow["y"]-glow["size"]))
        glow["lifetime"] -= 1
        if glow["lifetime"] <= 0:
            glows.remove(glow)

    # --- Particules ---
    for p in particles[:]:
        pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), p["size"])
        p["x"] += p.get("vx", random.uniform(-1, 1))
        p["y"] += p.get("vy", random.uniform(-1, 1))
        p["vx"] = p.get("vx", 0) * 0.95
        p["vy"] = p.get("vy", 0) * 0.95
        p["lifetime"] -= 1
        if p["lifetime"] <= 0:
            particles.remove(p)


# Au début du programme, avant le menu
play_menu_music()
frames = load_frames_with_loading_screen()  # NE PAS mettre dans perso()
frame_index = 0
last_frame_time = pygame.time.get_ticks()

pygame.font.init()
TITLE_FONT = pygame.font.SysFont("comicsansms", 64, bold=True)
BUTTON_FONT = pygame.font.SysFont("comicsansms", 32, bold=True)
DARK_BLUE = (30, 30, 60)


# --- Particules et effets pour tirs ---
particles = []
glows = []
# --- Variable globale pour le volume ---
menu_volume = 1  # 0.0 à 1.0
pygame.mixer.music.set_volume(menu_volume)

# --- Fonction pour le menu Paramètres ---
def draw_settings_menu():
    """Menu Paramètres avec réglage du volume."""
    global menu_volume, current_track_index, frame_index, last_frame_time
    running = True

    # Slider
    SLIDER_WIDTH, SLIDER_HEIGHT = 300, 18
    SLIDER_X = WIDTH // 2 - SLIDER_WIDTH // 2
    SLIDER_Y = HEIGHT // 2
    KNOB_RADIUS = 14

    while running:
        update_menu_music()
        # 🎥 Fond animé
        now = pygame.time.get_ticks()
        if now - last_frame_time >= FRAME_INTERVAL:
            frame_index = (frame_index + 1) % len(frames)
            last_frame_time = now

        screen.blit(frames[frame_index], (0, 0))
        draw_text_center(screen, "Paramètres", HEIGHT // 4, TITLE_FONT, WHITE)

        # Barre de fond
        pygame.draw.rect(screen, (40, 40, 70), (SLIDER_X, SLIDER_Y, SLIDER_WIDTH, SLIDER_HEIGHT), border_radius=10)
        # Barre remplie selon le volume
        pygame.draw.rect(screen, (0, 200, 255), (SLIDER_X, SLIDER_Y, int(SLIDER_WIDTH * menu_volume), SLIDER_HEIGHT), border_radius=10)
        # Knob
        knob_x = SLIDER_X + int(SLIDER_WIDTH * menu_volume)
        knob_y = SLIDER_Y + SLIDER_HEIGHT // 2
        pygame.draw.circle(screen, (0, 255, 200), (knob_x, knob_y), KNOB_RADIUS)
        pygame.draw.circle(screen, (255, 255, 255), (knob_x, knob_y), KNOB_RADIUS, 2)

        # Texte volume %
        draw_text_center(screen, f"Volume: {int(menu_volume*100)}%", SLIDER_Y - 40, SUBTITLE_FONT, WHITE)

        # Bouton Retour
        back_button = draw_button_futuriste(screen, HEIGHT - 100, "Retour", width=200, height=50, x=WIDTH//2-100)

        pygame.display.flip()

        # Gestion des événements
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Cliquer sur le slider
                if SLIDER_X <= event.pos[0] <= SLIDER_X + SLIDER_WIDTH and SLIDER_Y - 10 <= event.pos[1] <= SLIDER_Y + SLIDER_HEIGHT + 10:
                    menu_volume = (event.pos[0] - SLIDER_X) / SLIDER_WIDTH
                    menu_volume = max(0.0, min(menu_volume, 1.0))
                    pygame.mixer.music.set_volume(menu_volume)
                # Retour
                if back_button.collidepoint(event.pos):
                    running = False
            if event.type == pygame.MOUSEMOTION and event.buttons[0]:
                # Glisser le slider
                if SLIDER_X <= event.pos[0] <= SLIDER_X + SLIDER_WIDTH and SLIDER_Y - 10 <= event.pos[1] <= SLIDER_Y + SLIDER_HEIGHT + 10:
                    menu_volume = (event.pos[0] - SLIDER_X) / SLIDER_WIDTH
                    menu_volume = max(0.0, min(menu_volume, 1.0))
                    pygame.mixer.music.set_volume(menu_volume)


# --- Modes de jeu ---
GAME_MODES = {
    "STANDARD": {
        "title": "Match Standard",
        "desc": "Duel classique 1v1. Éliminez votre adversaire pour remporter la victoire !",
        "badge": "CLASSIQUE"
    },
    "BO3": {
        "title": "Best of 3 (Manches)",
        "desc": "Combat en 3 manches gagnantes. Le premier joueur à obtenir 2 victoires l'emporte !",
        "badge": "COMPÉTITIF"
    },
    "SUDDEN_DEATH": {
        "title": "Zone Rétrécie",
        "desc": "La zone de combat se rétrécit au fil du temps. Restez au centre pour ne pas brûler !",
        "badge": "SURVIE"
    }
}
selected_game_mode = "STANDARD"

# --- Mode IA ---
vs_ai_mode = False
ai_difficulty = "MOYEN"
AI_DIFFICULTIES = ["FACILE", "MOYEN", "DIFFICILE", "CAUCHEMAR"]

class KeyWrapper:
    def __init__(self, physical_keys, ai_keys):
        self.physical_keys = physical_keys
        self.ai_keys = ai_keys

    def __getitem__(self, key):
        if self.ai_keys and self.ai_keys.get(key, False):
            return True
        if isinstance(key, int) and 0 <= key < len(self.physical_keys):
            return self.physical_keys[key]
        return False

def draw_mode_selector_menu():
    """Menu interactif de sélection du mode de jeu."""
    global selected_game_mode, frame_index, last_frame_time
    running = True

    mode_keys = ["STANDARD", "BO3", "SUDDEN_DEATH"]

    while running:
        update_menu_music()
        now = pygame.time.get_ticks()
        if now - last_frame_time >= FRAME_INTERVAL:
            frame_index = (frame_index + 1) % len(frames)
            last_frame_time = now

        screen.blit(frames[frame_index], (0, 0))
        draw_text_center(screen, "Sélection du Mode de Jeu", HEIGHT // 8, TITLE_FONT, WHITE)

        # Cartes des modes de jeu
        card_w, card_h = 340, 360
        total_w = len(mode_keys) * (card_w + 30) - 30
        start_x = WIDTH // 2 - total_w // 2
        card_y = HEIGHT // 2 - card_h // 2

        rects = []
        for idx, mode_key in enumerate(mode_keys):
            mode_data = GAME_MODES[mode_key]
            x = start_x + idx * (card_w + 30)
            rect = pygame.Rect(x, card_y, card_w, card_h)
            rects.append((rect, mode_key))

            is_selected = (mode_key == selected_game_mode)
            mx, my = pygame.mouse.get_pos()
            is_hover = rect.collidepoint(mx, my)

            # Couleur bordure & fond
            border_color = (0, 255, 200) if is_selected else ((0, 200, 255) if is_hover else (70, 70, 110))
            bg_alpha = 240 if is_selected else (210 if is_hover else 180)

            card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
            pygame.draw.rect(card_surf, (20, 20, 45, bg_alpha), (0, 0, card_w, card_h), border_radius=20)
            pygame.draw.rect(card_surf, (*border_color, 220 if is_selected else 120), (0, 0, card_w, card_h), 4 if is_selected else 2, border_radius=20)
            screen.blit(card_surf, (x, card_y))

            # Badge
            draw_text(mode_data["badge"], x + 20, card_y + 20, size=24, color=border_color)

            # Titre
            draw_text(mode_data["title"], x + 20, card_y + 60, size=28, color=WHITE)
            pygame.draw.line(screen, border_color, (x + 20, card_y + 100), (x + card_w - 20, card_y + 100), 2)

            # Description multiligne
            draw_multiline_text(screen, mode_data["desc"], x + 20, card_y + 120, SUBTITLE_FONT, (200, 200, 220), line_spacing=28, max_width=card_w - 40)

            # Indicateur Sélectionné
            if is_selected:
                draw_text("ACTIF", x + card_w // 2 - 35, card_y + card_h - 45, size=26, color=(0, 255, 200))

        # Bouton Retour
        back_btn = draw_button_futuriste(screen, HEIGHT - 90, "Valider & Retour", width=300, height=55, x=WIDTH//2 - 150)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, mode_key in rects:
                    if rect.collidepoint(event.pos):
                        selected_game_mode = mode_key
                if back_btn.collidepoint(event.pos):
                    running = False


def draw_map_editor(map_to_edit=None):
    """Éditeur de cartes interactif avec mode Symétrie miroir, blocs de Lave, Météo d'ambiance et préchargement."""
    global custom_maps, selected_map_name
    CELL_SIZE = 40
    cols = WIDTH // CELL_SIZE
    rows = HEIGHT // CELL_SIZE

    grid = [[0 for _ in range(cols)] for _ in range(rows)]

    p1_spawn_rect = pygame.Rect(100, HEIGHT // 2 - PLAYER_SIZE // 2, PLAYER_SIZE, PLAYER_SIZE)
    p2_spawn_rect = pygame.Rect(WIDTH - 150, HEIGHT // 2 - PLAYER_SIZE // 2, PLAYER_SIZE, PLAYER_SIZE)

    bg_keys = list(BACKGROUND_PRESETS.keys())
    bg_index = 0
    editor_bg_name = bg_keys[bg_index]

    weather_modes = MAP_WEATHER_MODES
    weather_index = 0
    editor_weather_name = weather_modes[weather_index]

    sym_modes = ["OFF", "VERTICALE", "HORIZONTALE", "CENTRALE", "DIAGONALE", "DOUBLE (4X)"]
    sym_index = 1  # Mode VERTICALE activé par défaut !
    current_tool = "WALL"  # "WALL" ou "LAVA"

    map_name_input = f"Carte {len(custom_maps) + 1}"

    # Précharger une carte existante pour modification
    if map_to_edit:
        map_name_input = map_to_edit
        presets = get_preset_maps()
        all_maps = {**presets, **custom_maps}
        map_data = all_maps.get(map_to_edit, [])

        lava_list = []
        if isinstance(map_data, dict):
            rects_list = map_data.get("walls", [])
            lava_list = map_data.get("lava", [])
            editor_bg_name = map_data.get("bg", editor_bg_name)
            editor_weather_name = map_data.get("weather", editor_weather_name)
            if editor_weather_name in weather_modes:
                weather_index = weather_modes.index(editor_weather_name)
        else:
            rects_list = map_data
            preset_bgs = {
                "Classique": "Fond Spatial (Grande Image)",
                "Croix Centrale": "Grille Cyber (Grande Image)",
                "4 Piliers": "Grille Néon Cyber",
                "Labyrinthe": "Arene Sombre (Grande Image)",
                "Champ Ouvert": "Espace Étoilé"
            }
            preset_weathers = {
                "Classique": "PLUIE Néon",
                "Croix Centrale": "BROUILLARD Plasma",
                "4 Piliers": "CENDRES Lave",
                "Labyrinthe": "NEIGE Cyber",
                "Champ Ouvert": "AUCUN"
            }
            if map_to_edit in preset_bgs and preset_bgs[map_to_edit] in BACKGROUND_PRESETS:
                editor_bg_name = preset_bgs[map_to_edit]
            editor_weather_name = preset_weathers.get(map_to_edit, "AUCUN")
            if editor_weather_name in weather_modes:
                weather_index = weather_modes.index(editor_weather_name)

        for r_data in rects_list:
            rx, ry, rw, rh = r_data[0], r_data[1], r_data[2], r_data[3]
            start_c, end_c = rx // CELL_SIZE, (rx + rw) // CELL_SIZE
            start_r, end_r = ry // CELL_SIZE, (ry + rh) // CELL_SIZE
            for r in range(start_r, end_r):
                for c in range(start_c, end_c):
                    if 0 <= r < rows and 0 <= c < cols:
                        grid[r][c] = 1

        for l_data in lava_list:
            lx, ly, lw, lh = l_data[0], l_data[1], l_data[2], l_data[3]
            start_c, end_c = lx // CELL_SIZE, (lx + lw) // CELL_SIZE
            start_r, end_r = ly // CELL_SIZE, (ly + lh) // CELL_SIZE
            for r in range(start_r, end_r):
                for c in range(start_c, end_c):
                    if 0 <= r < rows and 0 <= c < cols:
                        grid[r][c] = 2

    font_editor = pygame.font.SysFont("consolas", 19, bold=True)
    font_ui = pygame.font.SysFont("consolas", 15)

    running = True

    while running:
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()

        # Fond dynamique choisi
        editor_bg_surf = generate_background_surface(editor_bg_name)
        screen.blit(editor_bg_surf, (0, 0))

        # Quadrillage translucide
        grid_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for c in range(cols + 1):
            pygame.draw.line(grid_overlay, (200, 200, 255, 35), (c * CELL_SIZE, 60), (c * CELL_SIZE, HEIGHT), 1)
        for r in range(rows + 1):
            if r * CELL_SIZE >= 60:
                pygame.draw.line(grid_overlay, (200, 200, 255, 35), (0, r * CELL_SIZE), (WIDTH, r * CELL_SIZE), 1)
        screen.blit(grid_overlay, (0, 0))

        # Affichage visuel des lignes d'axes selon le mode de symétrie actif
        cur_sym = sym_modes[sym_index]
        mid_grid_x = (cols * CELL_SIZE) // 2
        mid_grid_y = (rows * CELL_SIZE) // 2

        if cur_sym == "VERTICALE":
            pygame.draw.line(screen, (255, 200, 0), (mid_grid_x, 60), (mid_grid_x, HEIGHT), 3)
        elif cur_sym == "HORIZONTALE":
            pygame.draw.line(screen, (255, 200, 0), (0, mid_grid_y), (WIDTH, mid_grid_y), 3)
        elif cur_sym == "CENTRALE":
            pygame.draw.circle(screen, (255, 200, 0), (mid_grid_x, mid_grid_y), 14, 2)
            pygame.draw.line(screen, (255, 200, 0), (mid_grid_x - 20, mid_grid_y), (mid_grid_x + 20, mid_grid_y), 2)
            pygame.draw.line(screen, (255, 200, 0), (mid_grid_x, mid_grid_y - 20), (mid_grid_x, mid_grid_y + 20), 2)
        elif cur_sym in ("DIAGONALE ↘", "DIAGONALE"):
            pygame.draw.line(screen, (255, 200, 0), (0, 0), (cols * CELL_SIZE, rows * CELL_SIZE), 3)
        elif cur_sym == "DIAGONALE ↙":
            pygame.draw.line(screen, (255, 200, 0), (cols * CELL_SIZE, 0), (0, rows * CELL_SIZE), 3)
        elif cur_sym == "DOUBLE (4X)":
            pygame.draw.line(screen, (255, 200, 0), (mid_grid_x, 60), (mid_grid_x, HEIGHT), 2)
            pygame.draw.line(screen, (255, 200, 0), (0, mid_grid_y), (WIDTH, mid_grid_y), 2)

        # Spawns
        s1 = pygame.Surface((p1_spawn_rect.w + 40, p1_spawn_rect.h + 40), pygame.SRCALPHA)
        s1.fill((0, 200, 255, 60))
        screen.blit(s1, (p1_spawn_rect.x - 20, p1_spawn_rect.y - 20))
        pygame.draw.rect(screen, (0, 255, 200), (p1_spawn_rect.x - 20, p1_spawn_rect.y - 20, p1_spawn_rect.w + 40, p1_spawn_rect.h + 40), 2)
        txt1 = font_ui.render("SPAWN J1", True, (0, 255, 200))
        screen.blit(txt1, (p1_spawn_rect.x - 10, p1_spawn_rect.y - 40))

        s2 = pygame.Surface((p2_spawn_rect.w + 40, p2_spawn_rect.h + 40), pygame.SRCALPHA)
        s2.fill((255, 60, 60, 60))
        screen.blit(s2, (p2_spawn_rect.x - 20, p2_spawn_rect.y - 20))
        pygame.draw.rect(screen, (255, 100, 100), (p2_spawn_rect.x - 20, p2_spawn_rect.y - 20, p2_spawn_rect.w + 40, p2_spawn_rect.h + 40), 2)
        txt2 = font_ui.render("SPAWN J2", True, (255, 100, 100))
        screen.blit(txt2, (p2_spawn_rect.x - 10, p2_spawn_rect.y - 40))

        # Blocs de murs & de lave
        for r in range(rows):
            for c in range(cols):
                rx, ry = c * CELL_SIZE, r * CELL_SIZE
                if grid[r][c] == 1:
                    pygame.draw.rect(screen, (40, 40, 90), (rx, ry, CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(screen, (0, 200, 255), (rx, ry, CELL_SIZE, CELL_SIZE), 2)
                elif grid[r][c] == 2:
                    pygame.draw.rect(screen, (220, 60, 0), (rx, ry, CELL_SIZE, CELL_SIZE))
                    inner_c = pygame.Rect(rx, ry, CELL_SIZE, CELL_SIZE).inflate(-6, -6)
                    pygame.draw.rect(screen, (255, 140, 0), inner_c)
                    pygame.draw.rect(screen, (255, 220, 50), (rx, ry, CELL_SIZE, CELL_SIZE), 2)

        # Placement / Effacement (avec calcul de symétrie selon le mode choisi)
        if mouse_pos[1] > 60:
            c = mouse_pos[0] // CELL_SIZE
            r = mouse_pos[1] // CELL_SIZE
            if 0 <= r < rows and 0 <= c < cols:
                cell_rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                forbidden1 = pygame.Rect(p1_spawn_rect.x - 20, p1_spawn_rect.y - 20, p1_spawn_rect.w + 40, p1_spawn_rect.h + 40)
                forbidden2 = pygame.Rect(p2_spawn_rect.x - 20, p2_spawn_rect.y - 20, p2_spawn_rect.w + 40, p2_spawn_rect.h + 40)

                # Calcul des paires de cellules miroirs selon le mode de symétrie (1 bloc posé = 1 bloc miroir)
                mirrored_targets = []
                if cur_sym == "VERTICALE":
                    mirrored_targets.append((r, cols - 1 - c))
                elif cur_sym == "HORIZONTALE":
                    mirrored_targets.append((rows - 1 - r, c))
                elif cur_sym == "CENTRALE":
                    mirrored_targets.append((rows - 1 - r, cols - 1 - c))
                elif cur_sym in ("DIAGONALE ↘", "DIAGONALE"):
                    mr = round(c * (rows - 1) / max(1, cols - 1))
                    mc = round(r * (cols - 1) / max(1, rows - 1))
                    mirrored_targets.append((mr, mc))
                elif cur_sym == "DIAGONALE ↙":
                    inv_r = rows - 1 - r
                    inv_c = cols - 1 - c
                    mr = rows - 1 - round(inv_c * (rows - 1) / max(1, cols - 1))
                    mc = cols - 1 - round(inv_r * (cols - 1) / max(1, rows - 1))
                    mirrored_targets.append((mr, mc))
                elif cur_sym == "DOUBLE (4X)":
                    mirrored_targets.append((r, cols - 1 - c))
                    mirrored_targets.append((rows - 1 - r, c))
                    mirrored_targets.append((rows - 1 - r, cols - 1 - c))

                if not cell_rect.colliderect(forbidden1) and not cell_rect.colliderect(forbidden2):
                    valid_mirrors = []
                    for mr, mc in mirrored_targets:
                        if 0 <= mr < rows and 0 <= mc < cols:
                            m_rect = pygame.Rect(mc * CELL_SIZE, mr * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                            if not m_rect.colliderect(forbidden1) and not m_rect.colliderect(forbidden2):
                                valid_mirrors.append((mr, mc, m_rect))

                    if mouse_pressed[0]:
                        set_val = 1 if current_tool == "WALL" else 2
                        grid[r][c] = set_val
                        for mr, mc, _ in valid_mirrors:
                            grid[mr][mc] = set_val
                    elif mouse_pressed[2]:
                        grid[r][c] = 0
                        for mr, mc, _ in valid_mirrors:
                            grid[mr][mc] = 0

                    pygame.draw.rect(screen, (255, 255, 255), cell_rect, 1)
                    for _, _, m_rect in valid_mirrors:
                        pygame.draw.rect(screen, (255, 200, 0), m_rect, 1)

        # Barre supérieure
        top_bar = pygame.Surface((WIDTH, 60), pygame.SRCALPHA)
        top_bar.fill((20, 20, 45, 240))
        screen.blit(top_bar, (0, 0))
        pygame.draw.line(screen, (0, 200, 255), (0, 60), (WIDTH, 60), 2)

        name_label = font_editor.render(f"Éditeur : {map_name_input}", True, (255, 255, 255))
        screen.blit(name_label, (15, 18))

        btn_y = 10
        btn_h = 40

        tool_btn = draw_button_futuriste(screen, btn_y, f"Outil: {'MUR' if current_tool == 'WALL' else 'LAVE'}", width=130, height=btn_h, x=WIDTH - 1140)
        sym_btn = draw_button_futuriste(screen, btn_y, f"Symétrie: {cur_sym}", width=165, height=btn_h, x=WIDTH - 1000)
        bg_btn = draw_button_futuriste(screen, btn_y, f"Fond: {editor_bg_name}", width=190, height=btn_h, x=WIDTH - 825)
        weather_btn = draw_button_futuriste(screen, btn_y, f"Météo: {editor_weather_name}", width=190, height=btn_h, x=WIDTH - 625)
        clear_btn = draw_button_futuriste(screen, btn_y, "Vider", width=85, height=btn_h, x=WIDTH - 425)
        save_btn = draw_button_futuriste(screen, btn_y, "Sauvegarder", width=135, height=btn_h, x=WIDTH - 330)
        back_btn = draw_button_futuriste(screen, btn_y, "Retour", width=100, height=btn_h, x=WIDTH - 185)

        hint_str = f"Outil: {'MUR' if current_tool == 'WALL' else 'LAVE'} | Météo: {editor_weather_name} | Symétrie: {cur_sym} | Clic G: Poser | Clic D: Effacer"
        draw_text_center(screen, hint_str, HEIGHT - 25, font_ui, (220, 220, 255))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if tool_btn.collidepoint(event.pos):
                    current_tool = "LAVA" if current_tool == "WALL" else "WALL"
                elif sym_btn.collidepoint(event.pos):
                    sym_index = (sym_index + 1) % len(sym_modes)
                elif bg_btn.collidepoint(event.pos):
                    bg_index = (bg_index + 1) % len(bg_keys)
                    editor_bg_name = bg_keys[bg_index]
                elif weather_btn.collidepoint(event.pos):
                    weather_index = (weather_index + 1) % len(weather_modes)
                    editor_weather_name = weather_modes[weather_index]
                elif clear_btn.collidepoint(event.pos):
                    grid = [[0 for _ in range(cols)] for _ in range(rows)]
                elif save_btn.collidepoint(event.pos):
                    wall_rects = []
                    lava_rects = []
                    for r in range(rows):
                        for c in range(cols):
                            if grid[r][c] == 1:
                                wall_rects.append([c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE])
                            elif grid[r][c] == 2:
                                lava_rects.append([c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE])
                    if wall_rects or lava_rects:
                        custom_maps[map_name_input] = {
                            "walls": wall_rects,
                            "lava": lava_rects,
                            "bg": editor_bg_name,
                            "weather": editor_weather_name
                        }
                        save_custom_maps_file(custom_maps)
                        selected_map_name = map_name_input
                        apply_map(selected_map_name)
                        running = False
                elif back_btn.collidepoint(event.pos):
                    running = False


def draw_map_selector_menu(in_bo3=False):
    """Menu interactif de sélection de carte avec pagination et suppression de cartes custom."""
    global selected_map_name, frame_index, last_frame_time, custom_maps
    running = True
    map_page = 0
    cards_per_page = 8
    cols_per_row = 4

    presets = get_preset_maps()
    preset_bgs = {
        "Classique": "Fond Spatial (Grande Image)",
        "Croix Centrale": "Grille Cyber (Grande Image)",
        "4 Piliers": "Grille Néon Cyber",
        "Labyrinthe": "Arene Sombre (Grande Image)",
        "Champ Ouvert": "Espace Étoilé"
    }

    while running:
        update_menu_music()
        now = pygame.time.get_ticks()
        if now - last_frame_time >= FRAME_INTERVAL:
            frame_index = (frame_index + 1) % len(frames)
            last_frame_time = now

        screen.blit(frames[frame_index], (0, 0))
        title_str = "Sélection de la Carte (BO3)" if in_bo3 else "Sélection de la Carte"
        draw_text_center(screen, title_str, HEIGHT // 14, TITLE_FONT, WHITE)

        all_map_names = ["Aleatoire"] + list(presets.keys()) + list(custom_maps.keys())
        all_map_names = list(dict.fromkeys(all_map_names))

        total_pages = max(1, math.ceil(len(all_map_names) / cards_per_page))
        map_page = max(0, min(map_page, total_pages - 1))

        start_idx = map_page * cards_per_page
        end_idx = min(start_idx + cards_per_page, len(all_map_names))
        visible_maps = all_map_names[start_idx:end_idx]

        card_w, card_h = 240, 205
        spacing_x, spacing_y = 30, 18
        grid_w = cols_per_row * (card_w + spacing_x) - spacing_x
        start_x = WIDTH // 2 - grid_w // 2
        start_y = HEIGHT // 4 - 35

        rects = []
        edit_buttons = []
        delete_buttons = []
        all_maps_data = {**presets, **custom_maps}

        for idx, map_name in enumerate(visible_maps):
            r = idx // cols_per_row
            c = idx % cols_per_row
            x = start_x + c * (card_w + spacing_x)
            y = start_y + r * (card_h + spacing_y)

            card_rect = pygame.Rect(x, y, card_w, card_h)
            rects.append((card_rect, map_name))

            is_selected = (map_name == selected_map_name)
            mx, my = pygame.mouse.get_pos()
            is_hover = card_rect.collidepoint(mx, my)

            border_color = (0, 255, 200) if is_selected else ((0, 200, 255) if is_hover else (60, 60, 100))
            bg_alpha = 230 if is_selected else (200 if is_hover else 170)

            card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
            pygame.draw.rect(card_surf, (20, 20, 45, bg_alpha), (0, 0, card_w, card_h), border_radius=15)
            pygame.draw.rect(card_surf, (*border_color, 220 if is_selected else 120), (0, 0, card_w, card_h), 3 if is_selected else 2, border_radius=15)
            screen.blit(card_surf, (x, y))

            # Titre de la carte
            draw_text(map_name, x + 10, y + 10, size=18, color=WHITE)

            # Boutons Éditer & Suppr si carte personnalisée
            if map_name in custom_maps:
                edit_btn_rect = draw_button_futuriste(screen, y + 6, "Éditer", width=62, height=26, x=x + card_w - 128)
                edit_buttons.append((edit_btn_rect, map_name))
                del_btn_rect = draw_button_futuriste(screen, y + 6, "Suppr", width=58, height=26, x=x + card_w - 62)
                delete_buttons.append((del_btn_rect, map_name))
            elif map_name in presets:
                edit_btn_rect = draw_button_futuriste(screen, y + 6, "Éditer", width=65, height=26, x=x + card_w - 72)
                edit_buttons.append((edit_btn_rect, map_name))

            preview_w, preview_h = 220, 122
            preview_x, preview_y = x + 10, y + 42
            preview_surf = pygame.Surface((preview_w, preview_h))

            if map_name == "Aleatoire":
                preview_surf.fill((10, 10, 25))
                font_q = pygame.font.SysFont("consolas", 36, bold=True)
                q_txt = font_q.render("?", True, (0, 220, 255))
                preview_surf.blit(q_txt, (preview_w // 2 - q_txt.get_width() // 2, preview_h // 2 - q_txt.get_height() // 2))
            else:
                map_val = all_maps_data.get(map_name, [])
                lava_list = []
                if isinstance(map_val, dict):
                    map_bg_name = map_val.get("bg", "Grille Néon Cyber")
                    rects_list = map_val.get("walls", [])
                    lava_list = map_val.get("lava", [])
                else:
                    map_bg_name = preset_bgs.get(map_name, "Grille Néon Cyber")
                    rects_list = map_val

                # Fond miniature réel de la carte
                bg_mini = pygame.transform.scale(generate_background_surface(map_bg_name), (preview_w, preview_h))
                preview_surf.blit(bg_mini, (0, 0))

                # Murs & Lave miniatures
                scale_x = preview_w / WIDTH
                scale_y = preview_h / HEIGHT
                for r_data in rects_list:
                    mini_x = int(r_data[0] * scale_x)
                    mini_y = int(r_data[1] * scale_y)
                    mini_w = max(2, int(r_data[2] * scale_x))
                    mini_h = max(2, int(r_data[3] * scale_y))
                    pygame.draw.rect(preview_surf, (0, 200, 255), (mini_x, mini_y, mini_w, mini_h))
                    pygame.draw.rect(preview_surf, (255, 255, 255), (mini_x, mini_y, mini_w, mini_h), 1)

                for l_data in lava_list:
                    mini_x = int(l_data[0] * scale_x)
                    mini_y = int(l_data[1] * scale_y)
                    mini_w = max(2, int(l_data[2] * scale_x))
                    mini_h = max(2, int(l_data[3] * scale_y))
                    pygame.draw.rect(preview_surf, (255, 80, 0), (mini_x, mini_y, mini_w, mini_h))
                    pygame.draw.rect(preview_surf, (255, 200, 0), (mini_x, mini_y, mini_w, mini_h), 1)

            pygame.draw.rect(preview_surf, (0, 200, 255), (0, 0, preview_w, preview_h), 1)
            screen.blit(preview_surf, (preview_x, preview_y))

            if is_selected:
                draw_text("ACTIF", x + 14, y + card_h - 30, size=16, color=(0, 255, 200))

        # Contrôles de pagination & boutons principaux
        prev_page_btn = None
        next_page_btn = None
        if total_pages > 1:
            prev_page_btn = draw_button_futuriste(screen, HEIGHT - 135, "< Page Précédente", width=190, height=40, x=WIDTH//2 - 250)
            draw_text_center(screen, f"Page {map_page + 1} / {total_pages}", HEIGHT - 125, SUBTITLE_FONT, WHITE)
            next_page_btn = draw_button_futuriste(screen, HEIGHT - 135, "Page Suivante >", width=190, height=40, x=WIDTH//2 + 60)

        editor_btn = draw_button_futuriste(screen, HEIGHT - 75, "Créateur de Cartes", width=250, height=48, x=WIDTH//2 - 270)
        validate_btn = draw_button_futuriste(screen, HEIGHT - 75, "Valider", width=200, height=48, x=WIDTH//2 + 20)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Clic sur Pagination
                if prev_page_btn and prev_page_btn.collidepoint(event.pos):
                    map_page = max(0, map_page - 1)
                    continue
                elif next_page_btn and next_page_btn.collidepoint(event.pos):
                    map_page = min(total_pages - 1, map_page + 1)
                    continue

                # Clic sur Supprimer une carte custom
                deleted = False
                for del_btn, map_name in delete_buttons:
                    if del_btn.collidepoint(event.pos):
                        if map_name in custom_maps:
                            del custom_maps[map_name]
                            save_custom_maps_file(custom_maps)
                            if selected_map_name == map_name:
                                selected_map_name = "Classique"
                                apply_map(selected_map_name)
                            deleted = True
                            break
                if deleted:
                    continue

                # Clic sur Éditer d'une carte
                edited = False
                for edit_btn, map_name in edit_buttons:
                    if edit_btn.collidepoint(event.pos):
                        draw_map_editor(map_to_edit=map_name)
                        edited = True
                        break
                if edited:
                    continue

                for card_rect, map_name in rects:
                    if card_rect.collidepoint(event.pos):
                        selected_map_name = map_name
                        apply_map(selected_map_name)

                if editor_btn.collidepoint(event.pos):
                    draw_map_editor()
                elif validate_btn.collidepoint(event.pos):
                    apply_map(selected_map_name)
                    running = False


# --- Menu Principal Amélioré ---
def draw_start_screen():
    global current_track_index, frame_index, last_frame_time, selected_game_mode, vs_ai_mode, ai_difficulty
    play_menu_music()

    # Particules lumineuses overlay menu
    menu_particles = [{
        "x": random.randint(0, WIDTH),
        "y": random.randint(0, HEIGHT),
        "vy": random.uniform(-0.4, -1.2),
        "vx": random.uniform(-0.2, 0.2),
        "radius": random.randint(2, 4),
        "color": random.choice([(0, 220, 255), (255, 100, 200), (0, 255, 180)])
    } for _ in range(50)]

    # Charger le logo
    logo_img = pygame.image.load("logo.png").convert_alpha()
    logo_w, logo_h = logo_img.get_size()
    scale_factor = 0.26
    logo_img = pygame.transform.scale(logo_img, (int(logo_w * scale_factor), int(logo_h * scale_factor)))

    font_hud = pygame.font.SysFont("consolas", 18, bold=True)
    font_hint = pygame.font.SysFont("consolas", 16)

    while True:
        update_menu_music()

        # 🎥 Fond animé
        now = pygame.time.get_ticks()
        if now - last_frame_time >= FRAME_INTERVAL:
            frame_index = (frame_index + 1) % len(frames)
            last_frame_time = now

        screen.blit(frames[frame_index], (0, 0))

        # ✨ Particules lumineuses overlay
        for p in menu_particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            if p["y"] < 0:
                p["y"] = HEIGHT
                p["x"] = random.randint(0, WIDTH)
            pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), p["radius"])

        # 🪩 Logo Flottant & Pulsant
        logo_float_y = int(8 * math.sin(now * 0.003))
        logo_rect = logo_img.get_rect(center=(WIDTH // 2, HEIGHT // 6 + logo_float_y))

        # Halo néon derrière le logo
        glow_pulse = int(15 * math.sin(now * 0.005))
        glow_surf = pygame.Surface((logo_rect.width + 60, logo_rect.height + 60), pygame.SRCALPHA)
        pygame.draw.ellipse(glow_surf, (0, 200, 255, 40 + glow_pulse), (0, 0, logo_rect.width + 60, logo_rect.height + 60))
        screen.blit(glow_surf, (logo_rect.x - 30, logo_rect.y - 30))
        screen.blit(logo_img, logo_rect)

        # 🎛️ Panneau Conteneur Glassmorphism
        panel_w = 480
        panel_h = 510 if vs_ai_mode else 460
        panel_x, panel_y = WIDTH // 2 - panel_w // 2, HEIGHT // 2 - (240 if vs_ai_mode else 210)
        panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (15, 15, 35, 215), (0, 0, panel_w, panel_h), border_radius=25)
        pygame.draw.rect(panel_surf, (0, 200, 255, 140), (0, 0, panel_w, panel_h), 2, border_radius=25)
        screen.blit(panel_surf, (panel_x, panel_y))

        # --- Boutons du Menu ---
        btn_width, btn_height = 420, 44
        btn_spacing = 52
        start_y = panel_y + 20

        jouer_rect = draw_button_futuriste(screen, start_y, "Jouer", width=btn_width, height=btn_height, x=WIDTH//2 - btn_width//2)

        vs_ai_str = "Adversaire : 1 Joueur (vs IA)" if vs_ai_mode else "Adversaire : 2 Joueurs Local"
        vs_ai_rect = draw_button_futuriste(screen, start_y + btn_spacing, vs_ai_str, width=btn_width, height=btn_height, x=WIDTH//2 - btn_width//2)

        idx = 2
        diff_rect = None
        if vs_ai_mode:
            diff_rect = draw_button_futuriste(screen, start_y + idx * btn_spacing, f"Difficulté IA : {ai_difficulty}", width=btn_width, height=btn_height, x=WIDTH//2 - btn_width//2)
            idx += 1

        mode_rect = draw_button_futuriste(screen, start_y + idx * btn_spacing, f"Mode : {GAME_MODES[selected_game_mode]['title']}", width=btn_width, height=btn_height, x=WIDTH//2 - btn_width//2)
        idx += 1
        carte_rect = draw_button_futuriste(screen, start_y + idx * btn_spacing, f"Carte : {selected_map_name}", width=btn_width, height=btn_height, x=WIDTH//2 - btn_width//2)
        idx += 1
        perso_rect = draw_button_futuriste(screen, start_y + idx * btn_spacing, "Personnaliser", width=btn_width, height=btn_height, x=WIDTH//2 - btn_width//2)
        idx += 1
        settings_rect = draw_button_futuriste(screen, start_y + idx * btn_spacing, "Paramètres", width=btn_width, height=btn_height, x=WIDTH//2 - btn_width//2)
        idx += 1
        quitter_rect = draw_button_futuriste(screen, start_y + idx * btn_spacing, "Quitter", width=btn_width, height=btn_height, x=WIDTH//2 - btn_width//2)

        # HUD Musique (En bas à droite)
        raw_filename = os.path.basename(menu_music_list[current_track_index])
        track_name = os.path.splitext(raw_filename)[0]
        music_hud_text = font_hud.render(f"Musique : {track_name}", True, (0, 220, 255))
        hud_bg = pygame.Surface((music_hud_text.get_width() + 20, 32), pygame.SRCALPHA)
        pygame.draw.rect(hud_bg, (20, 20, 45, 180), (0, 0, music_hud_text.get_width() + 20, 32), border_radius=10)
        screen.blit(hud_bg, (WIDTH - music_hud_text.get_width() - 30, HEIGHT - 45))
        screen.blit(music_hud_text, (WIDTH - music_hud_text.get_width() - 20, HEIGHT - 38))

        # ⌨️ Barre de rappel des contrôles (En bas à gauche)
        p1_hint = font_hint.render("J1 (Bleu)  : [Z,Q,S,D] Dépl | [E] Tir | [A] Pouvoir | [R] Bouclier", True, (0, 220, 255))
        if vs_ai_mode:
            p2_hint = font_hint.render(f"J2 (Rouge) : IA Tactique ({ai_difficulty}) Auto", True, (255, 120, 120))
        else:
            p2_hint = font_hint.render("J2 (Rouge) : [Flèches] Dépl | [CTRL] Tir | [L] Pouvoir | [P] Bouclier", True, (255, 120, 120))
        screen.blit(p1_hint, (25, HEIGHT - 50))
        screen.blit(p2_hint, (25, HEIGHT - 28))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if jouer_rect.collidepoint(event.pos):
                    game()
                elif vs_ai_rect.collidepoint(event.pos):
                    vs_ai_mode = not vs_ai_mode
                elif diff_rect and diff_rect.collidepoint(event.pos):
                    d_idx = AI_DIFFICULTIES.index(ai_difficulty)
                    ai_difficulty = AI_DIFFICULTIES[(d_idx + 1) % len(AI_DIFFICULTIES)]
                elif mode_rect.collidepoint(event.pos):
                    draw_mode_selector_menu()
                elif carte_rect.collidepoint(event.pos):
                    draw_map_selector_menu()
                elif perso_rect.collidepoint(event.pos):
                    perso()
                elif settings_rect.collidepoint(event.pos):
                    draw_settings_menu()
                elif quitter_rect.collidepoint(event.pos):
                    pygame.quit()
                    exit()


def dimmed_heart(img):
    """Retourne une version grisée et transparente du coeur."""
    temp = img.copy()
    temp.fill((100, 100, 100, 150), special_flags=pygame.BLEND_RGBA_MULT)
    return temp



def draw_player_bonuses(y, is_player1=True, bonus_scale=BONUS_SCALE, padding=20, spacing=5):
    """Dessine les bonus d’un joueur sur la barre UI correctement alignés."""
    # Choix des bonus selon le joueur
    bonuses = [
        (shield1, shield_bonus) if is_player1 else (shield2, shield_bonus),
        (sword1, sword_bonus) if is_player1 else (sword2, sword_bonus),
        (speed1, speed_bonus) if is_player1 else (speed2, speed_bonus),
        (reverse1, reverse_bonus) if is_player1 else (reverse2, reverse_bonus),
        (double_shot1, armes_bonus) if is_player1 else (double_shot2, armes_bonus),
        (laser1, laser_bonus) if is_player1 else (laser2, laser_bonus)
    ]

    active_bonuses = [img for active, img in bonuses if active]
    if not active_bonuses:
        return

    total_width = len(active_bonuses) * (bonus_scale + spacing) - spacing
    bonus_offset = 0

    # Pour J1 : de gauche à droite, pour J2 : de droite à gauche
    for image in (active_bonuses if is_player1 else reversed(active_bonuses)):
        scaled = pygame.transform.scale(image, (bonus_scale, bonus_scale))
        if is_player1:
            pos_x = padding + bonus_offset
        else:
            pos_x = WIDTH - padding - total_width + bonus_offset
        screen.blit(scaled, (pos_x, y))
        bonus_offset += bonus_scale + spacing



def create_explosion(x, y, player_color=(150, 255, 150), burst=False):
    """Ajoute une explosion stylisée de particules à la position (x, y) avec la couleur du skin."""
    num_particles = 15 if not burst else 35
    layer_count = 2 if not burst else 3

    for layer in range(layer_count):
        speed_mult = 0.5 + layer * 0.5
        size_mult = 1 + layer * 0.5
        for _ in range(num_particles // layer_count):
            angle = random.uniform(0, 2*math.pi)
            speed = (random.uniform(1, 4) if not burst else random.uniform(2, 6)) * speed_mult
            size = int((random.randint(2, 4) if not burst else random.randint(4, 8)) * size_mult)

            # 🔹 Utiliser la couleur du skin
            color = player_color

            lifetime = random.randint(15, 30)
            if random.random() < 0.3:
                lifetime = random.randint(30, 50)
                speed *= 0.5

            particles.append({
                "x": x,
                "y": y,
                "vx": math.cos(angle) * speed,
                "vy": math.sin(angle) * speed,
                "size": size,
                "color": color,
                "lifetime": lifetime,
                "shrink": 0.95,
                "gravity": 0.1
            })


# variables globales pour chaque joueur
angle_reverse1 = None
angle_reverse2 = None

class ShieldHalo:
    def __init__(self, player):
        self.player = player
        self.particles = []

    def update(self):
        # Générer des particules **autour du joueur** (rayon réduit)
        for _ in range(4):
            angle = random.uniform(0, 2*math.pi)
            dist = random.uniform(0, 10)  # proche du joueur
            vx = math.cos(angle) * random.uniform(0.1, 0.5)
            vy = math.sin(angle) * random.uniform(0.1, 0.5)
            lifetime = random.randint(20, 40)
            self.particles.append({
                "x": self.player.centerx + math.cos(angle)*dist,
                "y": self.player.centery + math.sin(angle)*dist,
                "vx": vx,
                "vy": vy,
                "lifetime": lifetime,
                "size": random.randint(2, 4),
                "alpha": 180
            })

        # Mettre à jour les particules
        for p in self.particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["lifetime"] -= 1
            p["alpha"] = max(0, p["alpha"] - 5)
            if p["lifetime"] <= 0:
                self.particles.remove(p)

    def draw(self, surface):
        # Cercle principal complet pulsant
        pulse = 10 * math.sin(pygame.time.get_ticks() * 0.008)
        radius = PLAYER_SIZE + 20 + int(pulse)

        # Surface transparente pour halo complet
        halo_surf = pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
        for r in range(radius, 0, -1):
            alpha = max(0, 120 * (r / radius))
            pygame.draw.circle(halo_surf, (0, 200, 255, int(alpha)), (radius, radius), r)

        # Centrer le halo sur le joueur
        surface.blit(halo_surf, (self.player.centerx - radius, self.player.centery - radius))
        
        # Particules du halo
        for p in self.particles:
            pygame.draw.circle(surface, (0, 200, 255), (int(p["x"]), int(p["y"])), p["size"])

shield1_halo = ShieldHalo(player1)
shield2_halo = ShieldHalo(player2)

def reset_game():
    global life1, life2, ammo1, ammo2
    global bullets1, bullets2, bonus_list
    global reload_timer1, reload_timer2
    global press_time1, press_time2, burst_fired1, burst_fired2
    global flash1, flash2
    global speed_multiplier1, speed_multiplier2
    global shield1, shield2, sword1, sword2, speed1, speed2, reverse1, reverse2
    global double_shot1, double_shot2, laser1, laser2
    global shield_active1, shield_active2
    global ability_active1, ability_active2
    global ability_timer1, ability_timer2
    global ability_cooldown1, ability_cooldown2
    global player1_shield, player2_shield
    global player1_invisible, player2_invisible
    global double_timer1, double_timer2
    global laser_timer1, laser_timer2
    global ai_last_shot_time, ai_last_decision_time, ai_stuck_counter, ai_last_pos, ai_is_aligned, ai_target_last_y

    # --- Réinitialiser positions ---
    player1.x, player1.y = 100, HEIGHT // 2 - PLAYER_SIZE // 2
    player2.x, player2.y = WIDTH - 150, HEIGHT // 2 - PLAYER_SIZE // 2

    # --- Réinitialiser multiplicateurs et bonus ---
    speed_multiplier1 = speed_multiplier2 = 1
    shield1 = shield2 = sword1 = sword2 = speed1 = speed2 = reverse1 = reverse2 = False
    double_shot1 = double_shot2 = laser1 = laser2 = False
    shield_active1 = shield_active2 = False
    player1_shield = player2_shield = 0
    player1_invisible = player2_invisible = False

    # --- Réinitialiser timers et cooldowns ---
    ability_active1 = ability_active2 = False
    ability_timer1 = ability_timer2 = 0
    ability_cooldown1 = ability_cooldown2 = 0
    double_timer1 = double_timer2 = 0
    laser_timer1 = laser_timer2 = 0

    # --- Vies et munitions de base ---
    life1 = life2 = 0  # sera corrigé par apply_skin_effects
    ammo1 = ammo2 = MAX_AMMO

    # --- Clear projectiles et bonus ---
    bullets1.clear()
    bullets2.clear()
    bonus_list.clear()

    # --- Réinitialiser timers de munitions et pressions ---
    reload_timer1 = reload_timer2 = 0
    press_time1 = press_time2 = None
    burst_fired1 = burst_fired2 = False
    flash1 = flash2 = 0
    ai_last_shot_time = 0
    ai_last_decision_time = 0
    ai_stuck_counter = 0
    ai_last_pos = None
    ai_is_aligned = False
    ai_target_last_y = None

    # --- Réinitialiser les statistiques de match ---
    global match_stats
    match_stats = {
        1: {"shots_fired": 0, "shots_hit": 0, "damage_dealt": 0, "bonuses_collected": 0, "abilities_used": 0},
        2: {"shots_fired": 0, "shots_hit": 0, "damage_dealt": 0, "bonuses_collected": 0, "abilities_used": 0}
    }

    # --- Appliquer effets de skins ---
    apply_skin_effects()

    # --- Mettre les vies à jour après effets de skins ---
    global player1_max_health, player2_max_health
    life1 = player1_max_health
    life2 = player2_max_health





def trigger_slow_motion_kill(loser_rect):
    """Déclenche un ralenti spectaculaire lors du coup de grâce avec flash et particules."""
    # Grosses explosions stylisées à la position du vaincu
    create_explosion(loser_rect.centerx, loser_rect.centery, player_color=(255, 255, 255), burst=True)
    create_explosion(loser_rect.centerx, loser_rect.centery, player_color=(255, 50, 50), burst=True)
    
    # 50 frames de ralenti cinématographique (~2.5 secondes)
    for frame in range(50):
        clock.tick(20)  # Ralentit le framerate pour l'effet Slow-Motion
        
        # Animer doucement les particules
        for p in particles[:]:
            p["x"] += p.get("vx", 0) * 0.3
            p["y"] += p.get("vy", 0) * 0.3
            p["lifetime"] -= 1
            if p["lifetime"] <= 0:
                particles.remove(p)
                
        # Rendu de la scène de jeu
        screen.blit(current_bg_surface, (0, 0))
        draw_bonuses()
        draw_bullets_and_particles()
        for w in walls:
            wall_img_scaled = pygame.transform.scale(wall_img_original, (w.width, w.height))
            screen.blit(wall_img_scaled, (w.x, w.y))
        draw_ui_bar()
        
        # Flash blanc dégressif sur les premières frames
        if frame < 20:
            flash_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            alpha = max(0, 220 - frame * 11)
            flash_surf.fill((255, 255, 255, alpha))
            screen.blit(flash_surf, (0, 0))
            
        pygame.display.flip()


def show_win_screen(winner):
    """
    Affiche l'écran de bilan et statistiques de fin de match.
    """
    win_font = pygame.font.SysFont("comicsansms", 54, bold=True)
    sub_font = pygame.font.SysFont("comicsansms", 22)
    button_width, button_height = 280, 60
    button_y = HEIGHT - 85

    waiting = True

    while waiting:
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = pygame.mouse.get_pressed()[0]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                    waiting = False

        # Fond néon sombre
        screen.fill((12, 12, 28))

        # Titre Gagnant
        winner_color = (0, 255, 200) if "1" in winner or "Bleu" in winner else (255, 100, 100)
        draw_text_center(screen, f"VICTOIRE DU {winner.upper()} !", HEIGHT // 14, win_font, winner_color)

        # Cartes Statistiques côte à côte
        card_w, card_h = 420, 320
        card_y = HEIGHT // 4 + 10

        def draw_stat_card(x, player_num, title, border_color):
            card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
            pygame.draw.rect(card_surf, (30, 30, 60, 230), (0, 0, card_w, card_h), border_radius=20)
            pygame.draw.rect(card_surf, (*border_color, 160), (0, 0, card_w, card_h), 3, border_radius=20)
            screen.blit(card_surf, (x, card_y))

            # Titre Joueur
            draw_text(title, x + 20, card_y + 15, size=30, color=border_color)
            pygame.draw.line(screen, border_color, (x + 20, card_y + 55), (x + card_w - 20, card_y + 55), 2)

            # Calculs stats
            st = match_stats[player_num]
            shots_fired = st["shots_fired"]
            shots_hit = st["shots_hit"]
            accuracy = int((shots_hit / shots_fired * 100)) if shots_fired > 0 else 0

            lines = [
                f"Précision de tir  : {accuracy}% ({shots_hit}/{shots_fired})",
                f"Dégâts infligés  : {st['damage_dealt']} PV",
                f"Bonus ramassés   : {st['bonuses_collected']}",
                f"Capacités utilisées: {st['abilities_used']}"
            ]

            for idx, line in enumerate(lines):
                draw_text(line, x + 25, card_y + 75 + idx * 55, size=24, color=WHITE)

        # Dessin carte J1 et J2
        draw_stat_card(WIDTH // 2 - card_w - 25, 1, "Joueur 1 (Bleu)", (0, 255, 200))
        draw_stat_card(WIDTH // 2 + 25, 2, "Joueur 2 (Rouge)", (255, 100, 100))

        # Sous-texte
        draw_text_center(screen, "Appuyez sur ENTER ou cliquez sur Relancer", button_y - 45, sub_font, (180, 180, 220))

        # Bouton Relancer futuriste
        relancer_btn = draw_button_futuriste(screen, button_y, "Relancer", width=button_width, height=button_height, x=WIDTH//2 - button_width//2)
        if relancer_btn.collidepoint(mouse_pos) and mouse_click:
            waiting = False

        pygame.display.flip()

def reset_round():
    """Réinitialise le terrain pour la manche suivante en BO3 sans effacer les stats globales."""
    global life1, life2, ammo1, ammo2
    global bullets1, bullets2, bonus_list
    global reload_timer1, reload_timer2
    global press_time1, press_time2, burst_fired1, burst_fired2
    global flash1, flash2, screen_shake
    global speed_multiplier1, speed_multiplier2
    global shield1, shield2, sword1, sword2, speed1, speed2, reverse1, reverse2
    global double_shot1, double_shot2, laser1, laser2
    global shield_active1, shield_active2
    global ability_active1, ability_active2
    global ability_timer1, ability_timer2
    global ability_cooldown1, ability_cooldown2
    global player1_shield, player2_shield
    global player1_invisible, player2_invisible
    global double_timer1, double_timer2
    global laser_timer1, laser_timer2

    player1.x, player1.y = 100, HEIGHT // 2 - PLAYER_SIZE // 2
    player2.x, player2.y = WIDTH - 150, HEIGHT // 2 - PLAYER_SIZE // 2

    speed_multiplier1 = speed_multiplier2 = 1
    shield1 = shield2 = sword1 = sword2 = speed1 = speed2 = reverse1 = reverse2 = False
    double_shot1 = double_shot2 = laser1 = laser2 = False
    shield_active1 = shield_active2 = False
    player1_shield = player2_shield = 0
    player1_invisible = player2_invisible = False

    ability_active1 = ability_active2 = False
    ability_timer1 = ability_timer2 = 0
    ability_cooldown1 = ability_cooldown2 = 0
    double_timer1 = double_timer2 = 0
    laser_timer1 = laser_timer2 = 0

    ammo1 = ammo2 = MAX_AMMO
    bullets1.clear()
    bullets2.clear()
    bonus_list.clear()

    reload_timer1 = reload_timer2 = 0
    press_time1 = press_time2 = None
    burst_fired1 = burst_fired2 = False
    flash1 = flash2 = 0
    screen_shake = 0

    apply_skin_effects()
    global player1_max_health, player2_max_health
    life1 = player1_max_health
    life2 = player2_max_health

    # Charger la carte sélectionnée pour la nouvelle manche
    apply_map(selected_map_name)


def show_round_win_screen(round_winner_id, bo3_wins):
    """Affiche un écran de transition entre 2 manches de BO3 avec choix de carte."""
    win_font = pygame.font.SysFont("comicsansms", 44, bold=True)
    sub_font = pygame.font.SysFont("comicsansms", 24)
    waiting = True
    btn_w, btn_h = 260, 52
    btn_y = HEIGHT - 110

    while waiting:
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_click = True
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    waiting = False

        screen.fill((12, 12, 30))

        winner_str = f"Joueur {round_winner_id}"
        winner_color = (0, 255, 200) if round_winner_id == 1 else (255, 100, 100)
        draw_text_center(screen, f"MANCHE GAGNÉE PAR LE {winner_str.upper()} !", HEIGHT // 3.5, win_font, winner_color)

        score_text = f"SCORE BO3 : Joueur 1 [{bo3_wins[1]}]  -  [{bo3_wins[2]}] Joueur 2"
        draw_text_center(screen, score_text, HEIGHT // 2.2, sub_font, WHITE)

        map_info = f"Carte actuelle : {selected_map_name}"
        draw_text_center(screen, map_info, HEIGHT // 1.8, sub_font, (0, 220, 255))

        next_round_btn = draw_button_futuriste(screen, btn_y, "Manche Suivante", width=btn_w, height=btn_h, x=WIDTH//2 - btn_w - 15)
        change_map_btn = draw_button_futuriste(screen, btn_y, "Changer de Carte", width=btn_w, height=btn_h, x=WIDTH//2 + 15)

        if mouse_click:
            if next_round_btn.collidepoint(mouse_pos):
                waiting = False
            elif change_map_btn.collidepoint(mouse_pos):
                draw_map_selector_menu(in_bo3=True)

        pygame.display.flip()
        
global swap_flash_timer
swap_flash_timer = 0
scheduled_double_shots = []  # 👈 tirs différés

angle_player_shoot = []
# --- Au début du script, global ---
global last_sword_hit
last_sword_hit = {1: 0, 2: 0}  # cooldown épée
SWORD_COOLDOWN = 1000  # ms
FLASH_DURATION = 30    # durée du flash pour fondu
# Couleurs selon les skins
skin_colors = {
    "player1.png": (50, 150, 255),       # bleu classique
    "creeper.jpg": (0, 255, 0),          # vert creeper
    "futurist.png": (0, 13, 153),       # futuriste violet
    "player2.png": (255, 50, 50),        # rouge classique
    "creeperpink.jpg": (255, 100, 200),  # rose creeper
    "futurist_red.png": (204, 0, 0),   # futuriste orange
    "dark_ninja.png": (10, 0, 10),
    "halo.png": (0, 100, 0),
}

shock_effects = []  # liste globale


def draw_shock_effects():
    """Dessine des ondes de choc stylées avec particules et dégradés."""
    if not shock_effects:
        return

    surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)

    for effect in shock_effects[:]:
        x = effect["x"]
        y = effect["y"] + 15  # position "au sol"

        # --- Fissures lumineuses ---
        for _ in range(5):
            angle = random.uniform(0, 2*math.pi)
            radius = random.uniform(20, 60)
            end_x = x + int(radius * math.cos(angle))
            end_y = y + int(radius * math.sin(angle))
            alpha = max(0, int(255 * (effect["duration"] / effect["max_duration"])))

            color = (
                255,
                int(255 * (effect["duration"] / effect["max_duration"])),
                50
            )

            pygame.draw.line(surf, (*color, alpha), (x, y), (end_x, end_y), 2)

            if len(particles) < 200:
                speed = random.uniform(2, 5)
                size = random.randint(2, 4)
                lifetime = random.randint(15, 25)
                particles.append({
                    "x": x,
                    "y": y,
                    "vx": math.cos(angle) * speed,
                    "vy": math.sin(angle) * speed,
                    "size": size,
                    "color": (255, 50, 50),
                    "lifetime": lifetime,
                    "shrink": 0.92,
                    "gravity": 0.05
                })

        # --- Ondes concentriques ---
        for i in range(1, 4):
            radius = int((effect["max_duration"] - effect["duration"]) * 10 * i / 3)
            pygame.draw.circle(
                surf,
                (255, 200, 50, max(0, 150 - i*40)),
                (x, y),
                radius,
                2
            )

        effect["duration"] -= 1
        if effect["duration"] <= 0:
            shock_effects.remove(effect)

    screen.blit(surf, (0, 0))



def update_abilities_timers():
    """Décrémente les cooldowns et désactive les capacités si le timer est passé."""
    global ability_cooldown1, ability_cooldown2
    global ability_active1, ability_active2
    global ability_timer1, ability_timer2
    global player1_shield, player2_shield
    global player1_invisible, player2_invisible
    global double_shot1, double_shot2

    now = pygame.time.get_ticks()
    dt = clock.get_time()

    # --- Joueur 1 ---
    if ability_active1 and now > ability_timer1:
        ability_active1 = False
        player1_shield = 0
        player1_invisible = False
        double_shot1 = False

    ability_cooldown1 = max(ability_cooldown1 - dt, 0)

    # --- Joueur 2 ---
    if ability_active2 and now > ability_timer2:
        ability_active2 = False
        player2_shield = 0
        player2_invisible = False
        double_shot2 = False

    ability_cooldown2 = max(ability_cooldown2 - dt, 0)


def activate_ability(player_idx, keys, key_activate, player_id):
    """Active la capacité du joueur si cooldown terminé et touche pressée."""
    global ability_active1, ability_active2
    global ability_timer1, ability_timer2
    global ability_cooldown1, ability_cooldown2
    global player1_shield, player2_shield, shield1, shield2
    global player1_invisible, player2_invisible
    global double_shot1, double_shot2, double_timer1, double_timer2
    global life1, life2
    global player1, player2
    global player1_knockback, player2_knockback
    now = pygame.time.get_ticks()

    if player_id == 1:
        active = ability_active1
        cooldown = ability_cooldown1
    else:
        active = ability_active2
        cooldown = ability_cooldown2

    # Activation uniquement si cooldown terminé et touche pressée
    if not active and cooldown <= 0 and keys[key_activate]:
        duration = 0
        cd = 0
        match_stats[player_id]["abilities_used"] += 1

        if player_idx == 1:  # Creeper vert : bouclier léger
            duration = 3000
            cd = 10000
            if player_id == 1:
                shield1 = True           # permet d'activer via touche R
                ability_active1 = True   # marque la capacité comme active
                ability_timer1 = now + duration
            else:
                shield2 = True
                ability_active2 = True
                ability_timer2 = now + duration



        elif player_idx == 2:  # Futuriste bleu : téléportation à travers les murs (180px)
            TELEPORT_DIST = 180
            player = player1 if player_id == 1 else player2
            other_player = player2 if player_id == 1 else player1

            # Direction du saut (clavier pour joueur humain, évitement tactique pour l'IA)
            direction = 1 if player_id == 1 else -1
            if player_id == 1:
                if keys[pygame.K_d]: direction = 1
                elif keys[pygame.K_q]: direction = -1
            else:
                if keys[pygame.K_RIGHT]: direction = 1
                elif keys[pygame.K_LEFT]: direction = -1
                else:
                    # IA : s'éloigner si l'adversaire a l'épée ou s'approche
                    if other_player.centerx < player.centerx:
                        direction = 1
                    else:
                        direction = -1

            # Particules sur la position de départ (effet dématérialisation)
            for _ in range(10):
                particles.append({
                    "x": player.centerx, "y": player.centery,
                    "vx": random.uniform(-3, 3), "vy": random.uniform(-3, 3),
                    "size": random.randint(3, 6), "color": (0, 220, 255),
                    "lifetime": 15
                })

            target_x = max(0, min(WIDTH - PLAYER_SIZE, player.x + direction * TELEPORT_DIST))

            # Calcul de la destination valide (permet de traverser les murs !)
            best_x = player.x
            test_rect = player.copy()
            test_rect.x = target_x

            is_wall_free = not any(test_rect.colliderect(w) for w in walls)
            is_lava_free = not any(test_rect.colliderect(l) for l in lava_blocks)

            if is_wall_free and is_lava_free:
                best_x = target_x
            else:
                # Si le spot exact de destination tombe DANS un mur ou de la lave,
                # recherche du spot valide le plus éloigné disponible le long du saut
                for step in range(TELEPORT_DIST, 0, -10):
                    cand_x = max(0, min(WIDTH - PLAYER_SIZE, player.x + direction * step))
                    test_rect.x = cand_x
                    if not any(test_rect.colliderect(w) for w in walls) and not any(test_rect.colliderect(l) for l in lava_blocks):
                        best_x = cand_x
                        break

            player.x = best_x

            # Particules sur la position d'arrivée (effet rematérialisation)
            for _ in range(10):
                particles.append({
                    "x": player.centerx, "y": player.centery,
                    "vx": random.uniform(-3, 3), "vy": random.uniform(-3, 3),
                    "size": random.randint(3, 6), "color": (0, 255, 255),
                    "lifetime": 15
                })

            duration = 0
            cd = 7000


        elif player_idx == 4:  # Creeper rose : soin léger
            if player_id == 1:
                life1 = min(life1 + 2, player1_max_health)
            else:
                life2 = min(life2 + 2, player2_max_health)
            duration = 0
            cd = 12000

        elif player_idx == 5:  # Futuriste rouge : double tir
            if player_id == 1:
                double_shot1 = True
                double_timer1 = now + 3000
            else:
                double_shot2 = True
                double_timer2 = now + 3000
            duration = 3000
            cd = 10000

        elif player_idx == 6:  # Ninja noir : invisibilité courte
            if player_id == 1: player1_invisible = True
            else: player2_invisible = True
            duration = 3000
            cd = 10000

        elif player_idx == 7:  # Soldat : onde de choc
            duration = 0  # effet instantané sur la capacité
            cd = 12000   # cooldown 12s

            target = player2 if player_id == 1 else player1
            source = player1 if player_id == 1 else player2

            dx = target.centerx - source.centerx
            dy = target.centery - source.centery
            distance = max(math.hypot(dx, dy), 1)

            MAX_SHOCK_RANGE = 800.0
            if distance < MAX_SHOCK_RANGE:
                proximity_factor = (MAX_SHOCK_RANGE - distance) / MAX_SHOCK_RANGE
                
                # Impulsion de vitesse augmentée et spectaculaire (jusqu'à 85 px/frame au CàC)
                push_speed = 15.0 + 70.0 * (proximity_factor ** 1.1)

                # Dégâts si l'ennemi est à proximité rapprochée (< 300px)
                if distance < 300:
                    match_stats[player_id]["damage_dealt"] += 1
                    if player_id == 1:
                        life2 = max(life2 - 1, 0)
                    else:
                        life1 = max(life1 - 1, 0)

                # Impulsion de balayage physique proportionnelle à la proximité
                kb_vx = push_speed * (dx / distance)
                kb_vy = push_speed * (dy / distance)

                if target == player1:
                    player1_knockback = [kb_vx, kb_vy]
                else:
                    player2_knockback = [kb_vx, kb_vy]

            create_shock_effect(source.centerx, source.centery)



        # --- Mise à jour des cooldowns et timers ---
        if player_id == 1:
            ability_cooldown1 = cd
            if duration > 0:
                ability_active1 = True
                ability_timer1 = now + duration
        else:
            ability_cooldown2 = cd
            if duration > 0:
                ability_active2 = True
                ability_timer2 = now + duration


def game():
    global ammo1, ammo2, press_time1, press_time2, burst_fired1, burst_fired2
    global reload_timer1, reload_timer2
    global shield1, shield2, shield_active1, shield_active2
    global life1, life2
    global reverse1, reverse2, reverse_timer1, reverse_timer2
    global speed1, speed2, speed_timer1, speed_timer2
    global sword1, sword2, sword_timer1, sword_timer2
    global bonus_list, bonus_timer
    global bullets1, bullets2
    global angle_player_shoot
    global angle_reverse1, angle_reverse2
    global double_shot1, double_shot2, double_timer1, double_timer2
    global scheduled_double_shots
    global skin_colors
    global laser1, laser2, laser_timer1, laser_timer2
    global player1_speed, player2_speed
    global player1_max_health, player2_max_health
    global selected_game_mode, vs_ai_mode, ai_difficulty
    global screen_shake
    
    flash1 = flash2 = 0
    screen_shake = 0
    running = True
    
    ability_active1 = ability_active2 = False
    ability_cooldown1 = ability_cooldown2 = 0
    ability_timer1 = ability_timer2 = 0
    player1_invisible = player2_invisible = False
    player1_shield = player2_shield = 0

    # --- Charger la carte sélectionnée ---
    apply_map(selected_map_name)

    # --- Mode BO3 ---
    bo3_wins = {1: 0, 2: 0} if selected_game_mode == "BO3" else None

    # --- Mode Sudden Death (Zone Rétrécie) ---
    game_frame_count = 0
    zone_w, zone_h = float(WIDTH), float(HEIGHT)
    zone_x, zone_y = 0.0, 0.0
    min_zone_w, min_zone_h = 360.0, 280.0
    shrink_delay = 360  # 6s de duel avant le début du rétrécissement
    shrink_speed = 0.12 # Rétrécissement très progressif et fluide
    zone_damage_timer1 = zone_damage_timer2 = 0

    while running:
        clock.tick(60)
        now = pygame.time.get_ticks()
        game_frame_count += 1
        keys = pygame.key.get_pressed()

        # --- Logique Zone Rétrécie (Sudden Death) ---
        safe_rect = None
        if selected_game_mode == "SUDDEN_DEATH":
            if game_frame_count > shrink_delay:
                if zone_w > min_zone_w:
                    zone_w = max(min_zone_w, zone_w - shrink_speed * 2)
                    zone_x = (WIDTH - zone_w) / 2
                if zone_h > min_zone_h:
                    zone_h = max(min_zone_h, zone_h - shrink_speed * 2)
                    zone_y = (HEIGHT - zone_h) / 2

            safe_rect = pygame.Rect(int(zone_x), int(zone_y), int(zone_w), int(zone_h))

        if vs_ai_mode:
            ai_keys = update_tactical_ai(
                player2, player1,
                walls, lava_blocks,
                bonus_list, ai_difficulty,
                safe_rect=safe_rect
            )
            keys = KeyWrapper(keys, ai_keys)

        # Activations de bouclier (supporte clavier physique et IA via KeyWrapper)
        if keys[pygame.K_r] and shield1:
            shield_active1 = True
            shield1 = False
            shield_sound.play()
        if keys[pygame.K_p] and shield2:
            shield_active2 = True
            shield2 = False
            shield_sound.play()

        # Activation capacités
        activate_ability(index1, keys, pygame.K_a, 1)
        activate_ability(index2, keys, pygame.K_l, 2)

        # Mise à jour des timers et désactivation si fini
        update_abilities_timers()

        # --- Gestion timers ---
        for i in [1, 2]:
            if i == 1:
                if ability_active1 and now > ability_timer1:
                    ability_active1 = False
                    player1_invisible = False
                    player1_shield = 0
                if ability_cooldown1 > 0:
                    ability_cooldown1 -= clock.get_time()
            else:
                if ability_active2 and now > ability_timer2:
                    ability_active2 = False
                    player2_invisible = False
                    player2_shield = 0
                if ability_cooldown2 > 0:
                    ability_cooldown2 -= clock.get_time()

        # --- Événements ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and shield1:
                    shield_active1 = True
                    shield1 = False
                    shield_sound.play()
                if event.key == pygame.K_p and shield2:
                    shield_active2 = True
                    shield2 = False
                    shield_sound.play()

        # --- Dégâts Zone Rétrécie (Sudden Death) ---
        if selected_game_mode == "SUDDEN_DEATH" and safe_rect:
            if not safe_rect.contains(player1):
                if now > zone_damage_timer1:
                    life1 = max(0, life1 - 1)
                    flash1 = FLASH_DURATION
                    zone_damage_timer1 = now + 1000
                    for _ in range(8):
                        particles.append({
                            "x": player1.centerx, "y": player1.centery,
                            "vx": random.uniform(-2, 2), "vy": random.uniform(-2, 2),
                            "size": random.randint(3, 6), "color": (255, 60, 0),
                            "lifetime": 20
                        })

            if not safe_rect.contains(player2):
                if now > zone_damage_timer2:
                    life2 = max(0, life2 - 1)
                    flash2 = FLASH_DURATION
                    zone_damage_timer2 = now + 1000
                    for _ in range(8):
                        particles.append({
                            "x": player2.centerx, "y": player2.centery,
                            "vx": random.uniform(-2, 2), "vy": random.uniform(-2, 2),
                            "size": random.randint(3, 6), "color": (255, 60, 0),
                            "lifetime": 20
                        })

        # --- Dessin des fissures et particules (shock_effects) ---
        draw_shock_effects()

        # --- Mise à jour des particules ---
        for p in particles[:]:
            vx = p.get("vx", 0)
            vy = p.get("vy", 0)
            gravity = p.get("gravity", 0)
            shrink = p.get("shrink", 1)
            lifetime = p.get("lifetime", 0)
            size = p.get("size", 1)
            color = p.get("color", (255, 255, 255))

            p["x"] += vx
            p["y"] += vy
            p["vy"] += gravity
            p["size"] *= shrink
            p["lifetime"] -= 1

            if p["lifetime"] <= 0 or p["size"] < 0.5:
                particles.remove(p)
            else:
                pygame.draw.rect(screen, color, (int(p["x"]), int(p["y"]), int(p["size"]), int(p["size"])))

        # --- Tir normal ---
        def handle_tir(player, bullets, press_time, ammo, key, reverse_active, player_id):
            global angle_reverse1, angle_reverse2, scheduled_double_shots

            now = pygame.time.get_ticks()
            sword_active = sword1 if player == player1 else sword2

            speed = BULLET_SPEED
            if player_id == 1 and laser1 and now < laser_timer1:
                speed += 20
            elif player_id == 2 and laser2 and now < laser_timer2:
                speed += 20

            if not sword_active:
                if keys[key]:
                    if press_time is None:
                        press_time = now
                else:
                    if press_time is not None:
                        duration = now - press_time
                        if duration < BURST_HOLD_TIME and ammo > 0:
                            angle = 0 if player == player1 else math.pi
                            if reverse_active:
                                angle = math.pi if player == player1 else 0

                            vx = speed * math.cos(angle)
                            vy = speed * math.sin(angle)
                            rect = pygame.Rect(
                                player.x + PLAYER_SIZE if player == player1 else player.x - 10,
                                player.y + PLAYER_SIZE//2 - 5,
                                10, 10
                            )
                            is_laser = (player_id == 1 and laser1 and now < laser_timer1) or \
                                       (player_id == 2 and laser2 and now < laser_timer2)
                            (laser_sound if is_laser else shot_sound).play()

                            bullets.append({
                                "rect": rect,
                                "burst": False,
                                "vx": vx,
                                "vy": vy,
                                "angle": angle,
                                "laser": is_laser
                            })

                            ammo -= 1
                            match_stats[player_id]["shots_fired"] += 1

                            if player_id == 1 and double_shot1 and now < double_timer1:
                                scheduled_double_shots.append({"when": now + 100, "player": 1, "angle": angle})
                            elif player_id == 2 and double_shot2 and now < double_timer2:
                                scheduled_double_shots.append({"when": now + 100, "player": 2, "angle": angle})

                        press_time = None

            return press_time, ammo

        # --- Tir burst ---
        def handle_burst(player, bullets, press_time, burst_fired, ammo, direction):
            sword_active = sword1 if player == player1 else sword2
            if press_time is not None and not burst_fired and ammo >= 4 and not sword_active:
                if now - press_time >= BURST_HOLD_TIME:
                    angle = 0 if direction == 1 else math.pi
                    rect = pygame.Rect(player.x + PLAYER_SIZE if player == player1 else player.x - 10,
                                       player.y + PLAYER_SIZE//2 - 5, 10, 10)
                    burst_sound.play()
                    bullets.append({
                        "rect": rect,
                        "burst": True,
                        "vx": BURST_SPEED * direction,
                        "vy": 0,
                        "angle": angle
                    })
                    ammo -= 4
                    shooter_id = 1 if player == player1 else 2
                    match_stats[shooter_id]["shots_fired"] += 4
                    burst_fired = True
                    press_time = None
            else:
                burst_fired = False
            return ammo, burst_fired, press_time

        # --- Appel tir/burst ---
        ammo1, burst_fired1, press_time1 = handle_burst(player1, bullets1, press_time1, burst_fired1, ammo1, 1)
        ammo2, burst_fired2, press_time2 = handle_burst(player2, bullets2, press_time2, burst_fired2, ammo2, -1)

        press_time1, ammo1 = handle_tir(player1, bullets1, press_time1, ammo1, pygame.K_e, reverse1, 1)
        press_time2, ammo2 = handle_tir(player2, bullets2, press_time2, ammo2, pygame.K_RCTRL, reverse2, 2)

        # --- Tir différé ---
        for sd in scheduled_double_shots[:]:
            if now >= sd["when"]:
                if sd["player"] == 1 and ammo1 > 0:
                    vx = BULLET_SPEED * math.cos(sd["angle"])
                    vy = BULLET_SPEED * math.sin(sd["angle"])
                    rect = pygame.Rect(player1.x + PLAYER_SIZE, player1.y + PLAYER_SIZE//2 - 5, 10, 10)
                    bullets1.append({"rect": rect, "burst": False, "vx": vx, "vy": vy, "angle": sd["angle"]})
                    ammo1 -= 1
                elif sd["player"] == 2 and ammo2 > 0:
                    vx = BULLET_SPEED * math.cos(sd["angle"])
                    vy = BULLET_SPEED * math.sin(sd["angle"])
                    rect = pygame.Rect(player2.x - 10, player2.y + PLAYER_SIZE//2 - 5, 10, 10)
                    bullets2.append({"rect": rect, "burst": False, "vx": vx, "vy": vy, "angle": sd["angle"]})
                    ammo2 -= 1
                scheduled_double_shots.remove(sd)

        # --- Recharge munitions séquentielle (1 balle par RELOAD_TIME) ---
        if ammo1 < MAX_AMMO:
            if reload_timer1 == 0:
                reload_timer1 = now + RELOAD_TIME
            elif now >= reload_timer1:
                ammo1 += 1
                reload_timer1 = now + RELOAD_TIME if ammo1 < MAX_AMMO else 0
        else:
            reload_timer1 = 0

        if ammo2 < MAX_AMMO:
            if reload_timer2 == 0:
                reload_timer2 = now + RELOAD_TIME
            elif now >= reload_timer2:
                ammo2 += 1
                reload_timer2 = now + RELOAD_TIME if ammo2 < MAX_AMMO else 0
        else:
            reload_timer2 = 0

        # --- Mouvement joueurs ---
        for rect, up, down, left, right, speed in [
            (player1, pygame.K_z, pygame.K_s, pygame.K_q, pygame.K_d, player1_speed),
            (player2, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT, player2_speed)
        ]:
            dx = dy = 0
            current_speed = speed
            if keys[up]: dy = -current_speed
            if keys[down]: dy = current_speed
            if keys[left]: dx = -current_speed
            if keys[right]: dx = current_speed

            step_x = int(abs(dx))
            for _ in range(step_x):
                rect.x += 1 if dx > 0 else -1
                if any(rect.colliderect(w) for w in walls):
                    rect.x -= 1 if dx > 0 else -1
                    break
            step_y = int(abs(dy))
            for _ in range(step_y):
                rect.y += 1 if dy > 0 else -1
                if any(rect.colliderect(w) for w in walls):
                    rect.y -= 1 if dy > 0 else -1
                    break
            rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

        # --- Application du Balayage physique (Knockback Onde de Choc) ---
        global player1_knockback, player2_knockback
        for p, kb in [(player1, player1_knockback), (player2, player2_knockback)]:
            if abs(kb[0]) > 0.1 or abs(kb[1]) > 0.1:
                step_x = int(abs(kb[0]))
                dir_x = 1 if kb[0] > 0 else -1
                for _ in range(step_x):
                    p.x += dir_x
                    if any(p.colliderect(w) for w in walls):
                        p.x -= dir_x
                        kb[0] = 0
                        break
                step_y = int(abs(kb[1]))
                dir_y = 1 if kb[1] > 0 else -1
                for _ in range(step_y):
                    p.y += dir_y
                    if any(p.colliderect(w) for w in walls):
                        p.y -= dir_y
                        kb[1] = 0
                        break
                p.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))

                # Effet visuel d'expulsion : Traînée de poussière/étincelles pendant le vol
                if random.random() < 0.6:
                    particles.append({
                        "x": p.centerx, "y": p.centery,
                        "vx": random.uniform(-2, 2), "vy": random.uniform(-2, 2),
                        "size": random.randint(3, 7),
                        "color": random.choice([(0, 240, 255), (255, 180, 0), (255, 255, 255)]),
                        "lifetime": 16, "shrink": 0.9
                    })

                kb[0] *= 0.925
                kb[1] *= 0.925
                if abs(kb[0]) < 0.2: kb[0] = 0
                if abs(kb[1]) < 0.2: kb[1] = 0

        # --- Détection de la Lave (Mort Instantanée) ---
        if lava_blocks:
            for p, p_id in [(player1, 1), (player2, 2)]:
                if any(p.colliderect(l_rect) for l_rect in lava_blocks):
                    if p_id == 1 and life1 > 0:
                        life1 = 0
                        flash1 = FLASH_DURATION
                    elif p_id == 2 and life2 > 0:
                        life2 = 0
                        flash2 = FLASH_DURATION

                    for _ in range(15):
                        particles.append({
                            "x": p.centerx, "y": p.centery,
                            "vx": random.uniform(-3, 3), "vy": random.uniform(-4, -1),
                            "size": random.randint(4, 9), "color": (255, random.randint(80, 200), 0),
                            "lifetime": 25, "gravity": 0.1
                        })

        # --- Déplacement balles ---
        for bullets, target, shield_active, flash_var, life_var, skin_filename, player_id in [
            (bullets1, player2, shield_active2, 'flash2', 'life2', player1_skin_filename, 1),
            (bullets2, player1, shield_active1, 'flash1', 'life1', player2_skin_filename, 2)
        ]:
            for b in bullets[:]:
                b["rect"].x += b["vx"]
                b["rect"].y += b["vy"]

                laser_active = (player_id == 1 and laser1 and pygame.time.get_ticks() < laser_timer1) or \
                               (player_id == 2 and laser2 and pygame.time.get_ticks() < laser_timer2)

                explosion_color = (0, 255, 255) if laser_active else skin_colors.get(skin_filename, (150, 255, 150))

                if b["rect"].colliderect(target):
                    if shield_active:
                        if target == player2: shield_active2 = False
                        else: shield_active1 = False
                        create_blue_explosion(target.centerx, target.centery)
                    else:
                        damage = 3 if b.get("burst") else 1
                        shooter_id = 1 if player_id == 1 else 2
                        match_stats[shooter_id]["shots_hit"] += 1
                        match_stats[shooter_id]["damage_dealt"] += damage
                        if life_var == 'life1': life1 -= damage
                        else: life2 -= damage
                        if flash_var == 'flash1': flash1 = FLASH_DURATION
                        else: flash2 = FLASH_DURATION
                        create_explosion(
                            b["rect"].centerx,
                            b["rect"].centery,
                            player_color=explosion_color,
                            burst=b.get("burst")
                        )
                    bullets.remove(b)
                    continue

                hit_wall = any(b["rect"].colliderect(w) for w in walls) or not pygame.Rect(0, 0, WIDTH, HEIGHT).contains(b["rect"])

                if hit_wall and not laser_active:
                    create_explosion(
                        b["rect"].centerx,
                        b["rect"].centery,
                        player_color=explosion_color,
                        burst=b.get("burst")
                    )
                    bullets.remove(b)

        # --- Épée ---
        current_time = pygame.time.get_ticks()
        for player, sword_active, other_player, other_life_var, idx in [
            (player1, sword1, player2, 'life2', 1),
            (player2, sword2, player1, 'life1', 2)
        ]:
            if sword_active:
                zone = pygame.Rect(player.centerx - 100, player.centery - 100, 200, 200)
                pygame.draw.circle(screen, (255,0,0), zone.center, 100, 3)
                if zone.colliderect(other_player) and current_time - last_sword_hit[idx] > SWORD_COOLDOWN:
                    match_stats[idx]["damage_dealt"] += 1
                    if other_life_var=='life1': life1 -= 1
                    else: life2 -= 1
                    sword_sound.play()
                    last_sword_hit[idx] = current_time
                    for _ in range(20):
                        angle = random.uniform(0, 2*math.pi)
                        speed = random.uniform(2,5)
                        size = random.randint(3,6)
                        lifetime = random.randint(20,40)
                        particles.append({
                            "x": other_player.centerx,
                            "y": other_player.centery,
                            "vx": math.cos(angle)*speed,
                            "vy": math.sin(angle)*speed,
                            "size": size,
                            "color": (255,50,50),
                            "lifetime": lifetime,
                            "shrink": 0.95,
                            "gravity": 0.05
                        })
                    dx = 20 if player.centerx < other_player.centerx else -20
                    dy = 20 if player.centery < other_player.centery else -20
                    other_player.x += dx
                    other_player.y += dy
                    other_player.clamp_ip(pygame.Rect(0,0,WIDTH,HEIGHT))

        # --- Bonus ---
        bonus_timer += 1
        if bonus_timer > 400:
            spawn_bonus()
            bonus_timer = 0

        for b in bonus_list[:]:
            removed = False

            if b["rect"].colliderect(player1):
                match_stats[1]["bonuses_collected"] += 1
                if b["type"]=="life": life1 = min(life1 + 1, player1_max_health)
                elif b["type"]=="ammo": ammo1 = min(ammo1 + 2, MAX_AMMO)
                elif b["type"]=="reverse": reverse1 = True; reverse_timer1 = now + 10000
                elif b["type"]=="speed": speed1 = True; speed_timer1 = now + 10000
                elif b["type"]=="sword": sword1 = True; sword_timer1 = now + 4000
                elif b["type"]=="shield": shield1 = True
                elif b["type"]=="armes": double_shot1 = True; double_timer1 = now + 7000
                elif b["type"]=="laser": laser1 = True; laser_timer1 = now + 10000
                elif b["type"]=="swap":
                    player1.x, player2.x = player2.x, player1.x
                    player1.y, player2.y = player2.y, player1.y
                    burst_fired1 = burst_fired2 = False
                    press_time1 = press_time2 = None
                removed = True

            elif b["rect"].colliderect(player2):
                match_stats[2]["bonuses_collected"] += 1
                if b["type"]=="life": life2 = min(life2 + 1, player2_max_health)
                elif b["type"]=="ammo": ammo2 = min(ammo2 + 2, MAX_AMMO)
                elif b["type"]=="reverse": reverse2 = True; reverse_timer2 = now + 10000
                elif b["type"]=="speed": speed2 = True; speed_timer2 = now + 10000
                elif b["type"]=="sword": sword2 = True; sword_timer2 = now + 4000
                elif b["type"]=="shield": shield2 = True
                elif b["type"]=="armes": double_shot2 = True; double_timer2 = now + 7000
                elif b["type"]=="laser": laser2 = True; laser_timer2 = now + 10000
                elif b["type"]=="swap":
                    player1.x, player2.x = player2.x, player1.x
                    player1.y, player2.y = player2.y, player1.y
                    burst_fired1 = burst_fired2 = False
                    press_time1 = press_time2 = None
                removed = True

            if removed:
                bonus_list.remove(b)

        # --- Timers effets ---
        if reverse1 and now>reverse_timer1: reverse1=False
        if reverse2 and now>reverse_timer2: reverse2=False
        if speed1 and now>speed_timer1: speed1=False
        if speed2 and now>speed_timer2: speed2=False
        if sword1 and now>sword_timer1: sword1=False
        if sword2 and now>sword_timer2: sword2=False
        if double_shot1 and now>double_timer1: double_shot1=False
        if double_shot2 and now>double_timer2: double_shot2=False
        if laser1 and now>laser_timer1: laser1=False
        if laser2 and now>laser_timer2: laser2=False

        # --- Dessin principal ---
        draw_window(safe_rect=safe_rect, bo3_wins=bo3_wins)

        # 🔹 FLASH avec fondu
        for flash, player in [(flash1, player1), (flash2, player2)]:
            if flash > 0:
                alpha = int(255 * (flash / FLASH_DURATION))
                s = pygame.Surface((player.width, player.height), pygame.SRCALPHA)
                s.fill((255, 255, 0, alpha))
                screen.blit(s, player.topleft)
                if flash == FLASH_DURATION:
                    screen_shake = 15
                    
        if flash1 > 0: flash1 -= 1
        if flash2 > 0: flash2 -= 1

        if screen_shake > 0:
            offset_x = random.randint(-screen_shake, screen_shake)
            offset_y = random.randint(-screen_shake, screen_shake)
            screen_copy = screen.copy()
            screen.fill((0, 0, 0))
            screen.blit(screen_copy, (offset_x, offset_y))
            screen_shake = max(0, screen_shake - 2)

        if life1 == 1 or life2 == 1:
            danger_alpha = int(70 + 40 * math.sin(pygame.time.get_ticks() / 150.0))
            danger_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(danger_surface, (255, 0, 0, danger_alpha), danger_surface.get_rect(), width=30)
            pygame.draw.rect(danger_surface, (255, 0, 0, max(0, danger_alpha - 30)), danger_surface.get_rect().inflate(-60, -60), width=40)
            screen.blit(danger_surface, (0, 0))

        pygame.display.flip()

        # --- Vérification fin de manche ou de partie ---
        if life1 <= 0 or life2 <= 0:
            loser_rect = player1 if life1 <= 0 else player2
            round_winner_id = 2 if life1 <= 0 else 1
            winner_str = f"Joueur {round_winner_id}"

            if selected_game_mode == "BO3":
                bo3_wins[round_winner_id] += 1
                if bo3_wins[round_winner_id] >= 2:
                    trigger_slow_motion_kill(loser_rect)
                    show_win_screen(f"{winner_str} (Victoire BO3 {bo3_wins[1]}-{bo3_wins[2]})")
                    reset_game()
                    return
                else:
                    trigger_slow_motion_kill(loser_rect)
                    show_round_win_screen(round_winner_id, bo3_wins)
                    reset_round()
                    # Réinitialiser zone pour Sudden Death si mixte
                    game_frame_count = 0
                    zone_w, zone_h = float(WIDTH), float(HEIGHT)
                    zone_x, zone_y = 0.0, 0.0
            else:
                trigger_slow_motion_kill(loser_rect)
                show_win_screen(winner_str)
                reset_game()
                return

draw_start_screen()
