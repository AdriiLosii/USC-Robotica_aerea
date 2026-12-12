"""
    Source: https://mavlink.io/en/messages/common.html#SYS_STATUS
            https://mavlink.io/en/messages/common.html#HEARTBEAT
            https://mavlink.io/en/messages/common.html#MAV_CMD_COMPONENT_ARM_DISARM
            https://mavlink.io/en/messages/common.html#COMMAND_ACK

    onboard_control_sensors_health of SYS_STATUS message contains pre-arm status bit as MAV_SYS_STATUS_PREARM_CHECK
    base_mode of HEARTBEAT message contain armed status bit as MAV_MODE_FLAG_SAFETY_ARMED
    MAV_CMD_COMPONENT_ARM_DISARM can be sent with COMMAND_LONG to arm the vehicle
    If COMMAND_ACK has MAV_CMD_COMPONENT_ARM_DISARM in command and MAV_RESULT_ACCEPTED in result, armed or disarmed
    
    
    #Recordemos lo visto hasta ahora:
    Para recibir un mensaje de un MAVLink stream, usamos recv_match
    
    Para enviar un mensje usamos, mav.send(), ahora bien, hay tres formas de enviar comandos al vehículo:
    
    COMMAND_LONG (MAV_CMD_ * command_message)
    COMMAND_INT (MAV_CMD_ * command_message)
    CUSTOM (Like SET_POSITION_TARGET_LOCAL_NED, SET_POSITION_TARGET_GLOBAL_INT,...)
    
    lanzamos el proxy
    mavproxy.py --master=127.0.0.1:14550
    
"""

import time
import pymavlink.mavutil as utility
import pymavlink.dialects.v20.all as dialect

# arm disarm definitions
VEHICLE_ARM = 1
VEHICLE_DISARM = 0

# connect to vehicle
vehicle = utility.mavlink_connection(device="udpin:127.0.0.1:14560")

# vehicle arm message
vehicle_arm_message = dialect.MAVLink_command_long_message(
    target_system=vehicle.target_system,
    target_component=vehicle.target_component,
    command=dialect.MAV_CMD_COMPONENT_ARM_DISARM,
    confirmation=0,
    param1=VEHICLE_ARM, #este parametetro tiene que valer 1 para el armado y 0 para el desarmado
    param2=0,
    param3=0,
    param4=0,
    param5=0,
    param6=0,
    param7=0
)

# vehicle disarm message
vehicle_disarm_message = dialect.MAVLink_command_long_message(
    target_system=vehicle.target_system,
    target_component=vehicle.target_component,
    command=dialect.MAV_CMD_COMPONENT_ARM_DISARM,
    confirmation=0,
    param1=VEHICLE_DISARM,
    param2=0,
    param3=0,
    param4=0,
    param5=0,
    param6=0,
    param7=0
)

# wait for a heartbeat
vehicle.wait_heartbeat()

# inform user
print("Connected to system:", vehicle.target_system, ", component:", vehicle.target_component)

#enviamos los mensajes sin comprobar si el vehiculo es armable, o si ya esta armado o desarmado....


# check the pre-arm
while True:
	# send arm message
	vehicle.mav.send(vehicle_arm_message)

 	# wait some time
 	#espero 10 segundos...
	time.sleep(10)

	# disarm the vehicle
	print("Vehicle is disarming...")

	# send disarm message
	vehicle.mav.send(vehicle_disarm_message)
   
