"""
    Para recibir mensajes de un MAVLink stream, usamos recv_match() 
        type: se utiliza para filtrar mensajes, ej: SYSTEM_TIME
        blocking: used for this function blocks the execution or not
        timeout: used for defining maximum blocking time

    pymavlink.dialects contains all the MAVLink message dialects
    pymavlink.dialects.v20 contains all the MAVLink2 message dialects
    pymavlink.dialects.v20.all contains all the MAVLink2 message types and definitions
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
        """
        El argumento type=dialect.MAVLink_system_time_message.name utilizado en el contexto de la función recv_match 
        en pymavlink se refiere al tipo de mensaje MAVLink que esperas recibir en formato de cadena, y específicamente busca mensajes de ese tipo.
        En este caso, MAVLink_system_time_message es el tipo de mensaje que lleva información sobre el tiempo del sistema.
        El dialecto contiene las definiciones de mensajes específicos que MAVLink puede enviar/recibir, y MAVLink_system_time_message es uno de esos mensajes.
        El atributo .name de una clase de mensaje devuelve el nombre del tipo de mensaje en forma de cadena. Por ejemplo, en este caso, devolvería algo como "SYSTEM_TIME".
        Devuelve el tiempo Unix en microsegundos, time_boot_ms, o lo que es lo mismo tiempo pasado en milisegundos desde el boot del vehiculo
        """

        message = vehicle.recv_match(type=dialect.MAVLink_system_time_message.msgname, blocking=True)

        # convert received message to dictionary
        message = message.to_dict()

        # for each field name in field names of this message
        for field_name in dialect.MAVLink_system_time_message.fieldnames:

            # if the field is system boot time in milliseconds
            if field_name == "time_boot_ms":
                # print field name and contained field value
                print(field_name, message[field_name])

    # exit on Ctrl+C
    except KeyboardInterrupt:
        print("User interrupt received, exiting.")
        exit(0)

    # bare except to catch all the exceptions
    except Exception as e:

        # print error message
        print(f"Error occurred: {e}")

    # tiny sleep to cool down the terminal
    # en caso de que no pongamos un sleep el bucle funcionaria demasiado rapido
    time.sleep(0.010)
