# --- LIBRARY IMPORTS ---
import pygame as pg   # Main library for the game (graphics, sound, events)
import sys            # To close the program cleanly with sys.exit()
import random         # To give the ball a random initial angle

pg.init()  # Initialize all pygame modules (must always go at the top)

# =============================================================
# GLOBAL CONSTANTS
# UPPERCASE by convention for values that never change
# =============================================================
WIN_WIDTH   = 800      # Window width in pixels
WIN_HEIGHT  = 600      # Window height in pixels
FPS         = 60       # Frames per second (controls game speed)
MAX_SCORE   = 5        # Points needed to win

# --- COLORS (RGB format: Red, Green, Blue; values from 0 to 255) ---
BLACK       = (0,   0,   0)
WHITE       = (255, 255, 255)
RED         = (255, 50,  50)
GREEN       = (50,  255, 50)
BLUE        = (50,  150, 255)
YELLOW      = (255, 230, 100)
GRAY        = (100, 100, 100)
LIGHT_GRAY  = (180, 180, 180)

# --- GAME WINDOW ---
window = pg.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
pg.display.set_caption("🏓 Ping Pong")  # Window title

# --- CLOCK to control FPS ---
# Clock prevents the game from running at different speeds on different PCs
clock = pg.time.Clock()

# --- TEXT FONTS ---
font_title    = pg.font.SysFont('arial', 60, bold=True)
font_subtitle = pg.font.SysFont('arial', 30, bold=True)
font_menu     = pg.font.SysFont('arial', 26)
font_hud      = pg.font.SysFont('arial', 28, bold=True)   # HUD = on-screen scoreboard
font_winner   = pg.font.SysFont('arial', 48, bold=True)
font_small    = pg.font.SysFont('arial', 18)


# =============================================================
# CLASS: Player
# Represents each player's paddle
# =============================================================
class Player:
    def __init__(self, x, y, width=15, height=90):
        """
        x, y   : Initial position of the paddle
        width  : Paddle width in pixels
        height : Paddle height in pixels
        """
        self.x      = x
        self.y      = y
        self.width  = width
        self.height = height
        self.speed  = 6        # Movement speed (pixels per frame)
        self.score  = 0        # Player score
        self.color  = WHITE    # Default color

    def draw(self):
        """Draws the paddle as a rectangle on the window."""
        # pg.draw.rect(surface, color, (x, y, width, height))
        pg.draw.rect(window, self.color, (self.x, self.y, self.width, self.height))
        # Rounded corners with border_radius
        pg.draw.rect(window, self.color, (self.x, self.y, self.width, self.height), border_radius=4)

    def move_up(self):
        """Moves the paddle up, without going off screen."""
        # Upper limit is 0 (top edge of the window)
        if self.y > 0:
            self.y -= self.speed

    def move_down(self):
        """Moves the paddle down, without going off screen."""
        # Lower limit: paddle must not pass the bottom edge
        if self.y + self.height < WIN_HEIGHT:
            self.y += self.speed

    def get_rect(self):
        """
        Returns a pygame.Rect with the paddle's position and size.
        Rect is useful for collision detection with colliderect()
        """
        return pg.Rect(self.x, self.y, self.width, self.height)


