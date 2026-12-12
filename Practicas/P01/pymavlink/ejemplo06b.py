#en este codigo vamos a pedir toda la lista de parametros
#para ver el resultado de este programa es necesario tener mavproxy abierto (non necesita ni consola ni mapa, mavproxy.py --master=127.0.0.1:14550)
#al ejecutar este codigo se ve como recibe comandos y dice que los guarda en archivo. En un segundo programa, vamos a leer algún parámetro desde nuestro programa.

"""
    Source: https://mavlink.io/en/messages/common.html#PARAM_REQUEST_LIST
    
    	    #PARAM_REQUEST_LIST nos permite obtener todos los onboard parameters	
    
            https://mavlink.io/en/messages/common.html#PARAM_REQUEST_READ
            
            #PARAM_REQUEST_READ, nos permite obtener un parametro especifico en el vehiculo
            
            https://mavlink.io/en/messages/common.html#PARAM_VALUE
            https://mavlink.io/en/messages/common.html#PARAM_SET

    PARAM_REQUEST_LIST: Get all the on-board parameters, vehicle will emit PARAM_VALUE messages back
    PARAM_REQUEST_READ: Request a value of specific parameter
    PARAM_VALUE: Contains a parameter value, only sent when requested or a parameter change
    PARAM_SET: Used to set a specific parameter value
"""

import pymavlink.mavutil as utility
import pymavlink.dialects.v20.all as dialect

# introduce system id parameter name
SYSID_THISMAV = "SYSID_THISMAV"

# connect to vehicle
vehicle = utility.mavlink_connection(device="udpin:127.0.0.1:14560")
# inform user
print("Connected to system:", vehicle.target_system, ", component:", vehicle.target_component)


# create parameter request list message
parameter_request_list_message = dialect.MAVLink_param_request_list_message(
    target_system=vehicle.target_system,
    target_component=vehicle.target_component
)


# wait for a heartbeat
vehicle.wait_heartbeat()

# send param request list message to the vehicle
# vehicle.mav.send(parameter_request_list_message)

# send param request message to the vehicle
vehicle.mav.send(parameter_request_list_message)



# do below always
while True:
    
    # receive parameter value messages
    message = vehicle.recv_match(type=dialect.MAVLink_param_value_message.msgname, blocking=True)

    # convert message to dictionary
    message = message.to_dict()
    #Va a mostrar el valor de todos los parametros
    print (message)

