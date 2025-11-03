import pygame
import sys
import time
from pathlib import Path

print("="*60)
print("VEHICLE SPAWN TEST")
print("="*60)

# Minimal setup
pygame.init()
screen = pygame.display.set_mode((800, 600))

speeds = {'car': 1.62}
stoppingGap = 25

x = {"right": [0, 0, 0]}
y = {"right": [380, 410, 465]}

vehicles = {"right": {0: [], 1: [], 2: [], "crossed": 0}}
simulation = pygame.sprite.Group()

class Vehicle(pygame.sprite.Sprite):
    def __init__(self, lane, vehicleClass):
        pygame.sprite.Sprite.__init__(self)
        self.lane = lane
        self.vehicleClass = vehicleClass
        self.speed = speeds.get(vehicleClass, 1.0)
        self.x = x["right"][lane]
        self.y = y["right"][lane]
        
        # Create simple colored rectangle
        self.image = pygame.Surface((40, 20))
        self.image.fill((255, 0, 0))  # Red
        
        vehicles["right"][lane].append(self)
        simulation.add(self)
        
        # Update spawn position for next vehicle
        x["right"][lane] -= 50
        
        print(f"✅ Vehicle created at x={self.x}, y={self.y}")

# Try to spawn 3 vehicles
print("\nSpawning test vehicles...")
try:
    Vehicle(0, 'car')
    Vehicle(1, 'car')
    Vehicle(2, 'car')
    print(f"\n✅ SUCCESS: {len(simulation)} vehicles spawned!")
    print(f"   Vehicles in lane 0: {len(vehicles['right'][0])}")
    print(f"   Vehicles in lane 1: {len(vehicles['right'][1])}")
    print(f"   Vehicles in lane 2: {len(vehicles['right'][2])}")
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print("\nTest complete. Press Ctrl+C to exit.")
time.sleep(5)