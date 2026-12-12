import numpy as np
import matplotlib.pyplot as plt

# Cargar los datos desde el archivo
data = np.loadtxt('./simulation.dat')

# Extraer las columnas de interés
ticks = data[:, 0]   # Tiempo de simulación
x_values = data[:, 1]   # Valores de X
y_values = data[:, 2]   # Valores de Y
z_values = data[:, 3]   # Valores de Z
R_values = data[:, 4]   # Valores de Roll
P_values = data[:, 5]   # Valores de Pitch
Y_values = data[:, 6]   # Valores de Yaw

# Parámetros del sistema
refPitch = -0.1  # Referencia para Pitch
refRoll = -0.1  # Referencia para Roll
tolerance = 0.02  # 2% de tolerancia

# Calcular tolerancia para Pitch y Roll
pitch_lower = refPitch - tolerance * abs(refPitch)
pitch_upper = refPitch + tolerance * abs(refPitch)
roll_lower = refRoll - tolerance * abs(refRoll)
roll_upper = refRoll + tolerance * abs(refRoll)

# Calcular tiempos de respuesta para Pitch y Roll
response_time_pitch = None
response_time_roll = None

for i in range(len(P_values)):
    if response_time_pitch is None and pitch_lower <= P_values[i] <= pitch_upper:
        if np.all((P_values[i:] >= pitch_lower) & (P_values[i:] <= pitch_upper)):
            response_time_pitch = ticks[i]

    if response_time_roll is None and roll_lower <= R_values[i] <= roll_upper:
        if np.all((R_values[i:] >= roll_lower) & (R_values[i:] <= roll_upper)):
            response_time_roll = ticks[i]

# Salida de tiempos de respuesta
if response_time_pitch is not None:
    print(f"Tiempo de respuesta para Pitch (refPitch = {refPitch}): {response_time_pitch} segundos.")
else:
    print(f"El sistema no se estabilizó con refPitch = {refPitch}.")

if response_time_roll is not None:
    print(f"Tiempo de respuesta para Roll (refRoll = {refRoll}): {response_time_roll} segundos.")
else:
    print(f"El sistema no se estabilizó con refRoll = {refRoll}.")

# Crear las gráficas
plt.figure(figsize=(14, 10))

# Gráfica para Pitch (arriba izquierda)
plt.subplot(2, 2, 1)
plt.plot(ticks, P_values, linestyle='-', color='b', label='Pitch [rad]')
# plt.axhline(y=refPitch, linestyle='--', color='r', label=f'Referencia ({refPitch})')
if response_time_pitch is not None:
    plt.axvline(x=response_time_pitch, linestyle='--', color='g', label=f'Tiempo de respuesta: {response_time_pitch:.2f} s')
plt.xlabel("Tiempo [s]")
plt.ylabel("Pitch [rad]")
plt.title("Evolución del Pitch")
plt.legend()
plt.grid(True)

# Gráfica para Roll (arriba derecha)
plt.subplot(2, 2, 2)
plt.plot(ticks, R_values, linestyle='-', color='m', label='Roll [rad]')
# plt.axhline(y=refRoll, linestyle='--', color='r', label=f'Referencia ({refRoll})')
if response_time_roll is not None:
    plt.axvline(x=response_time_roll, linestyle='--', color='g', label=f'Tiempo de respuesta: {response_time_roll:.2f} s')
plt.xlabel("Tiempo [s]")
plt.ylabel("Roll [rad]")
plt.title("Evolución del Roll")
plt.legend()
plt.grid(True)

# Gráfica para posición X (abajo izquierda)
plt.subplot(2, 2, 3)
plt.plot(ticks, x_values, linestyle='-', color='orange', label='Posición X [m]')
plt.axhline(y=0, linestyle='--', color='gray', label='Referencia (0 m)')
plt.xlabel("Tiempo [s]")
plt.ylabel("Posición X [m]")
plt.title("Evolución de la posición X del dron en el entorno")
plt.legend()
plt.grid(True)

# Gráfica para posición Y (abajo derecha)
plt.subplot(2, 2, 4)
plt.plot(ticks, y_values, linestyle='-', color='g', label='Posición Y [m]')
plt.axhline(y=0, linestyle='--', color='gray', label='Referencia (0 m)')
plt.xlabel("Tiempo [s]")
plt.ylabel("Posición Y [m]")
plt.title("Evolución de la posición Y del dron en el entorno")
plt.legend()
plt.grid(True)

# Mostrar las gráficas
plt.tight_layout()
plt.show()
