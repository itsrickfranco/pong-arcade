# --- IMPORTACIÓN DE LIBRERÍAS ---
import turtle   # Librería para dibujar gráficos mediante una "tortuga" que se mueve por pantalla
import time     # Para añadir pequeñas pausas en el juego


# =============================================================
# CONSTANTES DEL JUEGO
# =============================================================
ANCHO_VENTANA  = 800     # Ancho de la ventana en píxeles
ALTO_VENTANA   = 600     # Alto de la ventana en píxeles
PUNTAJE_MAX    = 5       # Puntos necesarios para ganar
VEL_PALETA     = 25      # Píxeles que se mueve la paleta con cada tecla
VEL_INICIAL    = 0.15    # Velocidad inicial del disco (valor más alto = más lento en turtle)


# =============================================================
# CONFIGURACIÓN DE LA VENTANA
# =============================================================

# Creamos el objeto Screen (pantalla) de turtle
ventana = turtle.Screen()
ventana.title("🏓 Pong - Turtle")          # Título de la ventana
ventana.bgcolor("black")                    # Color de fondo negro
ventana.setup(width=ANCHO_VENTANA, height=ALTO_VENTANA)  # Tamaño de la ventana

# tracer(0) desactiva las animaciones automáticas de turtle.
# Esto es MUY IMPORTANTE en juegos: sin esto cada movimiento
# se dibujaría lentamente uno a uno. Con tracer(0) controlamos
# cuándo actualizar la pantalla manualmente con update()
ventana.tracer(0)


# =============================================================
# FUNCIÓN: crear_tortuga
# Función auxiliar para crear y configurar una tortuga fácilmente
# =============================================================
def crear_tortuga(forma, color, x, y):
    """
    Crea una tortuga con la configuración indicada.

    En turtle, todo objeto en pantalla ES una tortuga.
    Las paletas son tortugas con forma de cuadrado estirado (stretch).
    El disco es una tortuga con forma de círculo.

    forma : "square" o "circle"
    color : color del objeto
    x, y  : posición inicial en la pantalla
             (0,0) es el centro; x va de -400 a 400; y de -300 a 300
    """
    t = turtle.Turtle()         # Creamos una nueva tortuga
    t.speed(0)                  # speed(0) = animación instantánea (no confundir con velocidad del juego)
    t.shape(forma)              # Forma del objeto: "square", "circle", "arrow", etc.
    t.color(color)              # Color del objeto
    t.penup()                   # penup() evita que la tortuga dibuje líneas al moverse
    t.goto(x, y)                # Movemos la tortuga a la posición (x, y)
    return t                    # Devolvemos la tortuga configurada


# =============================================================
# CREACIÓN DE LAS PALETAS Y EL DISCO
# =============================================================

# --- PALETA JUGADOR 1 (izquierda, color azul) ---
paleta_izq = crear_tortuga("square", "dodger blue", -350, 0)
# shapesize(alto, ancho) escala la forma base (20x20 píxeles)
# stretch_wid=5 → alto = 5 * 20 = 100px  |  stretch_len=1 → ancho = 1 * 20 = 20px
paleta_izq.shapesize(stretch_wid=5, stretch_len=1)

# --- PALETA JUGADOR 2 (derecha, color rojo) ---
paleta_der = crear_tortuga("square", "tomato", 350, 0)
paleta_der.shapesize(stretch_wid=5, stretch_len=1)

# --- DISCO / PELOTA ---
disco = crear_tortuga("circle", "white", 0, 0)
disco.shapesize(stretch_wid=0.8, stretch_len=0.8)  # Ligeramente más pequeño que 20px

# Velocidad del disco: cuántos píxeles avanza en cada eje por ciclo
disco.dx = 0.15    # Velocidad horizontal (positivo = derecha, negativo = izquierda)
disco.dy = 0.15    # Velocidad vertical   (positivo = arriba,  negativo = abajo)
# Nota: en turtle, los valores pequeños como 0.15 se usan porque
# el bucle corre muy rápido; valores como 5 harían el disco incontrolable


# =============================================================
# MARCADOR (HUD)
# Usamos una tortuga invisible que solo escribe texto
# =============================================================
marcador = turtle.Turtle()
marcador.speed(0)
marcador.color("white")
marcador.penup()
marcador.hideturtle()           # hideturtle() oculta la flecha de la tortuga (solo queremos el texto)
marcador.goto(0, 240)           # Posición del marcador: arriba al centro

