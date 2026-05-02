# --- IMPORTACIÓN DE LIBRERÍAS ---
import pygame as pg   # Librería principal para crear el juego (gráficos, sonido, eventos)
import sys            # Para cerrar el programa de forma limpia con sys.exit()
import random         # Para darle un ángulo inicial aleatorio al disco

pg.init()  # Inicializamos todos los módulos de pygame (siempre debe ir al principio)

# =============================================================
# CONSTANTES GLOBALES
# Usamos MAYÚSCULAS por convención para constantes que no cambian
# =============================================================
VEN_ANCHO  = 800       # Ancho de la ventana en píxeles
VEN_ALTO   = 600       # Alto de la ventana en píxeles (cambiado de 800 a 600, más estándar para Pong)
FPS        = 60        # Fotogramas por segundo (controla la velocidad del juego)
PUNTAJE_MAX = 5        # Puntos necesarios para ganar

# --- COLORES (formato RGB: Rojo, Verde, Azul; valores del 0 al 255) ---
NEGRO      = (0,   0,   0)
BLANCO     = (255, 255, 255)
ROJO       = (255, 50,  50)
VERDE      = (50,  255, 50)
AZUL       = (50,  150, 255)
AMARILLO   = (255, 230, 100)
GRIS       = (100, 100, 100)
GRIS_CLARO = (180, 180, 180)

# --- VENTANA DEL JUEGO ---
ventana = pg.display.set_mode((VEN_ANCHO, VEN_ALTO))
pg.display.set_caption("🏓 Ping Pong")  # Título de la ventana

# --- RELOJ para controlar los FPS ---
# Clock evita que el juego corra a diferentes velocidades en distintas PCs
reloj = pg.time.Clock()

# --- FUENTES DE TEXTO ---
fuente_titulo    = pg.font.SysFont('arial', 60, bold=True)
fuente_subtitulo = pg.font.SysFont('arial', 30, bold=True)
fuente_menu      = pg.font.SysFont('arial', 26)
fuente_hud       = pg.font.SysFont('arial', 28, bold=True)   # HUD = marcador en pantalla
fuente_ganador   = pg.font.SysFont('arial', 48, bold=True)
fuente_pequena   = pg.font.SysFont('arial', 18)


# =============================================================
# CLASE: Jugador
# Representa la paleta (raqueta) de cada jugador
# =============================================================
class Jugador:
    def __init__(self, x, y, ancho=15, alto=90):
        """
        x, y    : Posición inicial de la paleta
        ancho   : Ancho en píxeles de la paleta
        alto    : Alto en píxeles de la paleta
        """
        self.x      = x
        self.y      = y
        self.ancho  = ancho
        self.alto   = alto
        self.vel    = 6        # Velocidad de movimiento (píxeles por frame)
        self.score  = 0        # Puntaje del jugador
        self.color  = BLANCO   # Color por defecto

    def dibujar(self):
        """Dibuja la paleta como un rectángulo en la ventana."""
        # pg.draw.rect(superficie, color, (x, y, ancho, alto))
        pg.draw.rect(ventana, self.color, (self.x, self.y, self.ancho, self.alto))
        # Añadimos bordes redondeados con border_radius
        pg.draw.rect(ventana, self.color, (self.x, self.y, self.ancho, self.alto), border_radius=4)

    def mover_arriba(self):
        """Mueve la paleta hacia arriba, sin salirse de la pantalla."""
        # El límite superior es 0 (borde de la ventana)
        if self.y > 0:
            self.y -= self.vel

    def mover_abajo(self):
        """Mueve la paleta hacia abajo, sin salirse de la pantalla."""
        # El límite inferior: la paleta no debe superar el borde inferior
        if self.y + self.alto < VEN_ALTO:
            self.y += self.vel

    def get_rect(self):
        """
        Devuelve un objeto pygame.Rect con la posición y tamaño de la paleta.
        Rect es muy útil para detectar colisiones con colliderect()
        """
        return pg.Rect(self.x, self.y, self.ancho, self.alto)


