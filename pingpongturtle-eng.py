# --- LIBRARY IMPORTS ---
import turtle   # Library for drawing graphics using a "turtle" that moves around the screen
import time     # To add small pauses in the game


# =============================================================
# GAME CONSTANTS
# =============================================================
WIN_WIDTH    = 800     # Window width in pixels
WIN_HEIGHT   = 600     # Window height in pixels
MAX_SCORE    = 5       # Points needed to win
PADDLE_SPEED = 25      # Pixels the paddle moves with each key press
INITIAL_SPEED = 0.15  # Initial ball speed (higher value = slower in turtle)


# =============================================================
# WINDOW SETUP
# =============================================================

# Create the turtle Screen object
window = turtle.Screen()
window.title("🏓 Pong - Turtle")              # Window title
window.bgcolor("black")                        # Black background
window.setup(width=WIN_WIDTH, height=WIN_HEIGHT)  # Window size

# tracer(0) disables turtle's automatic animations.
# This is VERY IMPORTANT in games: without it, every movement
# would be drawn slowly one by one. With tracer(0) we control
# when to update the screen manually using update()
window.tracer(0)


# =============================================================
# FUNCTION: create_turtle
# Helper function to create and configure a turtle easily
# =============================================================
def create_turtle(shape, color, x, y):
    """
    Creates a turtle with the given configuration.

    In turtle, every object on screen IS a turtle.
    Paddles are turtles with a stretched square shape.
    The ball is a turtle with a circle shape.

    shape : "square" or "circle"
    color : object color
    x, y  : initial position on screen
             (0,0) is the center; x ranges from -400 to 400; y from -300 to 300
    """
    t = turtle.Turtle()         # Create a new turtle
    t.speed(0)                  # speed(0) = instant animation (not to be confused with game speed)
    t.shape(shape)              # Object shape: "square", "circle", "arrow", etc.
    t.color(color)              # Object color
    t.penup()                   # penup() prevents the turtle from drawing lines as it moves
    t.goto(x, y)                # Move the turtle to position (x, y)
    return t                    # Return the configured turtle


# =============================================================
# CREATING PADDLES AND BALL
# =============================================================

# --- PLAYER 1 PADDLE (left, blue) ---
left_paddle = create_turtle("square", "dodger blue", -350, 0)
# shapesize(height, width) scales the base shape (20x20 pixels)
# stretch_wid=5 → height = 5 * 20 = 100px  |  stretch_len=1 → width = 1 * 20 = 20px
left_paddle.shapesize(stretch_wid=5, stretch_len=1)

# --- PLAYER 2 PADDLE (right, red) ---
right_paddle = create_turtle("square", "tomato", 350, 0)
right_paddle.shapesize(stretch_wid=5, stretch_len=1)

# --- BALL ---
ball = create_turtle("circle", "white", 0, 0)
ball.shapesize(stretch_wid=0.8, stretch_len=0.8)  # Slightly smaller than 20px

# Ball speed: how many pixels it moves per axis each cycle
ball.dx = 0.15    # Horizontal speed (positive = right, negative = left)
ball.dy = 0.15    # Vertical speed   (positive = up,    negative = down)
# Note: in turtle, small values like 0.15 are used because
# the loop runs very fast; values like 5 would make the ball uncontrollable


# =============================================================
# SCOREBOARD (HUD)
# We use an invisible turtle that only writes text
# =============================================================
scoreboard = turtle.Turtle()
scoreboard.speed(0)
scoreboard.color("white")
scoreboard.penup()
scoreboard.hideturtle()           # hideturtle() hides the turtle arrow (we only want the text)
scoreboard.goto(0, 240)           # Scoreboard position: top center

# Each player's score
score_left  = 0
score_right = 0

def update_scoreboard():
    """Clears the previous text and writes the updated scoreboard."""
    scoreboard.clear()            # Clears all text written by this turtle
    scoreboard.write(
        f"P1: {score_left}   P2: {score_right}",
        align="center",           # Text alignment
        font=("Courier", 24, "bold")   # (font, size, style)
    )

update_scoreboard()               # Draw the initial scoreboard


# =============================================================
# DASHED CENTER LINE (decorative)
# We use a turtle that draws vertical segments
# =============================================================
center_line = turtle.Turtle()
center_line.speed(0)
center_line.color("grey")
center_line.penup()
center_line.hideturtle()

# Draw segments from top to bottom
y_pos = 280          # Start from the top
while y_pos > -280:
    center_line.goto(0, y_pos)
    center_line.pendown()         # pendown() activates drawing
    center_line.goto(0, y_pos - 15)
    center_line.penup()           # penup() lifts the pen (leaves a gap)
    y_pos -= 30                   # Move to the next segment


# =============================================================
# CONTROLS TEXT (informational, shown at the bottom)
# =============================================================
info = turtle.Turtle()
info.speed(0)
info.color("grey")
info.penup()
info.hideturtle()
info.goto(0, -270)
info.write("P1: W/S   |   P2: ↑/↓", align="center", font=("Courier", 12, "normal"))


# =============================================================
# PADDLE MOVEMENT FUNCTIONS
# Each function moves a paddle in one direction.
# They will be bound to keyboard keys below.
# =============================================================

def left_paddle_up():
    """Moves the left paddle up."""
    y = left_paddle.ycor()       # ycor() returns the turtle's current Y coordinate
    # Upper limit: paddle center must not exceed 225
    # (300 edge - 50 half paddle - 25 margin = 225)
    if y < 225:
        left_paddle.sety(y + PADDLE_SPEED)   # sety() sets a new Y coordinate

