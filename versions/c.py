import numpy as np
import matplotlib.pyplot as plt
import math
import time

fig = plt.figure()
ax = plt.axes(projection='3d')


rims = [
    [4.22, 0, 3.05, 0.4572], # x, y, z, r
    [5.41, 0, 3.05, 0.4572] # x, y, z, r
]

ax.scatter(0, 0, 2, color='red', s=10)

for rim in rims:
    ax.plot3D(
        np.array([rim[0] + rim[3]*math.cos(theta) for theta in np.linspace(0, 2*math.pi, 50)]),
        np.array([rim[1] + rim[3]*math.sin(theta) for theta in np.linspace(0, 2*math.pi, 50)]),
        np.full(50, rim[2])
)
    
ax.set_xlim(0, 7)
ax.set_ylim(-3.5, 3.5)
ax.set_zlim(0, 7)
    
plt.show()