"""
Para recibir mensajes de un MAVLink stream, usamos recv_match() 
    type: se utiliza para filtrar mensajes, ej: SYSTEM_TIME
    blocking: used for this function blocks the execution or not
    timeout: used for defining maximum blocking time

pymavlink.dialects contains all the MAVLink message dialects
pymavlink.dialects.v20 contains all the MAVLink2 message dialects
pymavlink.dialects.v20.all contains all the MAVLink2 message types and definitions
"""

"""
En MAVLink, los "message dialects" (dialectos de mensajes) se refieren a conjuntos específicos de mensajes 
MAVLink que pueden ser utilizados por diferentes tipos de vehículos, sistemas o componentes. Cada dialecto 
define un subconjunto de mensajes MAVLink y comandos que son relevantes o específicos para un tipo particular de vehículo o aplicación.

MAVLink tiene un conjunto básico de mensajes estándar (llamado el dialecto common) que son utilizados por 
la mayoría de los sistemas MAVLink, pero también permite que diferentes fabricantes, proyectos o tipos de 
vehículos definan su propio dialecto si necesitan mensajes o comandos específicos que no están incluidos en el dialecto común.

Un dialecto de mensajes MAVLink es, por tanto:

    Un archivo de definición que contiene una lista de mensajes MAVLink específicos y, en algunos casos, personalizados.
    Cada dialecto puede extender el dialecto common añadiendo nuevos mensajes y comandos específicos.

Por ejemplo:

    common.xml: Es el dialecto estándar que contiene los mensajes básicos más comunes utilizados en la mayoría 
    de los sistemas MAVLink (como comandos de vuelo, mensajes de telemetría, etc.). Este dialecto es el más ampliamente 
    utilizado y compatible con la mayoría de sistemas y vehículos.

    ardupilotmega.xml: Es un dialecto específico para el proyecto ArduPilot, que extiende el dialecto common con 
    mensajes específicos para las características avanzadas de ArduPilot, como mensajes relacionados con controladores 
    de vuelo y sensores específicos de ArduPilot.

    px4.xml: Es el dialecto específico para PX4, un proyecto de control de vuelo de código abierto. Añade mensajes 
    adicionales que son específicos de PX4 y sus características.

Los dialectos existen para permitir a los fabricantes y desarrolladores:

    Extender el protocolo MAVLink: Aunque MAVLink tiene un conjunto estándar de mensajes, algunos proyectos o plataformas 
    pueden necesitar mensajes adicionales o especializados que no están en el dialecto común.
    Personalizar los mensajes: Un dialecto permite definir mensajes y comandos específicos para una determinada plataforma, 
    sin afectar la compatibilidad con otros sistemas MAVLink.
    Compatibilidad flexible: Los dialectos permiten que diferentes plataformas MAVLink (PX4, ArduPilot, etc.) sigan siendo 
    compatibles con el dialecto common, mientras agregan mensajes adicionales para características avanzadas específicas de cada plataforma.

"""

import time
import pymavlink.mavutil as utility
import pymavlink.dialects.v20.all as dialect

# connect to vehicle
vehicle = utility.mavlink_connection(device="udpin:127.0.0.1:14560")

# wait for a heartbeat
vehicle.wait_heartbeat()

# inform user
print("Connected to system:", vehicle.target_system, ", component:", vehicle.target_component)

# infinite loop
while True:

    # try to receive a message
    try:

        # receive a message
        message = vehicle.recv_match()

        # convert received message to dictionary

        """
        El método to_dict() en Python, aplicado sobre un objeto de mensaje MAVLink (por ejemplo, un mensaje MAVLink que hayas recibido 
        a través de pymavlink), convierte ese mensaje en un diccionario de Python.
        Explicación:

        Cuando recibes un mensaje MAVLink en pymavlink, como un mensaje de telemetría o un comando, el mensaje está encapsulado en una 
        estructura de objeto, donde cada campo del mensaje es un atributo del objeto.

        El método to_dict() convierte los campos de ese mensaje en un diccionario estándar de Python. En este diccionario:

            Las claves son los nombres de los campos del mensaje.
            Los valores son los valores de esos campos.

        Esto es útil cuando deseas acceder a los campos del mensaje de manera programática o quieres manipular los datos en una estructura 
        más familiar como los diccionarios en Python.

        Imagina que has recibido un mensaje MAVLink del tipo ATTITUDE, que contiene información sobre la orientación del vehículo (como 
        los ángulos de roll, pitch, yaw, y las velocidades angulares).

        Si el objeto del mensaje es message, al llamar message.to_dict(), se convertiría en un diccionario como este:
        # Ejemplo de mensaje ATTITUDE convertido a un diccionario
        {
            'time_boot_ms': 123456,  # Tiempo desde el inicio del sistema en milisegundos
            'roll': 0.01,            # Ángulo de roll (balanceo) en radianes
            'pitch': 0.02,           # Ángulo de pitch (cabeceo) en radianes
            'yaw': 1.23,             # Ángulo de yaw (guiñada) en radianes
            'rollspeed': 0.001,      # Velocidad angular alrededor del eje X
            'pitchspeed': 0.002,     # Velocidad angular alrededor del eje Y
            'yawspeed': 0.003        # Velocidad angular alrededor del eje Z
        }

        """        
        
        message = message.to_dict()
        print(message)

    except:
    	print ("no hay mensajes ")
    
    # en caso de que no pongamos un sleep el bucle funcionaria demasiado rapido
    time.sleep(0.010)