def left_paddle_down():
    """Moves the left paddle down."""
    y = left_paddle.ycor()
    if y > -225:                # Lower limit
        left_paddle.sety(y - PADDLE_SPEED)

def right_paddle_up():
    """Moves the right paddle up."""
    y = right_paddle.ycor()
    if y < 225:
        right_paddle.sety(y + PADDLE_SPEED)

def right_paddle_down():
    """Moves the right paddle down."""
    y = right_paddle.ycor()
    if y > -225:
        right_paddle.sety(y - PADDLE_SPEED)


# =============================================================
# KEY BINDINGS
# listen() activates keyboard listening
# onkeypress() binds a key to a function
# =============================================================
window.listen()                                         # IMPORTANT: without this turtle won't detect keys

window.onkeypress(left_paddle_up,    "w")              # W key → left paddle up
window.onkeypress(left_paddle_down,  "s")              # S key → left paddle down
window.onkeypress(right_paddle_up,   "Up")             # ↑ arrow → right paddle up
window.onkeypress(right_paddle_down, "Down")           # ↓ arrow → right paddle down


# =============================================================
# FUNCTION: reset_ball
# Returns the ball to the center with a reversed direction
# =============================================================
def reset_ball(go_right=True):
    """
    Places the ball at the center and sets its direction.
    Called when someone scores a point.

    go_right : True = ball goes to the right
               False = ball goes to the left
    """
    ball.goto(0, 0)             # goto(x, y) moves the turtle to the given point
    time.sleep(0.5)             # Short pause before resuming

    # Base speed based on direction
    ball.dx =  INITIAL_SPEED if go_right else -INITIAL_SPEED
    ball.dy =  INITIAL_SPEED


# =============================================================
# FUNCTION: show_winner
# Displays a victory message on screen
# =============================================================
def show_winner(player):
    """Displays the victory message and stops the game."""
    winner_txt = turtle.Turtle()
    winner_txt.speed(0)
    winner_txt.color("yellow")
    winner_txt.penup()
    winner_txt.hideturtle()
    winner_txt.goto(0, 0)
    winner_txt.write(
        f"🏆 {player} wins!",
        align="center",
        font=("Courier", 36, "bold")
    )
    winner_txt.goto(0, -50)
    winner_txt.color("white")
    winner_txt.write(
        "Close the window to exit",
        align="center",
        font=("Courier", 16, "normal")
    )


# =============================================================
# MAIN GAME LOOP
# =============================================================
# In turtle there is no event loop like in pygame.
# We use a while True loop that runs continuously.
# Each iteration:
#   1. Move the ball
#   2. Check bounces and collisions
#   3. Check if someone scored a point
#   4. Update the screen

game_active = True   # Variable that controls whether the game is still running

while game_active:

    # --- Update the screen ---
    # update() redraws everything that has changed since the last call
    # This is necessary because we use tracer(0)
    window.update()

    # ── 1. MOVE THE BALL ──────────────────────────────────────
    # xcor() and ycor() return the current coordinates
    # setx() and sety() set new coordinates
    ball.setx(ball.xcor() + ball.dx)
    ball.sety(ball.ycor() + ball.dy)


    # ── 2. TOP AND BOTTOM WALL BOUNCES ────────────────────────
    # If the ball hits the top or bottom edge, reverse dy
    if ball.ycor() > 280 or ball.ycor() < -280:
        ball.dy *= -1      # *= -1 reverses the sign (positive ↔ negative)


    # ── 3. SCORING ────────────────────────────────────────────
    # If the ball goes off the right side → point for P1
    if ball.xcor() > 390:
        score_left += 1
        update_scoreboard()
        # Ball goes to the left (serves toward the one who just missed)
        reset_ball(go_right=False)

        # Check if P1 won
        if score_left >= MAX_SCORE:
            show_winner("Player 1")
            game_active = False    # Stop the loop

    # If the ball goes off the left side → point for P2
    elif ball.xcor() < -390:
        score_right += 1
        update_scoreboard()
        reset_ball(go_right=True)

        if score_right >= MAX_SCORE:
            show_winner("Player 2")
            game_active = False


    # ── 4. PADDLE COLLISIONS ──────────────────────────────────
    # We calculate the distance between the ball and each paddle.
    # A paddle is: width = 20px, height = 100px
    # We check if the ball is within the paddle's area.

    # --- Collision with RIGHT paddle ---
    # Ball is at the paddle's height (Y axis) and near the right edge (X axis)
    if (ball.xcor() > 330 and ball.xcor() < 360 and
        ball.ycor() < right_paddle.ycor() + 50 and
        ball.ycor() > right_paddle.ycor() - 50):
        # Reposition the ball so it doesn't get stuck inside the paddle
        ball.setx(330)
        ball.dx *= -1      # Reverse horizontal direction

        # Slightly increase speed on each bounce
        if abs(ball.dx) < 0.4:
            ball.dx *= 1.05
        if abs(ball.dy) < 0.4:
            ball.dy *= 1.05

    # --- Collision with LEFT paddle ---
    if (ball.xcor() < -330 and ball.xcor() > -360 and
        ball.ycor() < left_paddle.ycor() + 50 and
        ball.ycor() > left_paddle.ycor() - 50):
        ball.setx(-330)
        ball.dx *= -1

        if abs(ball.dx) < 0.4:
            ball.dx *= 1.05
        if abs(ball.dy) < 0.4:
            ball.dy *= 1.05


# =============================================================
# KEEP THE WINDOW OPEN AFTER THE GAME ENDS
# mainloop() prevents the window from closing automatically
# when the while loop ends. It closes when the user
# clicks the X button on the window.
# =============================================================
turtle.mainloop()