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

OPCION=1 #se puede probar opcion 2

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

#En primer lugar deberiamos comprobar si el vehículo se puede armar (es armable), todo esta correcto 
#También es correcto comprobar si el vehículo está aceptando estos comandos o no

#el vehiculo envia periodicamente system status como un stream de datos
#en este mensaje existe un campo llamado on board control sensors health
#y el bit 28 de este campo, contiene el prearm status state

#Necesitamos comprobar el system status mensaje, y pillar ese bit para ver si es armable.
# check the pre-arm
while True:

    # observe the SYS_STATUS messages
    message = vehicle.recv_match(type=dialect.MAVLink_sys_status_message.msgname, blocking=True)

    # convert to dictionary
    message = message.to_dict()

    # get sensor health
    onboard_control_sensors_health = message["onboard_control_sensors_health"]
    # get pre-arm healthy bit
    #quite se está usando una operación AND bit a bit entre el valor onboard_control_sensors_heal y la constante MAV_SYS_PREARM_CHEKC. dialect.MAV_SYS_PREARM_CHECK es una 
    #constante definida en el dialecto mavlink que representa el bit especifico asociado con los chequeos previos al armado. Su valor indica la posicóin del bit en la mascara
    #de bits onboar_control_sensor_health que corresponde a estos chequeos
    print (onboard_control_sensors_health)
    bits=format(onboard_control_sensors_health,'032b') #convierte a binario y rellena con ceros para tener 32 bits
    #1 is health, 0 no está listo 
    print (bits)
    print (dialect.MAV_SYS_STATUS_PREARM_CHECK)
    bits=format(dialect.MAV_SYS_STATUS_PREARM_CHECK,'032b') #convierte a binario y rellena con ceros para tener 32 bits 
    print (bits)
    #de hecho si mostramos dialect.MAV_SYS_STATUS_PREARM_CHECK seria 000000 ...010.....00000
    prearm_status_bit = onboard_control_sensors_health & dialect.MAV_SYS_STATUS_PREARM_CHECK
    #aqui se compara el bit especifico de prearmado (chequeo), 
    prearm_status = prearm_status_bit == dialect.MAV_SYS_STATUS_PREARM_CHECK
    print ("prearm_status ",prearm_status)
    
    # check prearm
    if prearm_status:

        # vehicle can be armable
        print("Vehicle is armable")

        # break the prearm check loop
        break

	

#AHORA ARMAMOS Y DESARMAMOS EL VEHICULO
    
# send arm message
vehicle.mav.send(vehicle_arm_message)

#Hay dos metodos para comprobar si todo bien, uno de ellos es escuchar el mensaje HEARTBEAT de nuestro dron, uno de los campos se llama base_mode
#que es una secuencia de bits, hay un bit called MAV_MODE_FLAG_SAFETY_ARMED, si este bit es 1 significa que nuestro vehiculo esta armado

# catch a heartbeat message
#message = vehicle.recv_match(type=[dialect.MAVLink_heartbeat_message.msgname,type=dialect.MAVLink_command_ack_message.msgname], blocking=True)
#message = vehicle.recv_match(type=[dialect.MAVLink_heartbeat_message.msgname,dialect.MAVLink_command_ack_message.msgname], blocking=True)

while True:

    heartbeat = None
    command_ack = None
    
    # Bucle para esperar ambos mensajes
    while heartbeat is None or command_ack is None:
            message = vehicle.recv_match(blocking=True)
            if message.get_type() == "HEARTBEAT":
                    heartbeat = message
                    print("Received HEARTBEAT message")
            elif message.get_type() == "COMMAND_ACK":
                    command_ack = message
                    print("Received COMMAND_ACK message")
    
    # Ahora tienes ambos mensajes capturados
    heartbeat=heartbeat.to_dict()
    command_ack=command_ack.to_dict()
    print(heartbeat)
    print(command_ack)

    
    # get base mode
    base_mode = heartbeat["base_mode"]
    
    # get armed status
    armed_bit = base_mode & dialect.MAV_MODE_FLAG_SAFETY_ARMED
    arm_status = armed_bit == dialect.MAV_MODE_FLAG_SAFETY_ARMED
    
    # check armed status
    if arm_status:
            print ("el dron ha sido armado (se detecta aplicando opcion 1)")
           
    else: 
            print ("el don no ha sido armado (se detcta aplicando opcion 1)")
    
    #El otro metodo para saber si todo esta bien consiste en escuchar el COMMAND_ACK message
    # wait COMMAND_ACK message
    #message = vehicle.recv_match(type=dialect.MAVLink_command_ack_message.msgname, blocking=True)
    
    #si este mensaje indica que ha sido acetapdo y contiene un comentario como MAV_CMD_COMPONENT_ARM_DISARM, entonces es que ha sido armado
    #convert the message to dictionary
    #message = message.to_dict()

    print ("voy a aplicar opcion 2")
    # check if the vehicle is armed
    if command_ack["result"] == dialect.MAV_RESULT_ACCEPTED and command_ack["command"] == dialect.MAV_CMD_COMPONENT_ARM_DISARM:
            #print that vehicle is armed
            print("Vehicle is armed! (se detecta aplicando opcion 2)")
            break
    else:
            # print that vehicle is not armed
            print("Vehicle is not armed! (se detecta aplicando opcion 2)")


# wait some time
#espero 10 segundos...
time.sleep(10)

# disarm the vehicle
print("Vehicle is disarming...")

# send disarm message
vehicle.mav.send(vehicle_disarm_message)
#time.sleep(10)

while True:
    
    #para el desarmado se hace algo similar que para el armado, pero solo funciona la opcion del heartbeat
    
    heartbeat = None
    
    
    # Bucle para esperar ambos mensajes
    while heartbeat is None or command_ack is None:
            message = vehicle.recv_match(blocking=True)
            if message.get_type() == "HEARTBEAT":
                    heartbeat = message
                    print("Received HEARTBEAT message")
            
    # detectado heartbeat
    heartbeat=heartbeat.to_dict()
    
    print(heartbeat)
    # get base mode
    base_mode = heartbeat["base_mode"]
    
    # get armed status
    armed_bit = base_mode & dialect.MAV_MODE_FLAG_SAFETY_ARMED
    arm_status = armed_bit == dialect.MAV_MODE_FLAG_SAFETY_ARMED
    
    # check armed status
    if arm_status:
            print ("el dron sigue armado (EXTRANO)")
    else: 
            print ("el don no ha sido DESarmado (como era de esperar)")
            break


   
