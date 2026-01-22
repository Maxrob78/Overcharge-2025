import pygame, sys, random, math, os

# === Configuration ===
PLAYER_SIZE = 50
PLAYER_SPEED = 5
BULLET_SPEED = 10
BURST_SPEED = 20        # vitesse pour le tir rapide
MAX_LIFE = 5
MAX_AMMO = 10
RELOAD_TIME = 3000      # ms pour recharger 1 balle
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
ammo_timers1, ammo_timers2 = [0] * MAX_AMMO, [0] * MAX_AMMO

# --- Tir maintenu ---
press_time1 = press_time2 = None
burst_fired1 = burst_fired2 = False

# --- Murs ---
wall1 = pygame.Rect(WIDTH // 2 - 100, 60, 100, HEIGHT // 2 - 50)
wall2 = pygame.Rect(WIDTH // 2 + 100, HEIGHT // 2 - 50, 100, HEIGHT // 2 - 50)
walls = [wall1, wall2]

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
wall_img_original = pygame.image.load("wall.png").convert_alpha()  # Charge l'image une seule fois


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
        # Si aucun x spécifié, centre horizontalement (ancien comportement)
        rect.center = (WIDTH//2, y + height//2)
    else:
        # Sinon, place le coin supérieur gauche à x
        rect.topleft = (x, y)
    
    # Changer la couleur au survol
    if rect.collidepoint(mx, my):
        pygame.draw.rect(surface, hover_color, rect, border_radius=12)
    else:
        pygame.draw.rect(surface, color, rect, border_radius=12)
    
    # Texte centré sur le bouton
    text_render = BUTTON_FONT.render(text, True, WHITE)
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
    
    # Glow si survol
    glow = pygame.Surface((rect.width+20, rect.height+20), pygame.SRCALPHA)
    if rect.collidepoint(mx, my):
        for i in range(10, 0, -2):
            alpha = 20 + i*10
            pygame.draw.rect(glow, (*neon_color, alpha), (10-i, 10-i, rect.width+i*2, rect.height+i*2), border_radius=12)
        surface.blit(glow, (rect.x-10, rect.y-10))
    
    # Bouton principal avec léger dégradé
    pygame.draw.rect(surface, base_color, rect, border_radius=12)
    pygame.draw.rect(surface, neon_color, rect, 3, border_radius=12)  # contour néon
    
    # Texte centré
    text_render = BUTTON_FONT.render(text, True, neon_color)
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

    # On récupère toutes les images du dossier choisi
    image_files = sorted([f for f in os.listdir(chosen_folder) if f.endswith(".jpg")])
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

        screen.fill((5, 5, 15))  # fond

        t = pygame.time.get_ticks() * 0.001

        # Particules
        for p in particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            if p["x"] < 0 or p["x"] > WIDTH: p["vx"] *= -1
            if p["y"] > HEIGHT:
                p["y"] = 0
                p["x"] = random.randint(0, WIDTH)
            glow = pygame.Surface((p["radius"]*6, p["radius"]*6), pygame.SRCALPHA)
            alpha = 90 + int(40 * math.sin(t*3 + p["x"]*0.05))
            pygame.draw.circle(glow, (0, 180, 255, alpha), (p["radius"]*3, p["radius"]*3), p["radius"]*3)
            screen.blit(glow, (p["x"] - p["radius"]*3, p["y"] - p["radius"]*3))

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



def draw_window():
    """Dessine tous les éléments du jeu et de l'interface séparément."""
    global particles, glows, life1, life2
    global ability_cooldown1, ability_cooldown2
    global player1, player2  # Rect des joueurs
    global player1_invisible, player2_invisible

    # Fond
    screen.blit(background, (0, 0))
    
    # --- Bonus ---
    draw_bonuses()
    
    shield1_halo = ShieldHalo(player1)
    shield2_halo = ShieldHalo(player2)
    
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

    # Murs
    for w in walls:
        wall_img_scaled = pygame.transform.scale(wall_img_original, (w.width, w.height))
        screen.blit(wall_img_scaled, (w.x, w.y))
        

    # UI barre (vies, munitions, bonus, cooldown)
    draw_ui_bar()

    pygame.display.flip()

def draw_ui_bar():
    """Dessine la barre UI avec vies, munitions, bonus et cooldown."""
    PADDING = 20
    SPACING = 10
    BONUS_Y = 110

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

def draw_start_screen():
    global current_track_index, frame_index, last_frame_time
    play_menu_music()

    screen.fill((0, 0, 0))
    pygame.display.flip()
    
    # Charger le logo une fois
    logo_img = pygame.image.load("logo.png").convert_alpha()
    logo_width, logo_height = logo_img.get_size()
    logo_img = pygame.transform.scale(logo_img, (int(logo_width * 0.3), int(logo_height * 0.3)))

    while True:
        update_menu_music()

        # 🎥 Fond animé
        now = pygame.time.get_ticks()
        if now - last_frame_time >= FRAME_INTERVAL:
            frame_index = (frame_index + 1) % len(frames)
            last_frame_time = now

        screen.blit(frames[frame_index], (0, 0))

        # 🪩 Logo
        logo_rect = logo_img.get_rect(center=(WIDTH // 2, HEIGHT // 3 - 100))
        screen.blit(logo_img, logo_rect)

        # --- Boutons centrés ---
        btn_spacing = 100
        btn_width, btn_height = 200, 60
        total_height = 3 * btn_height + 2 * btn_spacing
        start_y = HEIGHT // 2 - total_height // 2 + 110

        jouer_rect = draw_button_futuriste(screen, start_y, "Jouer", width=btn_width, height=btn_height)
        perso_rect = draw_button_futuriste(screen, start_y + (btn_height + btn_spacing), "Personalisé", width=btn_width, height=btn_height)
        quitter_rect = draw_button_futuriste(screen, start_y + 2 * (btn_height + btn_spacing), "Quitter", width=btn_width, height=btn_height)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if jouer_rect.collidepoint(event.pos):
                    game()
                elif perso_rect.collidepoint(event.pos):
                    perso()
                elif quitter_rect.collidepoint(event.pos):
                    pygame.quit()
                    exit()

        clock.tick(60)  # ✅ Limite la boucle à 60 FPS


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


# --- Intégration dans le menu principal ---
def draw_start_screen():
    global current_track_index, frame_index, last_frame_time
    play_menu_music()

    # 🧹 Nettoyer l’écran
    screen.fill((0, 0, 0))
    pygame.display.flip()
    
    # Logo
    logo_img = pygame.image.load("logo.png").convert_alpha()
    logo_width, logo_height = logo_img.get_size()
    scale_factor = 0.25
    logo_img = pygame.transform.scale(logo_img, (int(logo_width*scale_factor), int(logo_height*scale_factor)))

    while True:
        update_menu_music()

        now = pygame.time.get_ticks()
        if now - last_frame_time >= FRAME_INTERVAL:
            frame_index = (frame_index + 1) % len(frames)
            last_frame_time = now

        screen.blit(frames[frame_index], (0, 0))

        # Logo
        logo_rect = logo_img.get_rect(center=(WIDTH // 2, HEIGHT // 3 - 110))
        screen.blit(logo_img, logo_rect)

        # Boutons
        btn_spacing = 100
        btn_width, btn_height = 200, 60
        total_height = 4 * btn_height + 3 * btn_spacing
        start_y = HEIGHT // 2 - total_height // 2 + 150

        jouer_rect = draw_button_futuriste(screen, start_y, "Jouer", width=btn_width, height=btn_height)
        quitter_rect = draw_button_futuriste(screen, start_y + btn_height + btn_spacing, "Quitter", width=btn_width, height=btn_height)
        perso_rect = draw_button_futuriste(screen, start_y + 2*(btn_height + btn_spacing), "Personalisé", width=btn_width, height=btn_height)
        settings_rect = draw_button_futuriste(screen, start_y + 3*(btn_height + btn_spacing), "Paramètres", width=btn_width, height=btn_height)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if jouer_rect.collidepoint(event.pos):
                    game()
                elif perso_rect.collidepoint(event.pos):
                    perso()
                elif quitter_rect.collidepoint(event.pos):
                    pygame.quit()
                    exit()
                elif settings_rect.collidepoint(event.pos):
                    draw_settings_menu()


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
        
        
def reset_game():
    global life1, life2, ammo1, ammo2
    global bullets1, bullets2, bonus_list
    global ammo_timers1, ammo_timers2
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
    ammo_timers1 = [0] * MAX_AMMO
    ammo_timers2 = [0] * MAX_AMMO
    press_time1 = press_time2 = None
    burst_fired1 = burst_fired2 = False
    flash1 = flash2 = 0

    # --- Appliquer effets de skins ---
    apply_skin_effects()

    # --- Mettre les vies à jour après effets de skins ---
    global player1_max_health, player2_max_health
    life1 = player1_max_health
    life2 = player2_max_health





def show_win_screen(winner):
    """
    Affiche l'écran de victoire et attend que le joueur appuie sur ENTER ou clique pour relancer.
    winner : "Bleu" ou "Rouge"
    """
    fade_color = (255, 0, 0) if winner == "Bleu" else (0, 0, 255)

    win_font = pygame.font.SysFont("consolas", 100, bold=True)
    sub_font = pygame.font.SysFont("consolas", 40)
    button_font = pygame.font.SysFont("consolas", 50, bold=True)

    button_width, button_height = 300, 70
    button_rect = pygame.Rect(WIDTH//2 - button_width//2, HEIGHT//2 + 150, button_width, button_height)

    waiting = True
    alpha = 0
    fade_progress = 0  # pour animer le fondu vertical

    while waiting:
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = pygame.mouse.get_pressed()[0]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit(0)
                elif event.key == pygame.K_RETURN:
                    waiting = False

        if button_rect.collidepoint(mouse_pos) and mouse_click:
            waiting = False

        # --- Effet de fondu vertical animé ---
        fade_progress = min(fade_progress + 2, HEIGHT)
        for y in range(HEIGHT):
            ratio = min(y / fade_progress, 1)
            color = (
                int(fade_color[0] * ratio),
                int(fade_color[1] * ratio),
                int(fade_color[2] * ratio)
            )
            pygame.draw.line(screen, color, (0, y), (WIDTH, y))

        # --- Texte du vainqueur ---
        alpha = min(alpha + 4, 255)
        win_surf = win_font.render(f"{winner} GAGNE !", True, (255, 255, 0))
        win_surf.set_alpha(alpha)
        screen.blit(win_surf, (WIDTH//2 - win_surf.get_width()//2, HEIGHT//2 - 120))

        # --- Sous-texte ---
        sub_surf = sub_font.render("Appuyez sur ENTER ou cliquez pour relancer", True, WHITE)
        sub_surf.set_alpha(alpha)
        screen.blit(sub_surf, (WIDTH//2 - sub_surf.get_width()//2, HEIGHT//2 + 40))

        # --- Bouton ---
        hover = button_rect.collidepoint(mouse_pos)
        if winner == "Bleu":
            btn_color = (50, 150, 255) if hover else (30, 100, 200)
        else:
            btn_color = (255, 100, 100) if hover else (200, 50, 50)
        pygame.draw.rect(screen, btn_color, button_rect, border_radius=20)
        button_text = button_font.render("Relancer", True, WHITE)
        screen.blit(button_text, (button_rect.centerx - button_text.get_width()//2,
                                  button_rect.centery - button_text.get_height()//2))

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
    for effect in shock_effects[:]:
        x = effect["x"]
        y = effect["y"] + 15  # position "au sol"

        # --- Particules lumineuses ---
        for _ in range(30):
            angle = random.uniform(0, 2*math.pi)
            radius = random.uniform(10, 100)
            speed = random.uniform(0.5, 2.0)
            end_x = x + int(radius * math.cos(angle))
            end_y = y + int(radius * math.sin(angle))
            alpha = max(0, int(255 * (effect["duration"] / effect["max_duration"])))

            # Couleur qui change selon la durée
            color = (
                255,                     # Rouge constant
                int(255 * (effect["duration"] / effect["max_duration"])),  # Vert décroissant
                50                        # Bleu fixe pour teinte chaude
            )

            # Dessine une ligne fine semi-transparente
            surf = pygame.Surface((screen.get_width(), screen.get_height()), pygame.SRCALPHA)
            pygame.draw.line(surf, (*color, alpha), (x, y), (end_x, end_y), 2)
            screen.blit(surf, (0, 0))

        # --- Ondes concentriques ---
        for i in range(1, 4):
            radius = int((effect["max_duration"] - effect["duration"]) * 10 * i / 3)
            pygame.draw.circle(
                screen,
                (255, 200, 50, max(0, 150 - i*40)),  # dégradé alpha
                (x, y),
                radius,
                2
            )

        effect["duration"] -= 1
        if effect["duration"] <= 0:
            shock_effects.remove(effect)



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



        elif player_idx == 2:  # Futuriste bleu : téléportation courte
            TELEPORT_DISTANCE = 150
            player = player1 if player_id == 1 else player2

            # Nouvelle position potentielle
            new_x = player.x + TELEPORT_DISTANCE if player_id == 1 else player.x - TELEPORT_DISTANCE
            new_x = max(0, min(WIDTH - PLAYER_SIZE, new_x))  # rester dans l'écran
            new_rect = player.copy()
            new_rect.x = new_x

            # Vérifier collision avec les murs
            if any(new_rect.colliderect(w) for w in walls):
                # Trouver la distance jusqu'au mur le plus proche
                distances = []
                for w in walls:
                    if player_id == 1:  # téléportation vers la droite
                        if player.right <= w.left:
                            distances.append(w.left - player.right)
                    else:  # téléportation vers la gauche
                        if player.left >= w.right:
                            distances.append(player.left - w.right)

                if distances:
                    closest = min(distances)
                    if player_id == 1:
                        new_x = player.x + min(TELEPORT_DISTANCE, closest - 1)
                    else:
                        new_x = player.x - min(TELEPORT_DISTANCE, closest - 1)
                else:
                    # Aucun mur proche, reste sur place
                    new_x = player.x

            # Appliquer la téléportation
            player.x = new_x
            duration = 0
            cd = 8000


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
            duration = 0  # effet instantané
            cd = 12000   # cooldown 12s

            # Déterminer le joueur cible
            target = player2 if player_id == 1 else player1
            source = player1 if player_id == 1 else player2  # joueur qui crée l'onde

            # Calculer vecteur de poussée
            dx = target.centerx - source.centerx
            dy = target.centery - source.centery
            distance = max(math.hypot(dx, dy), 1)
            push_strength = 500  # pixels de poussée
            if distance < 700:

                # Infliger 1 dégât si la distance < 300
                if distance < 300:
                    if player_id == 1:
                        life2 = max(life2 - 1, 0)
                    else:
                        life1 = max(life1 - 1, 0)

                # Normaliser et appliquer la poussée
                push_x = int(push_strength * dx / distance)
                push_y = int(push_strength * dy / distance)

                # Déplacer la cible pixel par pixel en vérifiant collisions
                for _ in range(abs(push_x)):
                    step = 1 if push_x > 0 else -1
                    target.x += step
                    if any(target.colliderect(w) for w in walls) or not pygame.Rect(0,0,WIDTH,HEIGHT).contains(target):
                        target.x -= step
                        break

                for _ in range(abs(push_y)):
                    step = 1 if push_y > 0 else -1
                    target.y += step
                    if any(target.colliderect(w) for w in walls) or not pygame.Rect(0,0,WIDTH,HEIGHT).contains(target):
                        target.y -= step
                        break

                # Effet visuel : fissures lumineuses
                create_shock_effect(source.centerx, source.bottom)  # effet au sol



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
    
    flash1 = flash2 = 0

    running = True
    
    ability_active1 = ability_active2 = False
    ability_cooldown1 = ability_cooldown2 = 0
    ability_timer1 = ability_timer2 = 0
    player1_invisible = player2_invisible = False
    player1_shield = player2_shield = 0


    while running:
        clock.tick(60)
        now = pygame.time.get_ticks()
        keys = pygame.key.get_pressed()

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

        MAX_PARTICLES = 200  # limiter le nombre global de particules

        # --- Dessin des fissures et particules (shock_effects) ---
        surf = pygame.Surface(screen.get_size(), pygame.SRCALPHA)

        for effect in shock_effects[:]:
            x, y = effect["x"], effect["y"]

            # Fissures
            for _ in range(5):
                angle = random.uniform(0, 2*math.pi)
                radius = random.uniform(20, 50)
                end_x = x + int(radius * math.cos(angle))
                end_y = y + int(radius * math.sin(angle))
                alpha = max(0, int(255 * (effect["duration"] / effect["max_duration"])))
                color = (255, int(255 * (effect["duration"] / effect["max_duration"])), 50)
                pygame.draw.line(surf, (*color, alpha), (x, y), (end_x, end_y), 2)

                # Particules rouges
                if len(particles) < MAX_PARTICLES:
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

            # Secousse légère
            shake_offset = random.randint(-2, 2)
            pygame.draw.circle(
                surf,
                (255, 150, 50, max(0, 120 * effect["duration"] // effect["max_duration"])),
                (x + shake_offset, y + shake_offset),
                4
            )

            effect["duration"] -= 1
            if effect["duration"] <= 0:
                shock_effects.remove(effect)

        screen.blit(surf, (0, 0))

        # --- Mise à jour des particules ---
        for p in particles[:]:
            # sécurité : vérifier que toutes les clés existent
            vx = p.get("vx", 0)
            vy = p.get("vy", 0)
            gravity = p.get("gravity", 0)
            shrink = p.get("shrink", 1)
            lifetime = p.get("lifetime", 0)
            size = p.get("size", 1)
            color = p.get("color", (255, 255, 255))

            # mise à jour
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
        def handle_tir(player, bullets, press_time, ammo, ammo_timers, key, reverse_active, player_id):
            global angle_reverse1, angle_reverse2, scheduled_double_shots

            now = pygame.time.get_ticks()
            sword_active = sword1 if player == player1 else sword2

            # --- Déterminer la vitesse du tir ---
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
                                if player == player1:
                                    angle = angle_reverse1 or random.choice([0, math.pi, math.pi/2, -math.pi/2])
                                    angle_reverse1 = None
                                else:
                                    angle = angle_reverse2 or random.choice([0, math.pi, math.pi/2, -math.pi/2])
                                    angle_reverse2 = None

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

                            # ✅ planifie la recharge dans une case libre
                            reload_time = now + RELOAD_TIME
                            for j in range(len(ammo_timers)):
                                if ammo_timers[j] == 0 or now >= ammo_timers[j]:
                                    ammo_timers[j] = reload_time
                                    break

                            # 🔁 Planifier tir différé si double_shot actif (⚠️ sans ammo += 1)
                            if player_id == 1 and double_shot1 and now < double_timer1:
                                scheduled_double_shots.append({"when": now + 100, "player": 1, "angle": angle})
                            elif player_id == 2 and double_shot2 and now < double_timer2:
                                scheduled_double_shots.append({"when": now + 100, "player": 2, "angle": angle})

                        press_time = None

            return press_time, ammo

        # --- Tir burst ---
        def handle_burst(player, bullets, press_time, burst_fired, ammo, ammo_timers, direction):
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

                    # ✅ planifie 4 timers absolus échelonnés
                    base = now
                    slot_count = 0
                    for i in range(len(ammo_timers)):
                        if ammo_timers[i] == 0 or now >= ammo_timers[i]:
                            slot_count += 1
                            ammo_timers[i] = base + slot_count * RELOAD_TIME
                            if slot_count >= 4:
                                break

                    burst_fired = True
                    press_time = None
            else:
                burst_fired = False
            return ammo, burst_fired, press_time

        # --- Appel tir/burst ---
        ammo1, burst_fired1, press_time1 = handle_burst(player1, bullets1, press_time1, burst_fired1, ammo1, ammo_timers1, 1)
        ammo2, burst_fired2, press_time2 = handle_burst(player2, bullets2, press_time2, burst_fired2, ammo2, ammo_timers2, -1)

        press_time1, ammo1 = handle_tir(player1, bullets1, press_time1, ammo1, ammo_timers1, pygame.K_e, reverse1, 1)
        press_time2, ammo2 = handle_tir(player2, bullets2, press_time2, ammo2, ammo_timers2, pygame.K_RCTRL, reverse2, 2)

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

        # --- Recharge munitions ✅ (test absolu) ---
        for i in range(MAX_AMMO):
            if ammo_timers1[i] != 0 and now >= ammo_timers1[i]:
                ammo_timers1[i] = 0
                ammo1 = min(ammo1 + 1, MAX_AMMO)
            if ammo_timers2[i] != 0 and now >= ammo_timers2[i]:
                ammo_timers2[i] = 0
                ammo2 = min(ammo2 + 1, MAX_AMMO)

        # --- Mouvement joueurs ---
        for rect, up, down, left, right, speed in [
            (player1, pygame.K_z, pygame.K_s, pygame.K_q, pygame.K_d, player1_speed),
            (player2, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT, player2_speed)
        ]:
            dx = dy = 0
            current_speed = speed  # ← ici la vitesse tient compte du skin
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


        # --- Déplacement balles ---
        for bullets, target, shield_active, flash_var, life_var, skin_filename, player_id in [
            (bullets1, player2, shield_active2, 'flash2', 'life2', player1_skin_filename, 1),
            (bullets2, player1, shield_active1, 'flash1', 'life1', player2_skin_filename, 2)
        ]:
            for b in bullets[:]:
                b["rect"].x += b["vx"]
                b["rect"].y += b["vy"]

                # --- Vérifier si tir laser ---
                laser_active = (player_id == 1 and laser1 and pygame.time.get_ticks() < laser_timer1) or \
                               (player_id == 2 and laser2 and pygame.time.get_ticks() < laser_timer2)

                # Définir couleur : bleu clair si laser, sinon skin
                explosion_color = (0, 255, 255) if laser_active else skin_colors.get(skin_filename, (150, 255, 150))

                # --- Collision avec le joueur ---
                if b["rect"].colliderect(target):
                    if shield_active:
                        if target == player2: shield_active2 = False
                        else: shield_active1 = False
                        create_blue_explosion(target.centerx, target.centery)
                    else:
                        damage = 3 if b.get("burst") else 1
                        if life_var == 'life1': life1 -= damage
                        else: life2 -= damage
                        if flash_var == 'flash1': flash1 = FLASH_DURATION
                        else: flash2 = FLASH_DURATION
                        # Forcer couleur bleu clair si laser
                        create_explosion(
                            b["rect"].centerx,
                            b["rect"].centery,
                            player_color=explosion_color,
                            burst=b.get("burst")
                        )
                    bullets.remove(b)
                    continue  # passe à la balle suivante

                # --- Collision avec les murs ---
                hit_wall = any(b["rect"].colliderect(w) for w in walls) or not pygame.Rect(0, 0, WIDTH, HEIGHT).contains(b["rect"])

                # Si laser activé pour ce joueur, ignorer les murs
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
                    if other_life_var=='life1': life1 -= 1
                    else: life2 -= 1
                    sword_sound.play()
                    last_sword_hit[idx] = current_time
                    # Particules et knockback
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

        # --- Recharge munitions ---
        for i in range(MAX_AMMO):
            if ammo_timers1[i]!=0 and now-ammo_timers1[i]>=RELOAD_TIME:
                ammo_timers1[i]=0
                ammo1 = min(ammo1+1, MAX_AMMO)
            if ammo_timers2[i]!=0 and now-ammo_timers2[i]>=RELOAD_TIME:
                ammo_timers2[i]=0
                ammo2 = min(ammo2+1, MAX_AMMO)

        # --- Bonus ---
        print("Trying to spawn bonus...")
        bonus_timer += 1
        print("Trying to spawn bonus...",bonus_timer,"timer")
        if bonus_timer > 400:  # toutes les ~400 frames, spawn un bonus
            spawn_bonus()
            bonus_timer = 0

        # Vérifie les collisions et supprime les bonus ramassés
        for b in bonus_list[:]:
            removed = False

            # Collision avec player1
            if b["rect"].colliderect(player1):
                print("Player1 ramasse bonus:", b["type"])
                if b["type"]=="life":
                    life1 = min(life1 + 1, player1_max_health)
                    print("Nouvelle vie1:", life1)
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
                    burst_fired1 = False
                    burst_fired2 = False
                    press_time1 = None
                    press_time2 = None
                removed = True

            # Collision avec player2
            elif b["rect"].colliderect(player2):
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
                    burst_fired1 = False
                    burst_fired2 = False
                    press_time1 = None
                    press_time2 = None
                removed = True

            # Supprime le bonus après collision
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
        # --- Dessin ---
        draw_window()

        # 🔹 FLASH avec fondu
        for flash, player in [(flash1, player1), (flash2, player2)]:
            if flash > 0:
                alpha = int(255 * (flash / FLASH_DURATION))
                # utiliser la taille du Rect du joueur
                s = pygame.Surface((player.width, player.height), pygame.SRCALPHA)
                s.fill((255, 255, 0, alpha))
                screen.blit(s, player.topleft)
        # Décrémentation des flashes
        if flash1 > 0: flash1 -= 1
        if flash2 > 0: flash2 -= 1



        pygame.display.flip()

        # --- Vérification fin ---
        if life1<=0 or life2<=0:
            show_win_screen("Joueur 2" if life1<=0 else "Joueur 1")
            reset_game()
            return

draw_start_screen()
