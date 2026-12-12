
#Lanza el vehiculo y conectate a el usando MAVProxy
#Al conectarse aparecen unas lineas indicativas del veicho
#AP: ArduCopter V4.6.0-dev (a014bcb5)
#AP: 9e842174b29b4104915261fa5040b543
#AP: Frame: QUAD/PLUS
#esas lineas se denominan banners y es necesario un comando especifico para conseguirlas (leerlas)
# https://mavlink.io/en/messages/ardupilotmega.html#MAV_CMD_DO_SEND_BANNER
#se puede envar un comando (long message) al vehiculo

import time
import pymavlink.mavutil as utility
import pymavlink.dialects.v20.all as dialect

#
# se puede enviar command long, command int, or custom commands

# connect to vehicle
vehicle = utility.mavlink_connection(device="udpin:127.0.0.1:14560")

# wait for a heartbeat
vehicle.wait_heartbeat()

# inform user
print("Connected to system:", vehicle.target_system, ", component:", vehicle.target_component)

# Se construye el mensaje de comando (command long)
message = dialect.MAVLink_command_long_message(target_system=vehicle.target_system,
                                               target_component=vehicle.target_component,
                                               command=dialect.MAV_CMD_DO_SEND_BANNER,
                                               confirmation=0,
                                               #por definicion hay 7 parametros, pero este comando no los necesita y por eso se ponen a cero.
                                               param1=0,
                                               param2=0,
                                               param3=0,
                                               param4=0,
                                               param5=0,
                                               param6=0,
                                               param7=0)


#enviamos el comando al vehiculo

vehicle.mav.send(message)

#Si ahora lanzamos este programa veremos que en la ventana de MAVProxy pone lo siguiente:
#Got COMMAND_ACK: DO_SEND_BANNER: ACCEPTED
#AP: ArduCopter V4.6.0-dev (a014bcb5)
#AP: 9e842174b29b4104915261fa5040b543
#AP: Frame: QUAD/PLUS


#Ahora podemos conseguir esos mismos mensajes desde nuestro programa...
#usamos lo que vimos en ejemplos anteriores

#https://mavlink.io/en/messages/common.html#STATUSTEXT
while True:

    # receive a message
    #Ahora tambien voy a quedarme con la parte del mensaje que recibo del vehiculo y que me indica si ha recibido la petición de información y si la acepta o no
    #puedo especificar en type una lista de mensajes que quiero, me coge todos los mensajes que especifico en la lista
    message = vehicle.recv_match(type=[dialect.MAVLink_statustext_message.msgname,
                                       dialect.MAVLink_command_ack_message.msgname], blocking=True)

    # convert message to dictionary
    message = message.to_dict()

    # show the message
    print(message)


