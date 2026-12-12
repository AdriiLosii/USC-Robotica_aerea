#!/usr/bin/env python3


import asyncio
from mavsdk import System

async def despega_y_aterriza():
    await drone.connect(system_address="udp://:14550") 
    
    print("-- Arming")
    await drone.action.arm()

    print("-- Taking off")
    await drone.action.takeoff()

    await asyncio.sleep(10)

    print("-- Landing")
    await drone.action.land()






#Nos conectamos al dron
drone = System()

# Run the asyncio loop
asyncio.run(despega_y_aterriza())
