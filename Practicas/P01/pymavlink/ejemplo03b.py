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
        message = vehicle.recv_match(type="SYSTEM_TIME")

        # convert received message to dictionary

        
        message = message.to_dict()
        print (message)

    except:
    	print ("no hay mensajes ")
        #pass
         
    # en caso de que no pongamos un sleep el bucle funcionaria demasiado rapido
    time.sleep(0.010)
