#!/usr/bin/env python3

import asyncio
from mavsdk import System

async def conecta():
   #empezamos
   drone=System()
   print ("voy a lanzar conexion ")
   print ("hola ")
   #await drone.connect (system_address="udp://127.0.0.1:14550")
   await drone.connect (system_address="tcp://127.0.0.1:5760")
   
   print ("esperando conexion con el dron ")
   async for state in drone.core.connection_state():
      if state.is_connected:
         print ("Dron conectado ")
         break
         
asyncio.run(conecta())

