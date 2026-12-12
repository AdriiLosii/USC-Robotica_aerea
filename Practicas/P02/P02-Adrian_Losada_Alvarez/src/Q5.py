import numpy as np
from camera import Camera, CameraView

# Parts:
# 0 - Calibration from proyections as reals
# 1 - Calibration from the image
part = 1

resolutions_list =  [[640, 360],
                    [1280, 720],
                    [1920, 1080],
                    [3200, 1800]]

for resolution in resolutions_list:
    P = np.array([[1, 1, 5],
                [1, -2, 7],
                [-1.5, -1.5, 6],
                [-1, 1, 7],
                [3, 1, 8],
                [-3, 0, 9]], np.float32)
    Ph = np.hstack((P, np.ones((P.shape[0],1))))
    c = Camera(resolution)

    # Comenta/Descomenta
    c.set_pose_from_points(P)

    np.set_printoptions(suppress=True)

    img = c.snapshot(P)

    # Extraer las coordenadas de los pixeles donde los puntos estan proyectados
    p = []
    for point_index in range(P.shape[0]):
        # Encontrar la localizacion de los pixeles en la imagen
        row, col = np.where(img == point_index)
        if len(row) > 0 and len(col) > 0:
            p.append([col[0], row[0]])  # Agregar las coordenadas del pixel (x, y)
    p = np.array(p)

    # Construir la matriz M
    M = []
    for i in range(P.shape[0]):
        Xi = Ph[i]
        ui = p[i, 0]
        vi = p[i, 1]
        M.append(np.hstack([-Xi, np.zeros(4), ui * Xi]))
        M.append(np.hstack([np.zeros(4), -Xi, vi * Xi]))
    M = np.array(M)

    # Resolver M aplicando descomposicion en valores singulares (SVD)
    U, D, Vt = np.linalg.svd(M)

    # Obtenemos la última columna de la matriz Vt para obtener la matriz P en forma 12x1
    P_vec = Vt[-1, :]

    # Reorganizar P para que tenga forma de matriz 3x4
    P_mat = P_vec.reshape(3, 4)

    # Obtenemos la matriz de calibracion intrinseca K y los parametros extrinsecos de la camara R y C aplicando descomposicion QR
    P3 = P_mat[:, :3]
    P3_inv = np.linalg.inv(P3)

    # Descomposición QR de la inversa de P3
    R_inv, K_inv = np.linalg.qr(P3_inv)

    # Ajustar signos para que R y K tengan valores positivos en la diagonal
    R = R_inv.T
    K = np.linalg.inv(K_inv)

    # Normalizar K para que K[2, 2] = 1
    if K[2, 2] != 0:
        K /= K[2, 2]
    else:
        print("Warning: el valor K[2,2] es cero, no se puede normalizar correctamente.")

    # Si la distancia focal nos da una distancia negativa (lo cual no es posible),
    # debemos cambiar el signo de dicha COLUMNA de la matriz Intrínseca, pero a su vez debemos
    # compensar el cambio de signo cambiando de signo a la FILA de la matriz de rotación correspondiente

    # Verificación y ajuste de la columna 0 de K
    if K[0, 0] < 0:  # Si la distancia focal en píxeles en dirección horizontal es negativa
        K[:, 0] *= -1  # Cambiar signo de la columna 0 de K
        R[0, :] *= -1  # Cambiar signo de la fila 0 de R para compensar

    # Verificación y ajuste de la columna 1 de K
    if K[1, 1] < 0:  # Si la distancia focal en píxeles en dirección vertical es negativa
        K[:, 1] *= -1  # Cambiar signo de la columna 1 de K
        R[1, :] *= -1  # Cambiar signo de la fila 1 de R para compensar

    # Centro óptico de la camara
    O = -np.matmul(np.linalg.inv(P3), P_mat[:, 3])

    # Comparamos con los parametros originales de la camara
    print('\n\n===============================')
    print('Resolution:',resolution)
    print('Error Summary ')
    print('Origin:', np.linalg.norm(c.C - O))
    print('Rotation:', np.linalg.norm(np.matmul(R.T, c.cRw) - np.eye(3)))
    print('Intrinsic:', np.linalg.norm(K - c.H))