#Vamos a ver como solicitar un flujo de mensajes
# Se trata de mensajes que se enviarán de forma periódica
# se define el periodo con el cual se enviará este mensaje
# escogemos EXTENDED_SYS_STATE que contiene la información de aterriza del vehículo
# Podemos observar si el vehículo está en el suelo, despegando, o en aire...
# Nos conectamos al vehículo usando MAVProxy (mavproxy.py --master=127.0.0.1:14550)
# En MAVProxy tenemos quen poner watch EXTENDED_SYS_STATE (ya sabes lo que significa este comando de la práctica anterior)





"""
    EXTENDED_SYS_STATE message contains landed state of the vehicle
    This message does not send by default
    It can be requested as a stream
    Stream request can be done by sending the command as COMMAND_LONG

    https://mavlink.io/en/messages/common.html#COMMAND_LONG
    https://mavlink.io/en/messages/common.html#MAV_CMD_SET_MESSAGE_INTERVAL
    https://mavlink.io/en/messages/common.html#EXTENDED_SYS_STATE
    https://mavlink.io/en/messages/common.html#MAV_LANDED_STATE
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

# create set message interval command
set_message_interval_command = dialect.MAVLink_command_long_message(target_system=vehicle.target_system,
                                                                    target_component=vehicle.target_component,
                                                                    #el parametro command es de hecho un entero, en concreto en este ejemplo el 511
                                                                    command=dialect.MAV_CMD_SET_MESSAGE_INTERVAL,
                                                                    confirmation=0,
                                                                    #el parametro 1 en este caso representa el message ID (es un entero 255)
                                                                    param1=dialect.MAVLINK_MSG_ID_EXTENDED_SYS_STATE,
                                                                    #delay en forma de microsegundos, en consecuencia estoy pidiendo la ifnoermación cada segundo
                                                                    param2=1e6,
                                                                    param3=0,
                                                                    param4=0,
                                                                    param5=0,
                                                                    param6=0,
                                                                    param7=0)
                                                                    
#enviamos ahora este mensaje al vehiculo (ejemplos anteriores)

vehicle.mav.send(set_message_interval_command)

#AHORA QUIERO COGER LOS MENSAJES DESDE ESTE PROGRAMA
#bucle infinito (por el momento ...)
while True:
    # catch EXTENDED_SYS_STATE message
    message = vehicle.recv_match(type=dialect.MAVLink_extended_sys_state_message.msgname,
                                 blocking=True)

    # convert the received message to dictionary
    # Despegando landed_state=3
    # terminó de despegar state=2
    
    message = message.to_dict()
    print (message)
   
   
   
   