# =============================================================
# CLASE: Disco (pelota)
# Representa la pelota del juego
# =============================================================
class Disco:
    def __init__(self):
        """Inicializa el disco en el centro de la pantalla."""
        self.radio  = 10                    # Radio del círculo en píxeles
        self.vel    = 5                     # Velocidad base
        self.color  = AMARILLO
        self.reset()                        # Posición y dirección inicial

    def reset(self):
        """
        Coloca el disco en el centro y le da una dirección aleatoria.
        Se llama al inicio y cada vez que alguien anota un punto.
        """
        self.x = VEN_ANCHO // 2            # // es división entera (sin decimales)
        self.y = VEN_ALTO  // 2
        # random.choice([1, -1]) elige aleatoriamente entre ir a la derecha o izquierda
        self.vel_x = self.vel * random.choice([1, -1])
        self.vel_y = self.vel * random.choice([1, -1])

    def dibujar(self):
        """Dibuja el disco como un círculo en la ventana."""
        # pg.draw.circle(superficie, color, (centro_x, centro_y), radio)
        pg.draw.circle(ventana, self.color, (int(self.x), int(self.y)), self.radio)
        # Añadimos un brillo sutil (círculo más pequeño y claro encima)
        pg.draw.circle(ventana, BLANCO, (int(self.x) - 3, int(self.y) - 3), 3)

    def mover(self):
        """Actualiza la posición del disco según su velocidad."""
        self.x += self.vel_x
        self.y += self.vel_y

    def rebotar_vertical(self):
        """Invierte la dirección vertical (rebote en techo/suelo)."""
        self.vel_y *= -1

    def rebotar_horizontal(self):
        """
        Invierte la dirección horizontal (rebote en paleta).
        También aumenta ligeramente la velocidad para que el juego
        se vuelva más difícil con el tiempo.
        """
        self.vel_x *= -1
        # Aumentamos la velocidad un 3% en cada rebote, con un máximo de 15
        if abs(self.vel_x) < 15:
            self.vel_x *= 1.07
        if abs(self.vel_y) < 15:
            self.vel_y *= 1.07

    def get_rect(self):
        """Devuelve el Rect del disco para detección de colisiones."""
        return pg.Rect(self.x - self.radio, self.y - self.radio,
                       self.radio * 2,      self.radio * 2)


# =============================================================
# FUNCIÓN: ia_mover
# Controla el movimiento automático del jugador 2 (IA)
# =============================================================
def ia_mover(jugador_ia, disco):
    """
    Mueve la paleta de la IA siguiendo la pelota.
    El centro de la paleta intenta alinearse con el disco.

    jugador_ia : objeto Jugador que controla la IA
    disco      : objeto Disco actual
    """
    centro_paleta = jugador_ia.y + jugador_ia.alto // 2  # Centro vertical de la paleta

    # Si el centro de la paleta está por encima del disco → bajar
    if centro_paleta < disco.y - 5:     # El -5 añade una pequeña zona muerta para evitar temblor
        jugador_ia.mover_abajo()
    # Si el centro de la paleta está por debajo del disco → subir
    elif centro_paleta > disco.y + 5:
        jugador_ia.mover_arriba()


# =============================================================
# FUNCIÓN: dibujar_linea_central
# Dibuja la línea punteada del centro del campo
# =============================================================
def dibujar_linea_central():
    """Dibuja una línea punteada vertical en el centro de la pantalla."""
    segmento_alto = 15    # Alto de cada segmento de la línea
    separacion    = 10    # Espacio entre segmentos
    x_centro      = VEN_ANCHO // 2
    y              = 0

    while y < VEN_ALTO:
        pg.draw.rect(ventana, GRIS, (x_centro - 2, y, 4, segmento_alto))
        y += segmento_alto + separacion   # Avanzamos al siguiente segmento


