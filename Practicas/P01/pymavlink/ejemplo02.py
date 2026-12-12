import pymavlink.mavutil

vehicle=pymavlink.mavutil.mavlink_connection(device="udpin:127.0.0.1:14560")

#esta funcion es bloqueante...
vehicle.wait_heartbeat()
#podriamos usar un timeout
#vehicle.wait_heartbeat(timeout=5)

print ("connected to the vehicle")
print ("target system ",vehicle.target_system,"target_component ",vehicle.target_component)

#vehicle.target_system,        # ID del dron al que te diriges
#vehicle.target_component,     # ID del componente (controlador de vuelo)

# En MAVLink, los campos target_system y target_component se usan para identificar y dirigir los mensajes MAVLink 
# a un sistema y componente específico dentro de una red de sistemas o vehículos MAVLink.

# Un sistema podría ser, por ejemplo:
#   -Un dron
#   -Un avión no tripulado
#   -Una estación de control terrestre (GCS)

# el componente específico dentro del sistema al que se dirige el mensaje MAVLink. Un sistema puede tener varios componentes, como:
#   -El controlador de vuelo
#   -El GPS
#   -Un sensor específico
#   -La cámara

# si no se pudiese conectar al vehiculo veriamos el target_system como cero
# Prueba lo siguiente:
#abre MAVproxy en el puerto 14550
#param set SYSID_THISMAV 26
#param show SYSID_THISMAV
#reboot
#vuelve a lanzar este programa ejemplo2.py