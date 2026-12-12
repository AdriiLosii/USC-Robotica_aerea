from environment import *
import time


# Build environment
def use_env(env_number):
    if env_number == 0:
        # Enviroment 0 (Default):
        size = [(-2,2),(-1,3),(0,3)]
        obs = [(-2,1,0),(1,1.5,1.5)]
        obs_sizes = [(3,0.5,3), (1,1.5,1.5)]
        obs_colors = ["crimson","limegreen"]
        start = [0,0,0.81]
        goal = [-1.5,2.5,1.5]

    elif env_number == 1:
        # Enviroment 1 (Agregar obstáculo para crear pasadizo estrecho):
        size = [(-2,2), (-1,3), (0,3)]
        obs = [(-2,1,0), (1,1.5,1.5), (1, 1.5, 0)]
        obs_sizes = [(3,0.5,3), (1,1.5,1.5), (1, 1.5, 1)]
        obs_colors = ["crimson", "limegreen", "blue"]
        start = [0,0,0.81]
        goal = [-1.5,2.5,1.5]

    elif env_number == 2:
        # Enviroment 2 (Encerrar el objetivo en una caja con solamente una apertura en el lateral opuesto al inicio):
        size = [(-2,2), (-1,3), (0,3)]
        # Paredes para formar la caja
        obs = [
            (-0.75, 1.0, 1.0),       # Pared trasera
            (0.75, 1.25, 1.25),       # Pared izq
            (-0.75, 1.25, 1.25),      # Pared der
            (-0.75, 1.25, 1.75),    # Pared superior
            (-0.75, 1.25, 1.0)      # Pared inferior
        ]
        obs_sizes = [
            (1.5, 0.25, 1.0),       # Tamaño pared trasera
            (-0.25, 1.0, 0.5),      # Tamaño pared izq
            (0.25, 1.0, 0.5),       # Tamaño pared der
            (1.5, 1.0, 0.25),       # Tamaño pared superior
            (1.5, 1.0, 0.25)        # Tamaño pared inferior
        ]
        obs_colors = ["crimson", "blue", "green", "yellow", "black"]
        start = [0.0, 0.0, 1.5]
        goal = [0.0, 1.75, 1.5]

    else:
        # Si se introduce otro número, se creará un entorno sin obstáculos
        size = [(-2,2),(-1,3),(0,3)]
        obs = []
        obs_sizes = []
        obs_colors = []
        start = [0,0,0.81]
        goal = [-1.5,2.5,1.5]


    return size, obs, obs_sizes, obs_colors, start, goal


# Función para cambiar fácilmente de un enviroment a otro
size, obs, obs_sizes, obs_colors, start, goal = use_env(2)

# Crear el entorno y ejecutar la búsqueda
env = Environment(size, obs, obs_sizes, obs_colors, start, goal)

# Utilizando RTT
start_time = time.time()
waypoints_RRT, iterations_RRT = env.search_RRT(start, goal, obs, obs_sizes, max_iter=10000, step_size=1.5)
end_time = time.time()
print("RTT:")
print("Número de waypoints:", len(waypoints_RRT))
print("Número de iteraciones:", iterations_RRT)
print("Tiempo de cómputo:", (end_time - start_time), "segundos")

# Visualización
env.plotTrajectory(waypoints_RRT, color="green")

# Utilizando BIT*
start_time = time.time()
waypoints_BIT, iterations_BIT = env.search_BIT(start, goal, obs, obs_sizes, max_iter=10000, step_size=1.5, batch_size=10)
end_time = time.time()
print("BIT*:")
print("Número de waypoints:", len(waypoints_BIT))
print("Número de iteraciones:", iterations_BIT)
print("Tiempo de cómputo:", (end_time - start_time), "segundos")

# Visualización
env.plotTrajectory(waypoints_BIT, color="purple")

plt.show()