# =============================================================
# CLASS: Ball
# Represents the game ball
# =============================================================
class Ball:
    def __init__(self):
        """Initializes the ball at the center of the screen."""
        self.radius = 10                    # Circle radius in pixels
        self.speed  = 5                     # Base speed
        self.color  = YELLOW
        self.reset()                        # Set initial position and direction

    def reset(self):
        """
        Places the ball at the center and gives it a random direction.
        Called at the start and every time a point is scored.
        """
        self.x = WIN_WIDTH  // 2           # // is integer division (no decimals)
        self.y = WIN_HEIGHT // 2
        # random.choice([1, -1]) randomly picks right or left
        self.vel_x = self.speed * random.choice([1, -1])
        self.vel_y = self.speed * random.choice([1, -1])

    def draw(self):
        """Draws the ball as a circle on the window."""
        # pg.draw.circle(surface, color, (center_x, center_y), radius)
        pg.draw.circle(window, self.color, (int(self.x), int(self.y)), self.radius)
        # Subtle highlight (smaller, lighter circle on top)
        pg.draw.circle(window, WHITE, (int(self.x) - 3, int(self.y) - 3), 3)

    def move(self):
        """Updates the ball's position based on its speed."""
        self.x += self.vel_x
        self.y += self.vel_y

    def bounce_vertical(self):
        """Reverses the vertical direction (bounce off top/bottom walls)."""
        self.vel_y *= -1

    def bounce_horizontal(self):
        """
        Reverses the horizontal direction (bounce off paddle).
        Also slightly increases speed so the game gets harder over time.
        """
        self.vel_x *= -1
        # Increase speed by 7% on each bounce, up to a maximum of 15
        if abs(self.vel_x) < 15:
            self.vel_x *= 1.07
        if abs(self.vel_y) < 15:
            self.vel_y *= 1.07

    def get_rect(self):
        """Returns the ball's Rect for collision detection."""
        return pg.Rect(self.x - self.radius, self.y - self.radius,
                       self.radius * 2,      self.radius * 2)


# =============================================================
# FUNCTION: ai_move
# Controls the automatic movement of player 2 (AI)
# =============================================================
def ai_move(ai_player, ball):
    """
    Moves the AI paddle to follow the ball.
    The center of the paddle tries to align with the ball.

    ai_player : Player object controlled by the AI
    ball      : current Ball object
    """
    paddle_center = ai_player.y + ai_player.height // 2  # Vertical center of the paddle

    # If the paddle center is above the ball → move down
    if paddle_center < ball.y - 5:     # -5 adds a small dead zone to avoid jitter
        ai_player.move_down()
    # If the paddle center is below the ball → move up
    elif paddle_center > ball.y + 5:
        ai_player.move_up()


# =============================================================
# FUNCTION: draw_center_line
# Draws the dashed center line of the field
# =============================================================
def draw_center_line():
    """Draws a vertical dashed line at the center of the screen."""
    segment_height = 15    # Height of each dash segment
    gap            = 10    # Space between segments
    x_center       = WIN_WIDTH // 2
    y              = 0

    while y < WIN_HEIGHT:
        pg.draw.rect(window, GRAY, (x_center - 2, y, 4, segment_height))
        y += segment_height + gap   # Move to the next segment