# =============================================================
# FUNCIÓN: dibujar_hud
# Dibuja el marcador (puntuación) durante el juego
# =============================================================
def dibujar_hud(j1, j2):
    """
    Muestra los puntajes de ambos jugadores en la parte superior.
    j1, j2 : objetos Jugador
    """
    # Puntaje jugador 1 (izquierda)
    txt_j1 = fuente_hud.render(str(j1.score), True, AZUL)
    ventana.blit(txt_j1, (VEN_ANCHO // 4, 15))    # blit() dibuja texto/imagen sobre la ventana

    # Puntaje jugador 2 (derecha)
    txt_j2 = fuente_hud.render(str(j2.score), True, ROJO)
    ventana.blit(txt_j2, (3 * VEN_ANCHO // 4, 15))

    # Etiquetas pequeñas
    lbl_j1 = fuente_pequena.render("J1", True, GRIS_CLARO)
    lbl_j2 = fuente_pequena.render("J2", True, GRIS_CLARO)
    ventana.blit(lbl_j1, (VEN_ANCHO // 4 - 5,  45))
    ventana.blit(lbl_j2, (3 * VEN_ANCHO // 4 - 5, 45))


# =============================================================
# FUNCIÓN: pantalla_ganador
# Muestra la pantalla de victoria y espera input del usuario
# =============================================================
def pantalla_ganador(ganador):
    """
    Muestra quién ganó y da la opción de jugar de nuevo o salir.
    ganador : string con el nombre del ganador
    """
    esperando = True
    while esperando:
        ventana.fill(NEGRO)

        # --- Título del ganador ---
        txt_ganador = fuente_ganador.render(f"¡{ganador} gana!", True, VERDE)
        rect_ganador = txt_ganador.get_rect(center=(VEN_ANCHO // 2, VEN_ALTO // 2 - 60))
        ventana.blit(txt_ganador, rect_ganador)

        # --- Opciones ---
        txt_reiniciar = fuente_subtitulo.render("Pulsa R para jugar de nuevo", True, BLANCO)
        rect_r = txt_reiniciar.get_rect(center=(VEN_ANCHO // 2, VEN_ALTO // 2 + 20))
        ventana.blit(txt_reiniciar, rect_r)

        txt_salir = fuente_subtitulo.render("Pulsa ESC para volver al menú", True, GRIS_CLARO)
        rect_esc = txt_salir.get_rect(center=(VEN_ANCHO // 2, VEN_ALTO // 2 + 70))
        ventana.blit(txt_salir, rect_esc)

        pg.display.update()

        # Detectamos las teclas pulsadas
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_r:        # R → repetir
                    return "reiniciar"
                if event.key == pg.K_ESCAPE:   # ESC → menú
                    return "menu"


# =============================================================
# FUNCIÓN: jugar
# Bucle principal del juego
# =============================================================
def jugar(modo_ia):
    """
    Ejecuta el bucle principal del juego.
    modo_ia : True = 1 jugador (contra IA)  |  False = 2 jugadores
    """

    # --- Creamos los objetos del juego ---
    # Jugador 1: paleta izquierda, centrada verticalmente
    j1 = Jugador(x=20,           y=VEN_ALTO // 2 - 45)
    j1.color = AZUL

    # Jugador 2: paleta derecha, centrada verticalmente
    j2 = Jugador(x=VEN_ANCHO - 35, y=VEN_ALTO // 2 - 45)
    j2.color = ROJO

    # Disco / pelota
    disco = Disco()

    # Pequeña pausa al iniciar para que el jugador se prepare
    pg.time.delay(600)

    # --- BUCLE PRINCIPAL DEL JUEGO ---
    corriendo = True
    while corriendo:

        reloj.tick(FPS)   # Limita el juego a FPS fotogramas por segundo

        # ── 1. GESTIÓN DE EVENTOS ─────────────────────────────
        for event in pg.event.get():
            if event.type == pg.QUIT:   # Clic en la X de la ventana
                pg.quit()
                sys.exit()
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:   # ESC → volver al menú
                    return "menu"

        # ── 2. MOVIMIENTO DE JUGADORES ────────────────────────
        # get_pressed() devuelve el estado de TODAS las teclas en cada frame
        teclas = pg.key.get_pressed()

        # Controles Jugador 1: W (arriba) y S (abajo)
        if teclas[pg.K_w]:
            j1.mover_arriba()
        if teclas[pg.K_s]:
            j1.mover_abajo()

        # Controles Jugador 2: flechas ↑↓ (solo si NO es modo IA)
        if not modo_ia:
            if teclas[pg.K_UP]:
                j2.mover_arriba()
            if teclas[pg.K_DOWN]:
                j2.mover_abajo()
        else:
            # En modo IA, el jugador 2 se mueve automáticamente
            ia_mover(j2, disco)

        # ── 3. MOVIMIENTO DEL DISCO ───────────────────────────
        disco.mover()

        # ── 4. REBOTES EN TECHO Y SUELO ──────────────────────
        if disco.y - disco.radio <= 0 or disco.y + disco.radio >= VEN_ALTO:
            disco.rebotar_vertical()

        # ── 5. COLISIONES CON PALETAS ─────────────────────────
        # colliderect() devuelve True si dos rectángulos se superponen
        if disco.get_rect().colliderect(j1.get_rect()):
            disco.x = j1.x + j1.ancho + disco.radio  # Evitamos que el disco quede "pegado"
            disco.rebotar_horizontal()

        if disco.get_rect().colliderect(j2.get_rect()):
            disco.x = j2.x - disco.radio              # Evitamos que el disco quede "pegado"
            disco.rebotar_horizontal()

        # ── 6. PUNTUACIÓN ─────────────────────────────────────
        # Si el disco sale por la derecha → punto para J1
        if disco.x - disco.radio > VEN_ANCHO:
            j1.score += 1
            disco.reset()               # El disco vuelve al centro
            pg.time.delay(700)          # Pequeña pausa dramática

        # Si el disco sale por la izquierda → punto para J2
        elif disco.x + disco.radio < 0:
            j2.score += 1
            disco.reset()
            pg.time.delay(700)

        # ── 7. CONDICIÓN DE VICTORIA ──────────────────────────
        if j1.score >= PUNTAJE_MAX:
            resultado = pantalla_ganador("Jugador 1")
            return resultado
        if j2.score >= PUNTAJE_MAX:
            nombre = "IA" if modo_ia else "Jugador 2"
            resultado = pantalla_ganador(nombre)
            return resultado

        # ── 8. DIBUJAR TODO EN PANTALLA ───────────────────────
        ventana.fill(NEGRO)          # Limpiamos la pantalla (fondo negro)
        dibujar_linea_central()      # Línea central punteada
        dibujar_hud(j1, j2)          # Marcador
        j1.dibujar()                 # Paleta jugador 1
        j2.dibujar()                 # Paleta jugador 2
        disco.dibujar()              # Disco/pelota

        # Indicador del modo en la parte inferior
        modo_txt = "1 Jugador  (ESC = Menú)" if modo_ia else "2 Jugadores  (ESC = Menú)"
        lbl_modo = fuente_pequena.render(modo_txt, True, GRIS)
        ventana.blit(lbl_modo, (VEN_ANCHO // 2 - lbl_modo.get_width() // 2, VEN_ALTO - 22))

        pg.display.update()           # Actualizamos la pantalla con todo lo dibujado


# =============================================================
# FUNCIÓN: menu_principal
# Muestra el menú de inicio y devuelve la opción elegida
# =============================================================
def menu_principal():
    """
    Pantalla de menú principal.
    Devuelve: "1j" (1 jugador), "2j" (2 jugadores), o "salir"
    """

    # Índice de la opción seleccionada en el menú (0, 1 o 2)
    seleccion = 0
    opciones = ["1 Jugador  (vs IA)", "2 Jugadores", "Salir"]

    while True:
        ventana.fill(NEGRO)

        # ── TÍTULO ───────────────────────────────────────────
        txt_titulo = fuente_titulo.render("PING PONG", True, BLANCO)
        rect_titulo = txt_titulo.get_rect(center=(VEN_ANCHO // 2, 120))
        ventana.blit(txt_titulo, rect_titulo)

        # Línea decorativa bajo el título
        pg.draw.line(ventana, GRIS, (VEN_ANCHO // 4, 170), (3 * VEN_ANCHO // 4, 170), 2)

        # ── OPCIONES DEL MENÚ ────────────────────────────────
        for i, opcion in enumerate(opciones):
            # La opción seleccionada se muestra en color distinto y con flecha
            if i == seleccion:
                color = AMARILLO
                prefijo = "▶  "
            else:
                color = GRIS_CLARO
                prefijo = "    "

            txt_opcion = fuente_subtitulo.render(prefijo + opcion, True, color)
            rect_opcion = txt_opcion.get_rect(center=(VEN_ANCHO // 2, 260 + i * 60))
            ventana.blit(txt_opcion, rect_opcion)

        # ── INSTRUCCIONES ────────────────────────────────────
        instrucciones = [
            "↑ ↓  Navegar   |   ENTER  Confirmar",
            "J1: W / S    J2: ↑ / ↓ (solo 2 jugadores)",
        ]
        for i, linea in enumerate(instrucciones):
            txt = fuente_pequena.render(linea, True, GRIS)
            rect = txt.get_rect(center=(VEN_ANCHO // 2, VEN_ALTO - 70 + i * 25))
            ventana.blit(txt, rect)

        pg.display.update()

        # ── EVENTOS DEL MENÚ ─────────────────────────────────
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()

            if event.type == pg.KEYDOWN:
                # Flecha arriba → subir en el menú
                if event.key == pg.K_UP:
                    seleccion = (seleccion - 1) % len(opciones)  # % = módulo, hace que sea circular

                # Flecha abajo → bajar en el menú
                if event.key == pg.K_DOWN:
                    seleccion = (seleccion + 1) % len(opciones)

                # Enter → confirmar selección
                if event.key == pg.K_RETURN:
                    if seleccion == 0:
                        return "1j"
                    elif seleccion == 1:
                        return "2j"
                    elif seleccion == 2:
                        return "salir"


# =============================================================
# PUNTO DE ENTRADA DEL PROGRAMA
# =============================================================
if __name__ == "__main__":

    # Bucle externo: mantiene el programa corriendo entre partidas y menús
    while True:
        opcion = menu_principal()   # Mostramos el menú y esperamos una elección

        if opcion == "salir":
            # Cerramos pygame y terminamos el programa limpiamente
            pg.quit()
            sys.exit()

        elif opcion == "1j":
            modo_ia = True          # Activamos la IA para el jugador 2
            resultado = jugar(modo_ia)

        elif opcion == "2j":
            modo_ia = False         # Dos jugadores humanos
            resultado = jugar(modo_ia)

        # Si el jugador eligió volver al menú desde la pantalla de victoria,
        # el bucle while simplemente repite y vuelve a mostrar el menú.
        # Si eligió "reiniciar", también vuelve al menú para que el usuario
        # elija el modo de juego de nuevo.
        # (El resultado "menu" o "reiniciar" simplemente vuelve al inicio del while)