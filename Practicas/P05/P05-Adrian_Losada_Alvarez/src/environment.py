# Import libraries
import matplotlib.pyplot as plt
import time
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.ticker import FormatStrFormatter
import numpy as np
from matplotlib.patches import FancyArrowPatch
from mpl_toolkits.mplot3d import proj3d
from itertools import product, combinations
import random
import heapq


class Environment:
	def __init__(self, size, obs, obs_sizes, obs_colors, start, goal):
		fig = plt.figure()
		self.ax = fig.add_subplot(111, projection='3d')

		self.ax.axes.set_xlim3d(left=size[0][0], right=size[0][1]) 
		self.ax.axes.set_ylim3d(bottom=size[1][0], top=size[1][1]) 
		self.ax.axes.set_zlim3d(bottom=size[2][0], top=size[2][1]) 

		self.ax.set_xlabel('$X$', fontsize=20)
		self.ax.set_ylabel('$Y$', fontsize=20)
		self.ax.set_zlabel('$Z$', fontsize=20)

		self.plotSphere(start[0],start[1],start[2],"g",100,"Start")
		self.plotSphere(goal[0],goal[1],goal[2],"r",100, "Goal")

		for p,s,c in zip(obs,obs_sizes,obs_colors):
			self.plotCubeAt(pos=p, size=s, color=c)

	# Función que calcula la distancia euclidiana entre el punto "a" y el "b"
	def euc_distance(self, a, b):
		return np.linalg.norm(np.array(a) - np.array(b))

    # Función que verifica si un punto está dentro de algún obstáculo
	def is_in_collision(self, point, obs, obs_sizes):
		threshold = 0.2
		for o, size in zip(obs, obs_sizes):
			# Calculamos los límites del obstáculo en cada eje
			x_min, x_max = o[0] - threshold, o[0] + size[0] + threshold
			y_min, y_max = o[1] - threshold, o[1] + size[1] + threshold
			z_min, z_max = o[2] - threshold, o[2] + size[2] + threshold

			# Verificamos si el punto está dentro de los límites en todos los ejes
			if x_min <= point[0] <= x_max and y_min <= point[1] <= y_max and z_min <= point[2] <= z_max:
				return True

		# Si no está en colisión con ningún obstáculo
		return False

    # Función que verifica si algún punto de una trayectoria está en colisión
	def is_trajectory_in_collision(self, start, end, obs, obs_sizes, resolution=10):
		trajectory = np.linspace(np.array(start), np.array(end), resolution)
		for point in trajectory:
			if self.is_in_collision(point, obs, obs_sizes):
				return True
		return False

	# Función que calcula un nuevo punto a una distancia "step_size" de "from_point" hacia "to_point"
	def steer(self, from_point, to_point, step_size):
		vector = np.array(to_point) - np.array(from_point)
		distance_to_target = np.linalg.norm(vector)
		if distance_to_target < step_size:
			return tuple(to_point)
		direction = vector / distance_to_target

		return tuple(np.array(from_point) + step_size * direction)

	# Función que busca la trayectoria en el entorno 3D aplicando RRT
	def search_RRT(self, start, goal, obs, obs_sizes, max_iter=1000, step_size=10.0):
		# TODO: Returns a set of waypoints between the start position s and the end position t
		# Inicialización del árbol
		tree = {tuple(start): None}  # Diccionario nodo: padre

		# Contador de iteraciones
		iter = 0

		for _ in range(max_iter):
			# if iter % 1000 == 0:
			# 	print(iter)
			iter += 1
			# Generar un punto aleatorio en el espacio o seleccionar el objetivo con baja probabilidad
			if random.random() < 0.1:
				random_point = tuple(goal)
			else:
				random_point = tuple([
					random.uniform(self.ax.get_xlim3d()[0], self.ax.get_xlim3d()[1]),
					random.uniform(self.ax.get_ylim3d()[0], self.ax.get_ylim3d()[1]),
					random.uniform(self.ax.get_zlim3d()[0], self.ax.get_zlim3d()[1])
				])

			# Buscar el nodo más cercano y expandir el árbol
			nearest_point = min(tree.keys(), key=lambda node: self.euc_distance(node, random_point))
			new_point = self.steer(nearest_point, random_point, step_size)

			# Verificar colisiones con obstáculos
			if self.is_in_collision(new_point, obs, obs_sizes):
				continue

			# Verificar si la trayectoria del punto más cercano al nuevo punto está en colisión
			if self.is_trajectory_in_collision(nearest_point, new_point, obs, obs_sizes):
				continue

			# Agregar el nuevo punto al árbol
			tree[new_point] = nearest_point

			# Verificar si alcanzamos el objetivo, validando ambas trayectorias
			if self.euc_distance(new_point, goal) < step_size:
				# Verificar si la trayectoria desde el nuevo punto al objetivo está en colisión
				if not self.is_trajectory_in_collision(new_point, goal, obs, obs_sizes):
					tree[tuple(goal)] = new_point
					break

		# Reconstruir la trayectoria
		waypoints = []
		current = tuple(goal)
		while current is not None:
			waypoints.append(current)
			current = tree.get(current)

		# Invertimos para que vaya de start a goal
		waypoints.reverse()

		return waypoints, iter

	# Función que busca la trayectoria en el entorno 3D aplicando BIT*
	def search_BIT(self, start, goal, obs, obs_sizes, max_iter=100, step_size=10.0, batch_size=10):
		# Inicializar estructuras de datos
		tree = {tuple(start): None}  # Nodo: Padre
		cost = {tuple(start): 0}  # Nodo: Costo acumulado desde el inicio
		queue = []  # Cola de prioridad para explorar nodos
		heapq.heappush(queue, (0, tuple(start)))

		iter = 0
		found = False

		while iter < max_iter:
			# if iter % 1000 == 0:
			# 	print(iter)
			iter += 1
			# Procesar batch
			batch_nodes = []
			for _ in range(batch_size):
				if not queue:
					break
				_, current = heapq.heappop(queue)
				batch_nodes.append(current)

			# Expandir el batch
			for node in batch_nodes:
				for _ in range(batch_size):
					# Generar punto aleatorio en espacio o seleccionar el objetivo con probabilidad
					if random.random() < 0.1:
						random_point = tuple(goal)
					else:
						random_point = tuple([
							random.uniform(self.ax.get_xlim3d()[0], self.ax.get_xlim3d()[1]),
							random.uniform(self.ax.get_ylim3d()[0], self.ax.get_ylim3d()[1]),
							random.uniform(self.ax.get_zlim3d()[0], self.ax.get_zlim3d()[1])
						])

					# Generar nuevo punto hacia el punto aleatorio
					new_point = self.steer(node, random_point, step_size)

					# Verificar colisiones
					if self.is_in_collision(new_point, obs, obs_sizes):
						continue
					if self.is_trajectory_in_collision(node, new_point, obs, obs_sizes):
						continue

					# Calcular costos
					new_cost = cost[node] + self.euc_distance(node, new_point)
					if new_point in cost and new_cost >= cost[new_point]:
						continue

					# Actualizar árbol y costos
					tree[new_point] = node
					cost[new_point] = new_cost

					# Agregar a la cola con prioridad
					heuristic_cost = self.euc_distance(new_point, goal)	# Función heurística (distancia euclidiana)
					priority = new_cost + heuristic_cost
					heapq.heappush(queue, (priority, new_point))

					# Verificar si alcanzamos el objetivo
					if self.euc_distance(new_point, goal) < step_size:
						if not self.is_trajectory_in_collision(new_point, goal, obs, obs_sizes):
							tree[tuple(goal)] = new_point
							cost[tuple(goal)] = new_cost + self.euc_distance(new_point, goal)
							found = True
							break
				if found:
					break

			if found:
				break

		# Reconstruir la trayectoria
		waypoints = []
		current = tuple(goal) if found else None
		while current is not None:
			waypoints.append(current)
			current = tree.get(current)

		waypoints.reverse()
		return waypoints, iter

	def plotLine(self,s,t,lw=0.5,color="k"):
		# Plotting a line from s to t
		self.ax.plot([s[0], t[0]], [s[1], t[1]], [s[2], t[2]],lw=lw,color=color)

	def plotVector(self,s,t,lw=0.5,color="k"):
		# Plotting a vector from s to t
		a = Arrow3D([s[0], t[0]], [s[1], t[1]], [s[2], t[2]], mutation_scale=10,lw=lw, arrowstyle="-|>", color=color)
		self.ax.add_artist(a)

	def plotCubeAt(self,pos=(0,0,0), size=(1,1,1),**kwargs):
		# Plotting a cube element at position pos with size size
		if self.ax !=None:
			X, Y, Z = self.cuboid_data( pos, size )
			self.ax.plot_surface(X, Y, Z, rstride=1, cstride=1, **kwargs)

	def plotSphere(self,x,y,z,color,size, text=''):
		# Plotting a sphere at position x, y, z
		self.ax.scatter([x], [y], [z], color=color, s=size)
		if len(text) > 0:
			self.ax.text(x+0.1,y+0.1,z+0.1, text, size=10, zorder=1,color=color) 

	def plotTrajectory(self,waypoints,lw=0.5,color="k"):
		# Plotting a trajectory between the waypoints
		xdata = []
		ydata = []
		zdata = []
		for i in range(len(waypoints) - 1):
			w_s = waypoints[i]
			w_t = waypoints[i+1]
			t = 0.1
			for j in range(10):
				x = (w_t[0] - w_s[0])*t + w_s[0]
				y = (w_t[1] - w_s[1])*t + w_s[1]
				z = (w_t[2] - w_s[2])*t + w_s[2]
				t = t + 0.1
				xdata.append(x)
				ydata.append(y)
				zdata.append(z)		
				self.ax.scatter(xdata, ydata, zdata,lw=lw,color=color)

				plt.draw()
				plt.pause(1e-17)
				time.sleep(0.1)
		

	def cuboid_data(self,o, size=(1,1,1)):
		# code taken from
		# https://stackoverflow.com/a/35978146/4124317
		# suppose axis direction: x: to left; y: to inside; z: to upper
		# get the length, width, and height
		l, w, h = size
		x = [[o[0], o[0] + l, o[0] + l, o[0], o[0]],  
		 [o[0], o[0] + l, o[0] + l, o[0], o[0]],  
		 [o[0], o[0] + l, o[0] + l, o[0], o[0]],  
		 [o[0], o[0] + l, o[0] + l, o[0], o[0]]]  
		y = [[o[1], o[1], o[1] + w, o[1] + w, o[1]],  
		 [o[1], o[1], o[1] + w, o[1] + w, o[1]],  
		 [o[1], o[1], o[1], o[1], o[1]],          
		 [o[1] + w, o[1] + w, o[1] + w, o[1] + w, o[1] + w]]   
		z = [[o[2], o[2], o[2], o[2], o[2]],                       
		 [o[2] + h, o[2] + h, o[2] + h, o[2] + h, o[2] + h],   
		 [o[2], o[2], o[2] + h, o[2] + h, o[2]],               
		 [o[2], o[2], o[2] + h, o[2] + h, o[2]]]               
		return np.array(x), np.array(y), np.array(z)


class Arrow3D(FancyArrowPatch):

	def __init__(self, xs, ys, zs, *args, **kwargs):
		FancyArrowPatch.__init__(self, (0, 0), (0, 0), *args, **kwargs)
		self._verts3d = xs, ys, zs

	def do_3d_projection(self, renderer=None):
		xs3d, ys3d, zs3d = self._verts3d
		xs, ys, zs = proj3d.proj_transform(xs3d, ys3d, zs3d, self.axes.M)
		self.set_positions((xs[0],ys[0]),(xs[1],ys[1]))

		return np.min(zs)

	def draw(self, renderer):
		xs3d, ys3d, zs3d = self._verts3d
		xs, ys, zs = proj3d.proj_transform(xs3d, ys3d, zs3d, renderer.M)
		self.set_positions((xs[0], ys[0]), (xs[1], ys[1]))
		FancyArrowPatch.draw(self, renderer)