# Puntajes de cada jugador
puntaje_izq = 0
puntaje_der = 0

def actualizar_marcador():
    """Borra el texto anterior y escribe el marcador actualizado."""
    marcador.clear()            # Borra todo el texto escrito por esta tortuga
    marcador.write(
        f"J1: {puntaje_izq}   J2: {puntaje_der}",
        align="center",         # Alineación del texto
        font=("Courier", 24, "bold")   # (fuente, tamaño, estilo)
    )

actualizar_marcador()           # Dibujamos el marcador inicial


# =============================================================
# LÍNEA CENTRAL PUNTEADA (decorativa)
# Usamos una tortuga que dibuja segmentos verticales
# =============================================================
linea_central = turtle.Turtle()
linea_central.speed(0)
linea_central.color("grey")
linea_central.penup()
linea_central.hideturtle()

# Dibujamos segmentos desde arriba hacia abajo
y_pos = 280          # Empezamos desde la parte superior
while y_pos > -280:
    linea_central.goto(0, y_pos)
    linea_central.pendown()         # pendown() activa el trazo
    linea_central.goto(0, y_pos - 15)
    linea_central.penup()           # penup() levanta el lápiz (deja un hueco)
    y_pos -= 30                     # Avanzamos al siguiente segmento


# =============================================================
# TEXTO DE CONTROLES (informativo, se muestra abajo)
# =============================================================
info = turtle.Turtle()
info.speed(0)
info.color("grey")
info.penup()
info.hideturtle()
info.goto(0, -270)
info.write("J1: W/S   |   J2: ↑/↓", align="center", font=("Courier", 12, "normal"))


# =============================================================
# FUNCIONES DE MOVIMIENTO DE PALETAS
# Cada función mueve una paleta en una dirección
# Se vincularán a teclas del teclado más adelante
# =============================================================

def paleta_izq_arriba():
    """Mueve la paleta izquierda hacia arriba."""
    y = paleta_izq.ycor()       # ycor() devuelve la coordenada Y actual de la tortuga
    # Límite superior: el centro de la paleta no supera 225
    # (300 borde - 50 mitad paleta - 25 margen = 225)
    if y < 225:
        paleta_izq.sety(y + VEL_PALETA)   # sety() establece una nueva coordenada Y

def paleta_izq_abajo():
    """Mueve la paleta izquierda hacia abajo."""
    y = paleta_izq.ycor()
    if y > -225:                # Límite inferior
        paleta_izq.sety(y - VEL_PALETA)

def paleta_der_arriba():
    """Mueve la paleta derecha hacia arriba."""
    y = paleta_der.ycor()
    if y < 225:
        paleta_der.sety(y + VEL_PALETA)

def paleta_der_abajo():
    """Mueve la paleta derecha hacia abajo."""
    y = paleta_der.ycor()
    if y > -225:
        paleta_der.sety(y - VEL_PALETA)


# =============================================================
# ASIGNACIÓN DE TECLAS
# listen() activa la escucha del teclado
# onkeypress() vincula una tecla a una función
# =============================================================
ventana.listen()                                      # IMPORTANTE: sin esto turtle no escucha el teclado

ventana.onkeypress(paleta_izq_arriba, "w")            # Tecla W → paleta izquierda sube
ventana.onkeypress(paleta_izq_abajo,  "s")            # Tecla S → paleta izquierda baja
ventana.onkeypress(paleta_der_arriba, "Up")           # Flecha ↑ → paleta derecha sube
ventana.onkeypress(paleta_der_abajo,  "Down")         # Flecha ↓ → paleta derecha baja


# =============================================================
# FUNCIÓN: resetear_disco
# Vuelve el disco al centro con una dirección invertida
# =============================================================
def resetear_disco(hacia_derecha=True):
    """
    Coloca el disco en el centro y establece su dirección.
    Se llama cuando alguien anota un punto.

    hacia_derecha : True = el disco sale hacia la derecha
                    False = sale hacia la izquierda
    """
    disco.goto(0, 0)             # goto(x, y) mueve la tortuga al punto indicado
    time.sleep(0.5)              # Pequeña pausa antes de reanudar

    # Velocidad base según dirección
    disco.dx =  VEL_INICIAL if hacia_derecha else -VEL_INICIAL
    disco.dy =  VEL_INICIAL