# =============================================================
# FUNCTION: draw_hud
# Draws the scoreboard during the game
# =============================================================
def draw_hud(p1, p2):
    """
    Displays both players' scores at the top of the screen.
    p1, p2 : Player objects
    """
    # Player 1 score (left)
    txt_p1 = font_hud.render(str(p1.score), True, BLUE)
    window.blit(txt_p1, (WIN_WIDTH // 4, 15))    # blit() draws text/image onto the window

    # Player 2 score (right)
    txt_p2 = font_hud.render(str(p2.score), True, RED)
    window.blit(txt_p2, (3 * WIN_WIDTH // 4, 15))

    # Small labels
    lbl_p1 = font_small.render("P1", True, LIGHT_GRAY)
    lbl_p2 = font_small.render("P2", True, LIGHT_GRAY)
    window.blit(lbl_p1, (WIN_WIDTH // 4 - 5,      45))
    window.blit(lbl_p2, (3 * WIN_WIDTH // 4 - 5,  45))


# =============================================================
# FUNCTION: winner_screen
# Shows the victory screen and waits for player input
# =============================================================
def winner_screen(winner):
    """
    Displays who won and offers the option to play again or exit.
    winner : string with the winner's name
    """
    waiting = True
    while waiting:
        window.fill(BLACK)

        # --- Winner title ---
        txt_winner = font_winner.render(f"{winner} wins!", True, GREEN)
        rect_winner = txt_winner.get_rect(center=(WIN_WIDTH // 2, WIN_HEIGHT // 2 - 60))
        window.blit(txt_winner, rect_winner)

        # --- Options ---
        txt_restart = font_subtitle.render("Press R to play again", True, WHITE)
        rect_r = txt_restart.get_rect(center=(WIN_WIDTH // 2, WIN_HEIGHT // 2 + 20))
        window.blit(txt_restart, rect_r)

        txt_exit = font_subtitle.render("Press ESC to return to menu", True, LIGHT_GRAY)
        rect_esc = txt_exit.get_rect(center=(WIN_WIDTH // 2, WIN_HEIGHT // 2 + 70))
        window.blit(txt_exit, rect_esc)

        pg.display.update()

        # Detect key presses
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_r:        # R → restart
                    return "restart"
                if event.key == pg.K_ESCAPE:   # ESC → menu
                    return "menu"


# =============================================================
# FUNCTION: play
# Main game loop
# =============================================================
def play(ai_mode):
    """
    Runs the main game loop.
    ai_mode : True = 1 player (vs AI)  |  False = 2 players
    """

    # --- Create game objects ---
    # Player 1: left paddle, vertically centered
    p1 = Player(x=20,             y=WIN_HEIGHT // 2 - 45)
    p1.color = BLUE

    # Player 2: right paddle, vertically centered
    p2 = Player(x=WIN_WIDTH - 35, y=WIN_HEIGHT // 2 - 45)
    p2.color = RED

    # Ball
    ball = Ball()

    # Short pause at the start so the player can get ready
    pg.time.delay(600)

    # --- MAIN GAME LOOP ---
    running = True
    while running:

        clock.tick(FPS)   # Limit the game to FPS frames per second

        # ── 1. EVENT HANDLING ─────────────────────────────────
        for event in pg.event.get():
            if event.type == pg.QUIT:   # Click the X button
                pg.quit()
                sys.exit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:   # ESC → return to menu
                    return "menu"

        # ── 2. PLAYER MOVEMENT ────────────────────────────────
        # get_pressed() returns the state of ALL keys each frame
        keys = pg.key.get_pressed()

        # Player 1 controls: W (up) and S (down)
        if keys[pg.K_w]:
            p1.move_up()
        if keys[pg.K_s]:
            p1.move_down()

        # Player 2 controls: arrow keys ↑↓ (only if NOT in AI mode)
        if not ai_mode:
            if keys[pg.K_UP]:
                p2.move_up()
            if keys[pg.K_DOWN]:
                p2.move_down()
        else:
            # In AI mode, player 2 moves automatically
            ai_move(p2, ball)

        # ── 3. BALL MOVEMENT ──────────────────────────────────
        ball.move()

        # ── 4. TOP AND BOTTOM WALL BOUNCES ────────────────────
        if ball.y - ball.radius <= 0 or ball.y + ball.radius >= WIN_HEIGHT:
            ball.bounce_vertical()

        # ── 5. PADDLE COLLISIONS ──────────────────────────────
        # colliderect() returns True if two rectangles overlap
        if ball.get_rect().colliderect(p1.get_rect()):
            ball.x = p1.x + p1.width + ball.radius  # Prevent ball from getting stuck
            ball.bounce_horizontal()

        if ball.get_rect().colliderect(p2.get_rect()):
            ball.x = p2.x - ball.radius              # Prevent ball from getting stuck
            ball.bounce_horizontal()

        # ── 6. SCORING ────────────────────────────────────────
        # If the ball goes off the right side → point for P1
        if ball.x - ball.radius > WIN_WIDTH:
            p1.score += 1
            ball.reset()               # Ball returns to center
            pg.time.delay(700)         # Short dramatic pause

        # If the ball goes off the left side → point for P2
        elif ball.x + ball.radius < 0:
            p2.score += 1
            ball.reset()
            pg.time.delay(700)

        # ── 7. WIN CONDITION ──────────────────────────────────
        if p1.score >= MAX_SCORE:
            result = winner_screen("Player 1")
            return result
        if p2.score >= MAX_SCORE:
            name = "AI" if ai_mode else "Player 2"
            result = winner_screen(name)
            return result

        # ── 8. DRAW EVERYTHING ON SCREEN ──────────────────────
        window.fill(BLACK)          # Clear the screen (black background)
        draw_center_line()          # Dashed center line
        draw_hud(p1, p2)            # Scoreboard
        p1.draw()                   # Player 1 paddle
        p2.draw()                   # Player 2 paddle
        ball.draw()                 # Ball

        # Mode indicator at the bottom
        mode_txt = "1 Player  (ESC = Menu)" if ai_mode else "2 Players  (ESC = Menu)"
        lbl_mode = font_small.render(mode_txt, True, GRAY)
        window.blit(lbl_mode, (WIN_WIDTH // 2 - lbl_mode.get_width() // 2, WIN_HEIGHT - 22))

        pg.display.update()           # Refresh the screen with everything drawn


# =============================================================
# FUNCTION: main_menu
# Shows the start menu and returns the chosen option
# =============================================================
def main_menu():
    """
    Main menu screen.
    Returns: "1p" (1 player), "2p" (2 players), or "quit"
    """

    # Index of the currently selected menu option (0, 1 or 2)
    selection = 0
    options = ["1 Player  (vs AI)", "2 Players", "Quit"]

    while True:
        window.fill(BLACK)

        # ── TITLE ─────────────────────────────────────────────
        txt_title = font_title.render("PING PONG", True, WHITE)
        rect_title = txt_title.get_rect(center=(WIN_WIDTH // 2, 120))
        window.blit(txt_title, rect_title)

        # Decorative line below the title
        pg.draw.line(window, GRAY, (WIN_WIDTH // 4, 170), (3 * WIN_WIDTH // 4, 170), 2)

        # ── MENU OPTIONS ──────────────────────────────────────
        for i, option in enumerate(options):
            # Selected option is shown in a different color with an arrow
            if i == selection:
                color  = YELLOW
                prefix = "▶  "
            else:
                color  = LIGHT_GRAY
                prefix = "    "

            txt_option = font_subtitle.render(prefix + option, True, color)
            rect_option = txt_option.get_rect(center=(WIN_WIDTH // 2, 260 + i * 60))
            window.blit(txt_option, rect_option)

        # ── INSTRUCTIONS ──────────────────────────────────────
        instructions = [
            "↑ ↓  Navigate   |   ENTER  Confirm",
            "P1: W / S    P2: ↑ / ↓ (2-player mode only)",
        ]
        for i, line in enumerate(instructions):
            txt = font_small.render(line, True, GRAY)
            rect = txt.get_rect(center=(WIN_WIDTH // 2, WIN_HEIGHT - 70 + i * 25))
            window.blit(txt, rect)

        pg.display.update()

        # ── MENU EVENTS ───────────────────────────────────────
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()

            if event.type == pg.KEYDOWN:
                # Arrow up → move up in the menu
                if event.key == pg.K_UP:
                    selection = (selection - 1) % len(options)  # % = modulo, makes it circular

                # Arrow down → move down in the menu
                if event.key == pg.K_DOWN:
                    selection = (selection + 1) % len(options)

                # Enter → confirm selection
                if event.key == pg.K_RETURN:
                    if selection == 0:
                        return "1p"
                    elif selection == 1:
                        return "2p"
                    elif selection == 2:
                        return "quit"


# =============================================================
# PROGRAM ENTRY POINT
# =============================================================
if __name__ == "__main__":

    # Outer loop: keeps the program running between games and menus
    while True:
        option = main_menu()   # Show the menu and wait for a choice

        if option == "quit":
            # Close pygame and exit the program cleanly
            pg.quit()
            sys.exit()

        elif option == "1p":
            ai_mode = True          # Enable AI for player 2
            result = play(ai_mode)

        elif option == "2p":
            ai_mode = False         # Two human players
            result = play(ai_mode)

        # If the player chose to return to the menu from the winner screen,
        # the while loop simply repeats and shows the menu again.
        # If they chose "restart", it also returns to the menu so the player
        # can pick the game mode again.
        # (The result "menu" or "restart" just goes back to the top of the while)