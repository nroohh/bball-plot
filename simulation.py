# SIMULATING THE PROBABILITY

import numpy as np
import matplotlib.pyplot as plt
import math
import time

fig = plt.figure()
ax = plt.axes(projection='3d')
h = 2
rims = [
    [4.191, 0, 3.048, 0.457], # x, y, z, r
    [5.410, 0, 3.048, 0.457] # x, y, z, r
]
point = [] # point in theta, phi, v space
points = []

class Path:
    def __init__(self, iv, ip):
        self.iv = np.array(iv) # initial velocity
        self.ip = np.array(ip) # initial position (x, y, z, t)
        self.ep = np.array([0, 0, 0, 0]) # end position
        self.r = 0.119 # radius of the ball: m
        self.a = -9.81 # acceleration
        self.norm = None # normal vector
        self.visible = False
        self.stack = []
        self.gtime = 0
        self.limit = 0

    def collision(self, p): # p(x, y, z, t)
        global rims
        boolean = False

        for rim in rims:
            theta = math.atan2((p[1] - rim[1]), (p[0] - rim[0]))
            n = [
                p[0] - (rim[3]*math.cos(theta) + rim[0]),
                p[1] - (rim[3]*math.sin(theta) + rim[1]),
                p[2] - rim[2]
            ]

            if (p[3] > self.limit):
                boolean = True

            if (np.linalg.norm(n) <= self.r):
                if (np.all(self.norm == 0)):
                    self.norm = n
                boolean = True
            

        return boolean
    

    def funct(self, start, end, subdivide):
        delta = (end - start) / subdivide
        self.norm = np.array([0, 0, 0])

        def compute(array, start, delta):
            result = []
            for i in array:
                rt =  ((start + delta * i) - self.gtime) # relative time
                result.append([
                    self.ip[0] + self.iv[0] * rt,
                    self.ip[1] + self.iv[1] * rt,
                    self.ip[2] + self.iv[2] * rt + 0.5 * self.a * rt**2,
                    (start + delta * i) # global time
                ])
            return np.array(result)
            
        stack = compute(np.arange(0, subdivide), start, delta)
        collisions = [self.collision(pos) for pos in stack]
        

        if (np.any(collisions)):
            i = collisions.index(True)
            if delta < 0.0000000000001: # accuracy
                end = (start + delta * (i + 1))
                stack = compute(np.arange(0, subdivide), self.ip[3], ((end - self.ip[3]) / subdivide))
                self.ep = stack[-1]
                return stack
            else:
                return self.funct((start + delta * (i-1)), (start + delta * (i+1)), subdivide)
            
        else: 
            return stack
            
    def plot(self, start, end, subdivide):
        def hoop(pos): # need to limit shooting below the rim
            for rim in rims:
                if (np.linalg.norm([pos[0] - rim[0], pos[1] - rim[1]]) < rim[3] - self.r) and ((rim[2] - self.r) < pos[2] < rim[2]):
                    return True
        stack = self.funct(start, end, subdivide)
        
        hoops = [hoop(pos) for pos in stack]
        

        if (np.any(hoops)):
            self.visible = True
        
        return stack
    
    def calc(self, limit, damping, subdivide):
        self.limit = limit
        stack = []
        i = 0
        while (self.gtime <= self.limit) and (i < 5):
            data = self.plot(self.gtime, limit + 1, subdivide)
            v = np.array([self.iv[0], self.iv[1], -math.sqrt((2*self.a*(self.ep[2] - self.ip[2]) + self.iv[2]**2))]) # all collisions happen at negative z velocities
            n = (self.norm/(np.linalg.norm(self.norm) + 0.00000000000000000001)) # implementing logistics function
            a = abs(np.dot(v,n))
            self.iv = (v + 2 * a * n) * damping # damping
            self.ip = self.ep
            stack.extend(data)
            self.gtime = self.ep[3]
            i += 1

        if self.visible == True:
            points.append(point)
            stack = np.array(stack)
            ax.plot3D(stack[:, 0], stack[:, 1], stack[:, 2])




# number of intervals

dtheta = 51
dphi = 11
dv = 71

iteration = 0
for v in np.linspace(0, 21, dv, endpoint=True):
    pt = time.time() # previous time
    for theta in np.linspace(0, 1.5, dtheta, endpoint=True):
        for phi in np.linspace(-0.15, 0.15, dphi, endpoint=True):
            
            point = [float(theta), float(phi), float(v)]
            x, y, z = [
                        v*math.cos(theta)*math.cos(phi),
                        v*math.cos(theta)*math.sin(phi),
                        v*math.sin(theta)
                    ]
            
            path = Path([x, y, z], [0, 0, h, 0])
            path.calc(5, 0.5, 1000)
            points.append(point)
    iteration += 1
    dt = time.time() - pt
    print(f"Estimated Time Remaining: {round(dt * (dv - iteration), 3)}s", end='\r', flush=True)
print("Complete")


# TEST
'''
v = 8.3557
theta = math.pi/3+0.05
phi = 0
x, y, z = [
    v*math.cos(theta)*math.cos(phi),
    v*math.cos(theta)*math.sin(phi),
    v*math.sin(theta)
]

path = Path([x, y, z], [0, 0, h, 0])
path.calc(5, 0.5, 1000)
'''


for rim in rims:
    ax.plot3D(
        np.array([rim[0] + rim[3]*math.cos(theta) for theta in np.linspace(0, 2*math.pi, 50)]),
        np.array([rim[1] + rim[3]*math.sin(theta) for theta in np.linspace(0, 2*math.pi, 50)]),
        np.full(50, rim[2])
)

f = open('data.txt', 'w')
text = ''
for element in points:
    text += f'{element}\n,'
f.write(text)
f.close()

ax.set_xlim(0, 10)
ax.set_ylim(-5, 5)
ax.set_zlim(0, 10)

plt.show()

print(text)