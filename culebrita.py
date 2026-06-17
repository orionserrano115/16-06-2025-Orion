import pygame
import time
import random

# Inicializar pygame
pygame.init()

# Dimensiones de la ventana
ancho = 600
alto = 400

# Colores
blanco = (255, 255, 255)
negro = (0, 0, 0)
rojo = (213, 50, 80)
verde = (0, 255, 0)
azul = (50, 153, 213)

# Crear ventana
ventana = pygame.display.set_mode((ancho, alto))
pygame.display.set_caption("Juego de la Culebrita")

# Reloj
clock = pygame.time.Clock()

# Tamaño del bloque de la serpiente
tam_bloque = 10
velocidad = 15

# Fuente
fuente = pygame.font.SysFont("bahnschrift", 25)

def mensaje(msg, color):
    texto = fuente.render(msg, True, color)
    ventana.blit(texto, [ancho / 6, alto / 3])

def juego():
    game_over = False
    game_close = False

    # Posición inicial de la serpiente
    x1 = ancho / 2
    y1 = alto / 2

    x1_cambio = 0
    y1_cambio = 0

    serpiente = []
    longitud_serpiente = 1

    # Posición inicial de la comida
    comida_x = round(random.randrange(0, ancho - tam_bloque) / 10.0) * 10.0
    comida_y = round(random.randrange(0, alto - tam_bloque) / 10.0) * 10.0

    while not game_over:

        while game_close:
            ventana.fill(azul)
            mensaje("Perdiste! Presiona C para continuar o Q para salir", rojo)
            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        game_over = True
                        game_close = False
                    if event.key == pygame.K_c:
                        juego()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game_over = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    x1_cambio = -tam_bloque
                    y1_cambio = 0
                elif event.key == pygame.K_RIGHT:
                    x1_cambio = tam_bloque
                    y1_cambio = 0
                elif event.key == pygame.K_UP:
                    y1_cambio = -tam_bloque
                    x1_cambio = 0
                elif event.key == pygame.K_DOWN:
                    y1_cambio = tam_bloque
                    x1_cambio = 0

        x1 += x1_cambio
        y1 += y1_cambio
        ventana.fill(azul)
        pygame.draw.rect(ventana, verde, [comida_x, comida_y, tam_bloque, tam_bloque])
        cabeza = []
        cabeza.append(x1)
        cabeza.append(y1)
        serpiente.append(cabeza)
        if len(serpiente) > longitud_serpiente:
            del serpiente[0]

        for x in serpiente[:-1]:
            if x == cabeza:
                game_close = True

        for x in serpiente:
            pygame.draw.rect(ventana, negro, [x[0], x[1], tam_bloque, tam_bloque])

        pygame.display.update()

        if x1 == comida_x and y1 == comida_y:
            comida_x = round(random.randrange(0, ancho - tam_bloque) / 10.0) * 10.0
            comida_y = round(random.randrange(0, alto - tam_bloque) / 10.0) * 10.0
            longitud_serpiente += 1

        clock.tick(velocidad)

    pygame.quit()
    quit()

juego()
