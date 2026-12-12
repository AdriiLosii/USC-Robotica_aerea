import numpy as np
from environment import *

# Build environment

# size = [(x_min,x_max),(y_min,y_max),(z_min,z_max)]
size = [(-2,2),(-1,3),(0,3)]
obs = [(-2,1,0),(1,1.5,1.5)]
obs_sizes = [(3,0.5,3), (1,1.5,1.5)]
obs_colors = ["crimson","limegreen"]
start = [0,0,0.81]
goal = [-1.5,2.5,1.5]

env = Environment(size, obs, obs_sizes, obs_colors, start, goal)

waypoints = env.search(start, goal, obs, obs_sizes)
# Comment the following line when the search algorithm returns a valid set of waypoints
waypoints = ([0,0,0.81],[1.5,1.4,1],[-1.5,2.5,1.5])
env.plotTrajectory(waypoints)

plt.show()