# =============================================================
# FUNCIÓN: mostrar_ganador
# Muestra un mensaje de victoria en pantalla
# =============================================================
def mostrar_ganador(jugador):
    """Muestra el mensaje de victoria y detiene el juego."""
    ganador_txt = turtle.Turtle()
    ganador_txt.speed(0)
    ganador_txt.color("yellow")
    ganador_txt.penup()
    ganador_txt.hideturtle()
    ganador_txt.goto(0, 0)
    ganador_txt.write(
        f"🏆 ¡{jugador} gana!",
        align="center",
        font=("Courier", 36, "bold")
    )
    ganador_txt.goto(0, -50)
    ganador_txt.color("white")
    ganador_txt.write(
        "Cierra la ventana para salir",
        align="center",
        font=("Courier", 16, "normal")
    )


# =============================================================
# BUCLE PRINCIPAL DEL JUEGO
# =============================================================
# En turtle no existe un bucle de eventos como en pygame.
# Usamos un bucle while True que se ejecuta continuamente.
# En cada iteración:
#   1. Movemos el disco
#   2. Comprobamos rebotes y colisiones
#   3. Comprobamos si alguien anotó un punto
#   4. Actualizamos la pantalla

juego_activo = True   # Variable que controla si el juego sigue corriendo

while juego_activo:

    # --- Actualizamos la pantalla ---
    # update() redibuja todo lo que ha cambiado desde la última llamada
    # Es necesario porque usamos tracer(0)
    ventana.update()

    # ── 1. MOVER EL DISCO ────────────────────────────────────
    # xcor() y ycor() devuelven las coordenadas actuales
    # setx() y sety() establecen nuevas coordenadas
    disco.setx(disco.xcor() + disco.dx)
    disco.sety(disco.ycor() + disco.dy)


    # ── 2. REBOTES EN TECHO Y SUELO ──────────────────────────
    # Si el disco toca el borde superior o inferior, invertimos dy
    if disco.ycor() > 280 or disco.ycor() < -280:
        disco.dy *= -1      # *= -1 invierte el signo (positivo ↔ negativo)


    # ── 3. PUNTUACIÓN ─────────────────────────────────────────
    # Si el disco sale por la derecha → punto para J1
    if disco.xcor() > 390:
        puntaje_izq += 1
        actualizar_marcador()
        # El disco sale hacia la izquierda (sirve al que acaba de fallar)
        resetear_disco(hacia_derecha=False)

        # Comprobamos si J1 ganó
        if puntaje_izq >= PUNTAJE_MAX:
            mostrar_ganador("Jugador 1")
            juego_activo = False    # Detenemos el bucle

    # Si el disco sale por la izquierda → punto para J2
    elif disco.xcor() < -390:
        puntaje_der += 1
        actualizar_marcador()
        resetear_disco(hacia_derecha=True)

        if puntaje_der >= PUNTAJE_MAX:
            mostrar_ganador("Jugador 2")
            juego_activo = False


    # ── 4. COLISIONES CON PALETAS ─────────────────────────────
    # Calculamos la distancia entre el disco y cada paleta.
    # Una paleta tiene: ancho = 20px, alto = 100px
    # Comprobamos si el disco está dentro del área de la paleta.

    # --- Colisión con paleta DERECHA ---
    # El disco está a la altura de la paleta (eje Y) y cerca del borde derecho (eje X)
    if (disco.xcor() > 330 and disco.xcor() < 360 and
        disco.ycor() < paleta_der.ycor() + 50 and
        disco.ycor() > paleta_der.ycor() - 50):
        # Reposicionamos el disco para que no quede "dentro" de la paleta
        disco.setx(330)
        disco.dx *= -1      # Invertimos la dirección horizontal

        # Aumentamos ligeramente la velocidad en cada rebote
        if abs(disco.dx) < 0.4:
            disco.dx *= 1.05
        if abs(disco.dy) < 0.4:
            disco.dy *= 1.05

    # --- Colisión con paleta IZQUIERDA ---
    if (disco.xcor() < -330 and disco.xcor() > -360 and
        disco.ycor() < paleta_izq.ycor() + 50 and
        disco.ycor() > paleta_izq.ycor() - 50):
        disco.setx(-330)
        disco.dx *= -1

        if abs(disco.dx) < 0.4:
            disco.dx *= 1.05
        if abs(disco.dy) < 0.4:
            disco.dy *= 1.05


# =============================================================
# MANTENER LA VENTANA ABIERTA AL TERMINAR
# mainloop() hace que la ventana no se cierre automáticamente
# al terminar el bucle while. Se cierra cuando el usuario
# hace clic en la X de la ventana.
# =============================================================
turtle.mainloop()