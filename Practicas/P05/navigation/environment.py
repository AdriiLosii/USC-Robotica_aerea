# Import libraries
import matplotlib.pyplot as plt
import time
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.ticker import FormatStrFormatter
import numpy as np
from matplotlib.patches import FancyArrowPatch
from mpl_toolkits.mplot3d import proj3d
from itertools import product, combinations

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

	def search(self,s,t,obs,obs_sizes):
		# Compute a trajectory between s and t avoiding obstacles
		waypoints = []
		# TODO: Returns a set of waypoints between the start position s and the end position t
		return waypoints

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

