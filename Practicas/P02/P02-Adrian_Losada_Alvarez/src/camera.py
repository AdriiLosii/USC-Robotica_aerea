import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

# Rotation matrix around the x-axis
def Rx(a):
    return np.array([[1, 0, 0],
                     [0, np.cos(a), -np.sin(a)],
                     [0,np.sin(a),np.cos(a)]], np.float32)

# Rotation matrix around the y-axis
def Ry(a):
    return np.array([[np.cos(a), 0, np.sin(a)],
                     [0, 1, 0],
                     [-np.sin(a), 0, np.cos(a)]], np.float32)

# Rotation matrix around the z-axis
def Rz(a):
    return np.array([[np.cos(a), -np.sin(a), 0],
                     [np.sin(a), np.cos(a), 0],
                     [0, 0, 1]], np.float32)

class Camera:
    def __init__(self, resolution = [1920, 1080]):
        #===============================================
        # Intrinsic parameters of the camera
        # Camera Field of View (diagonal)
        self.fov = np.pi * 65 / 180
        # Camera resolution
        self.resolution = np.array(resolution, int)
        # self.resolution = np.array([960, 540], int)
        # Camera aspect ratio
        self.aspect_ratio = np.array([16, 9], int)
        # Focal distance (m) of the camera
        self.focal = 0.035
        # Length of the diagonal of the sensing array
        diag = 2 * self.focal * np.tan(self.fov / 2)
        
        alpha = np.arctan(np.float32(self.aspect_ratio[1])
                          / np.float32(self.aspect_ratio[0]))
        # Size of the sensing array
        x_sz = diag * np.cos(alpha)
        y_sz = diag * np.sin(alpha)
        
        # FoV for each direction x/y
        self.FoV = np.array([0, 0],np.float32)
        self.FoV[0] = 2 * np.arctan(x_sz / (2 * self.focal))
        self.FoV[1] = 2 * np.arctan(y_sz / (2 * self.focal))

        # Pixel size on x and y
        pxl_sz_x = x_sz / np.float32(self.resolution[0])
        pxl_sz_y = y_sz / np.float32(self.resolution[1])
        # K matrix with the inverse of the pixel size
        self.k = np.array([1/pxl_sz_x, 1/pxl_sz_y], np.float32)
        # Skew of the axis o
        self.skew = 0.01
        # Centre of the image in pixels
        self.center = np.array(self.resolution, np.float32) / 2 \
                      + np.array([1.8, -1.2], np.float32)

        # Store the matrix with the intrinsic parameters
        h11 = self.focal * self.k[0]
        h12 = self.focal * self.k[0] * self.skew
        h13 = self.center[0]
        h22 = self.focal * self.k[1]
        h23 = self.center[1]
        self.H = np.array([[h11, h12, h13], [0, h22, h23], [0, 0, 1]], np.float32)
        
        #===============================================
        # Extrinsic parameters of the camera
        self.cRw = np.array([[1,0,0],[0,1,0],[0,0,1]],np.float32)
        self.C = np.array([0,0,0],np.float32)

        # Store the matrix with the extrinsic parameters
        self.T = np.hstack((self.cRw, np.array([-np.matmul(self.cRw,self.C)]).T))
        
        # 4Debug
        self.debug = False
        if self.debug:
            print('Camera params:')
            print('  FoV: ',self.fov * 180 /np.pi)
            print('  Resolution: ', self.resolution)
            print('  Aspect Ratio: ', self.aspect_ratio)
            print('  Focal (mm): ', self.focal * 1000)
            print('  Diag size: ', diag)
            print('  Size sensing array: ', x_sz, y_sz)
            print('  Pix per meter: ', pxl_sz_x, pxl_sz_y)
            print('  Kx/Ky', self.k)



    # Project points in the world reference system onto the image plane
    def project(self, P):
        # Convert points to the camera reference system
        Phom = np.hstack((P, np.ones((P.shape[0],1))))
        # Points in the camera reference frame
        Pcam = np.matmul(self.T, Phom.T).T
        if self.debug:
            print('====== Project points into the camera plane')
            print('-- 1. Transform points to the camera reference frame')
            print('Original points:\n', P)
            print('Homogeneous transformation matrix:\n', T)
            print('Points in the camera reference frame\n', Pcam)

        # Purge points behind the camera
        for ii in range(Pcam.shape[0]):
            if Pcam[ii, 2] < 0:
                np.delete(Pcam, ii, 0)
        
        # Project the points into the image plane
        Uhom = np.matmul(self.H, Pcam.T).T
        U = Uhom[:,0:2] / Uhom[:,2:]
        if self.debug:
            print('-- 2. Project points into the camera plane')
            print('Projection matrix:\n', H)
            print('Projected points in homogeneous coordinates:\n', Uhom)
            print('Projected points in the image plane:\n', U)
        
        return U

    def projection_matrix(self):
        return np.matmul(self.H, self.T)
        
    # Takes a picture of the points                
    def snapshot(self, P, sz=[1,1]):
        U = self.project(P)
        img = 255 * np.ones((self.resolution[1], self.resolution[0]), np.ubyte)
        for ii in range(P.shape[0]):
            row = int(U[ii, 1])
            col = int(U[ii, 0])
            if row >= 0 and col >= 0 and row < self.resolution[1] and \
               col < self.resolution[0]:
                img[row,col] = ii
                for jj in range(row-int(sz[0]/2),row+int(sz[0]/2)):
                    for kk in range(col-int(sz[1]/2),col+int(sz[1]/2)):
                        if jj >= 0 and kk >= 0 and jj < self.resolution[1] and \
                           kk < self.resolution[0]:
                            img[jj, kk] = ii
        return img

    def set_pose(self, P, R):
        self.C = P
        self.cRw = R
        # Store the matrix with the extrinsic parameters
        self.T = np.hstack((self.cRw, np.array([-np.matmul(self.cRw,self.C)]).T))        
            
    # This function sets the pose of the camera given an array of
    # points in such a way that all points should be visible and the
    # camera x and y axis are aligned with the directions of maximum
    # and second maximum spread of the point cloud.
    def set_pose_from_points(self, P):
        CoM = np.mean(P, 0)
        Sigma = np.cov(P.T)
        U, D, V = np.linalg.svd(Sigma)
        Pcen = P - np.tile(CoM, (P.shape[0],1))
        Prot = np.matmul(U,Pcen.T).T
        Prange = Prot.max(0) - Prot.min(0)
        dist = np.divide(1.1 * Prange[0:2] / 2, np.tan(self.FoV / 2))
        self.cRw = V.T
        self.C = CoM - (dist.max() + 0.5 * Prange[2]) * V[:,2]
        # Store the matrix with the extrinsic parameters
        self.T = np.hstack((self.cRw, np.array([-np.matmul(self.cRw,self.C)]).T))
        
