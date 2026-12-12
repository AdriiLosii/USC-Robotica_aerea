import time
import pymavlink.mavutil as utility
import pymavlink.dialects.v20.all as dialect


# Define los módulos
# a) Módulo que devuelve el valor y el tipo de un parámetro de nuestro dron
def obten_tipo_parametro_y_valor(parametro):
    vehicle = utility.mavlink_connection('udpin:0.0.0.0:14560')
    vehicle.wait_heartbeat()  # Esperar a la conexión con el vehículo

    vehicle.mav.param_request_read_send(
        vehicle.target_system,
        vehicle.target_component,
        parametro.encode('utf-8'),
        -1
    )

    while True:
        message = vehicle.recv_match(type='PARAM_VALUE', blocking=True)
        if not message:
            continue
        if message.param_id.strip() == parametro:
            tipo_parametro = message.param_type
            valor = message.param_value
            return tipo_parametro, valor

# b) Módulo que permite fijar el valor de un parámetro
def establece_parametro(parametro, valor, tipo_parametro):
    vehicle = utility.mavlink_connection('udpin:0.0.0.0:14560')
    vehicle.wait_heartbeat()  # Esperar a la conexión con el vehículo

    vehicle.mav.param_set_send(
        vehicle.target_system,
        vehicle.target_component,
        parametro.encode('utf-8'),
        valor,
        tipo_parametro
    )

# c) Módulo que pide un mensaje de telemetría al dron
def pide_un_mensaje_de_telemetria(mensaje):
    vehicle = utility.mavlink_connection('udpin:0.0.0.0:14560')
    vehicle.wait_heartbeat()  # Esperar a la conexión con el vehículo

    print(f"Solicitando mensaje de telemetría: {mensaje}...")
    while True:
        msg = vehicle.recv_match(type=mensaje, blocking=True)
        if msg:
            return msg.to_dict()

# d) Módulo que permite enviar comandos al dron
def envia_comando(comando, parametros):
    vehicle = utility.mavlink_connection('udpin:0.0.0.0:14560')
    vehicle.wait_heartbeat()  # Esperar a la conexión con el vehículo

    comando_valor = getattr(dialect, comando)
    vehicle.mav.command_long_send(
        target_system=vehicle.target_system,
        target_component=vehicle.target_component,
        command=comando_valor,
        confirmation=0,
        param1=parametros[0] if len(parametros) > 0 else 0,
        param2=parametros[1] if len(parametros) > 1 else 0,
        param3=parametros[2] if len(parametros) > 2 else 0,
        param4=parametros[3] if len(parametros) > 3 else 0,
        param5=parametros[4] if len(parametros) > 4 else 0,
        param6=parametros[5] if len(parametros) > 5 else 0,
        param7=parametros[6] if len(parametros) > 6 else 0
    )
    print(f"Comando {comando} enviado con parámetros {parametros}")



# Módulo principal
def main():
    # a. Comprueba el estado de la batería
    bateria = pide_un_mensaje_de_telemetria("BATTERY_STATUS")

    # Extrae e imprime los datos
    voltajes = bateria.get('voltages', [])[:10]  # Los voltajes de las celdas 1 a 10
    corriente = bateria.get('current_battery', None)  # Corriente de la batería
    energia_restante = bateria.get('battery_remaining', None)  # Porcentaje de energía restante

    print("\na. Estado de la batería:")
    print("Voltajes (V):", [v / 1000.0 for v in voltajes if v != 0])  # Convierte mV a V
    print("Corriente (A):", corriente / 100.0 if corriente else "No disponible")
    print("Energía restante (%):", energia_restante if energia_restante else "No disponible")

    # b. Comprueba si el FENCE está habilitado
    print("\nb. Comprobación de FENCE:")
    tipo_parametro, valor = obten_tipo_parametro_y_valor("FENCE_ENABLE")
    print(f"FENCE_ENABLE actual: {valor}")

    if valor == 0:  # Si está deshabilitado
        print("Fence deshabilitado. Habilitando ahora...")
        establece_parametro("FENCE_ENABLE", float(1), tipo_parametro)
        print("Fence habilitado.")
    else:
        print("Fence ya está habilitado.")

    # c. Solicitar la altura máxima permitida
    print("\nc. Solicitar al usuario la altura máxima")
    altura_maxima = float(input("Ingrese la altura máxima permitida (en metros): "))
    tipo_parametro_altura, valor = obten_tipo_parametro_y_valor("FENCE_ALT_MAX")
    establece_parametro("FENCE_ALT_MAX", altura_maxima, tipo_parametro_altura)
    print(f"Altura máxima configurada en {altura_maxima} metros.")

    # d. Secuencia de comandos
    print("\nd. Iniciando secuencia de comandos:")

    # Paso prudencial: Cambiar modo de dron a GUIDED para proceder con la secuencia
    print("\nPaso extra: Cambiar a modo GUIDED")
    envia_comando("MAV_CMD_DO_SET_MODE", [1, 4, dialect.MAV_MODE_GUIDED_ARMED])

    # d.e. Armar el dron
    print("\nd.e. Armar el dron")
    envia_comando("MAV_CMD_COMPONENT_ARM_DISARM", [1, 0, 0, 0, 0, 0, 0])
    time.sleep(5)  # Espera a que el dron se arme para proceder con el siguiente paso

    # d.f. Despegar
    print("\nd.f. Despegar")
    envia_comando("MAV_CMD_NAV_TAKEOFF", [0, 0, 0, 0, 0, 0, altura_maxima/2])
    time.sleep(10)  # Espera un tiempo prudencial para estabilizar el vuelo

    # d.g. Navegar a un punto dado
    print("\nd.g. Navegar a un punto dado")
    lat = float(input("Ingrese la latitud del destino (grados): "))
    lon = float(input("Ingrese la longitud del destino (grados): "))
    alt = float(input("Ingrese la altitud del destino (metros sobre el nivel del mar): "))

    envia_comando("MAV_CMD_NAV_WAYPOINT", [0, 0, 5, 0, lat, lon, alt])
    print(f"Navegando hacia el punto: latitud {lat}, longitud {lon}, altitud {alt} metros.")
    time.sleep(10)  # Espera un tiempo prudencial para que el dron se desplace al waypoint indicado

    # h. Aterrizar
    print("\nh. Aterrizar")
    envia_comando("MAV_CMD_NAV_LAND", [0, 0, 0, 0, 0, 0, 0])
    print("Dron aterrizando...")

if __name__ == "__main__":
    main()