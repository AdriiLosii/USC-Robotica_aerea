import numpy as np
from camera import Camera, CameraView

# Parts:
# 0 - Calibration from proyections as reals
# 1 - Calibration from the image
part = 0

vis = False

P = np.array([[1, 1, 5],
              [1, -2, 7],
              [-1.5, -1.5, 6],
              [-1, 1, 7],
              [3, 1, 8],
              [-3, 0, 9]], np.float32)
Ph = np.hstack((P, np.ones((P.shape[0],1))))
c = Camera()

# c.set_pose_from_points(P)

if vis:
    cw = CameraView()
    #cw.show3d(c, P)
    cw.showImage(c, P)


np.set_printoptions(suppress=True)
if part == 0:
    p = c.project(P)
else:
    img = c.snapshot(P)
    # TODO (part = 1)

# TODO (part = 0/1)
# Implement DLT Calibration using the following naming convention
# O: Position of the optical centre of the camera
# R: Rotation matrix of the camera pose
# H: Intrinsic calibration matrix


print('Camera Orig:', c.C) 
print('Calibration Orig:', O)
print('Camera R:\n',c.cRw)
print('Calibration R\n',R)
print('Camera Int:\n', c.H)
print('Calibration Int\n', H)
print('\n\n===============================')
print('Error Summary ')
print('Origin: ', np.linalg.norm(c.C - O))
print('Rotation: ', np.linalg.norm(np.matmul(R.T,c.cRw) - np.eye(3)))
print('Intrinsic: ', np.linalg.norm(H-c.H))
