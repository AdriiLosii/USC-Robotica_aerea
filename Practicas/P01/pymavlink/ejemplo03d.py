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
        #EN ESTE CASO DEBEMOS ENTENDER EL SIGNIFICAO DE BLOCKING, A CONTINUACION PONDREMOS UN TIMEOUT DE 10MS, POR LO QUE DESBLOQUEA PASADO ESE TIEMPO
        message = vehicle.recv_match(type="SYSTEM_TIME",blocking=True,timeout=0.010)

        # convert received message to dictionary

        
        message = message.to_dict()
        print (message)

    except:
    	print ("no hay mensajes ")
        #pass
         
    # en caso de que no pongamos un sleep el bucle funcionaria demasiado rapido
    time.sleep(0.010)