# Visualization class
class CameraView:
    def __init__(self):
        pass

    def show3d(self, cam, P):
        fig = plt.figure()
        ax = fig.gca(projection='3d')
        ax.scatter(P[:,0], P[:,1], P[:,2], c='k', marker='o')
        ax.scatter(cam.C[0], cam.C[1], cam.C[2], c='k', marker='.')
        ax.set_xlabel('x')
        ax.set_ylabel('y')
        ax.set_zlabel('z')
        # Scale the size of the axis of the camera reference frame
        x_lim = ax.get_xlim3d()
        y_lim = ax.get_ylim3d()
        z_lim = ax.get_zlim3d()
        x_rng = abs(x_lim[1] - x_lim[0])
        y_rng = abs(y_lim[1] - y_lim[0])
        z_rng = abs(z_lim[1] - z_lim[0])

        rng = np.array([x_rng, y_rng, z_rng], np.float32)
        c = ['r', 'g', 'b']
        for ii in range(3):
            E = cam.C + 0.5 * rng * cam.cRw[ii,:] / max(rng)
            ax.plot3D([cam.C[0], E[0]], [cam.C[1], E[1]], [cam.C[2], E[2]], c=c[ii])
        plt.show()
        

    def show_image(self, cam, P):
        sz = int(0.025 * min(cam.resolution))
        if sz == 0:
            sz = 1
        plt.imshow(cam.snapshot(P, sz=[sz,sz]))
        plt.show()

