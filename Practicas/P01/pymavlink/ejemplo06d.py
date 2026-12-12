#en este codigo vamos a pedir toda la lista de parametros
#para ver el resultado de este programa es necesario tener mavproxy abierto (non necesita ni consola ni mapa, mavproxy.py --master=127.0.0.1:14550)

#EN ESTE PROGRAMA VAMOS A PEDIR EL VALOR ESPECÍFICO DE UN PARÁMETRO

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

# connect to vehicle
vehicle = utility.mavlink_connection(device="udpin:127.0.0.1:14560")
# inform user
print("Connected to system:", vehicle.target_system, ", component:", vehicle.target_component)


# create parameter request message
#Para pedir un unico parametros
parameter_request_message = dialect.MAVLink_param_request_read_message(
    target_system=vehicle.target_system,
    target_component=vehicle.target_component,
    #id del parametro que queremos pedir
    param_id="SYSID_THISMAV".encode("utf-8"),
    param_index=-1
)



# wait for a heartbeat
vehicle.wait_heartbeat()

# send param request list message to the vehicle
# vehicle.mav.send(parameter_request_list_message)

# send param request message to the vehicle
vehicle.mav.send(parameter_request_message)



# do below always
while True:
    
    # receive parameter value messages
    # No filtramos mensajes, pillamos el valor de cualquier parámetro que publique el vehículo, a continuación veremos como filtrarlo
    message = vehicle.recv_match(type=dialect.MAVLink_param_value_message.msgname, blocking=True)

    # convert message to dictionary
    message = message.to_dict()
    # filtramos lo que mostramos
    
    if message["param_id"] == "SYSID_THISMAV":

        # print the message to the screen
        print(message["param_id"], message["param_value"])

        # break this loop
        break

