# main_normal_web.py - HEADLESS MODE with frame export to web canvas
# FIXED TIMER MODE - Manual control simulation
# Author: Raokarthik-max
# Date: 2025-10-28 21:51:02 UTC

import random
import time
import threading
import pygame
import sys
import os
import numpy as np
from pathlib import Path
import warnings
import json
import base64
from io import BytesIO
import copy

os.environ['SDL_VIDEODRIVER'] = 'dummy'  # Headless mode

warnings.filterwarnings("ignore", category=UserWarning)

# ============================================================================
# IPC CONFIGURATION
# ============================================================================
METRICS_FILE = Path(__file__).parent / 'metrics_normal.json'
OVERRIDE_FILE = Path(__file__).parent / 'override_normal.json'
FRAME_FILE = Path(__file__).parent / 'frame_normal.json'
current_override = {'leg': None, 'command': None, 'timestamp': 0}
vehicle_wait_times = []

vehicle_type_counts = {
    'car': 0,
    'bus': 0,
    'truck': 0,
    'bike': 0,
    'emergency': 0
}

def write_metrics():
    """Write metrics to JSON file for web dashboard"""
    global timeElapsed, total_flow_count, vehicle_wait_times, vehicle_type_counts
    try:
        leg_crossed = [vehicles[directionNumbers[i]]["crossed"] for i in range(4)]
        
        leg_queued = [
            len([v for v in vehicles["right"][0] + vehicles["right"][1] + vehicles["right"][2] if v.crossed == 0]),
            len([v for v in vehicles["down"][0] + vehicles["down"][1] + vehicles["down"][2] if v.crossed == 0]),
            len([v for v in vehicles["left"][0] + vehicles["left"][1] + vehicles["left"][2] if v.crossed == 0]),
            len([v for v in vehicles["up"][0] + vehicles["up"][1] + vehicles["up"][2] if v.crossed == 0])
        ]
        
        total_crossed = sum(leg_crossed)
        avg_wait = sum(vehicle_wait_times) / len(vehicle_wait_times) if vehicle_wait_times else 0
        
        metrics = {
            'time_elapsed': timeElapsed,
            'total_vehicles': total_flow_count,
            'total_crossed': total_crossed,
            'leg_crossed': leg_crossed,
            'leg_queued': leg_queued,
            'avg_wait': round(avg_wait, 2),
            'mode': 'FIXED_TIMER',
            'vehicle_types': dict(vehicle_type_counts),
            'timestamp': time.time()
        }
        
        with open(METRICS_FILE, 'w') as f:
            json.dump(metrics, f, indent=2)
        
    except Exception as e:
        print(f"[NORMAL] Error writing metrics: {e}")

def export_frame(surface):
    """Export current pygame surface as base64 JSON for web display"""
    try:
        scaled_surface = pygame.transform.scale(surface, (700, 400))
        buffer = BytesIO()
        pygame.image.save(scaled_surface, buffer, 'PNG')
        buffer.seek(0)
        img_bytes = buffer.read()
        img_base64 = base64.b64encode(img_bytes).decode('utf-8')
        
        frame_data = {
            'timestamp': time.time(),
            'time_elapsed': timeElapsed,
            'data': img_base64,
            'width': 700,
            'height': 400,
            'mode': 'NORMAL'
        }
        
        with open('frame_normal.json', 'w') as f:
            json.dump(frame_data, f)
            
    except Exception as e:
        print(f"[NORMAL] Error exporting frame: {e}")

def check_override():
    """Check for manual override commands from web dashboard"""
    global current_override, currentGreen, currentYellow, signals
    try:
        if OVERRIDE_FILE.exists():
            with open(OVERRIDE_FILE, 'r') as f:
                data = json.load(f)
            
            if data.get('timestamp', 0) > current_override.get('timestamp', 0):
                current_override = data
                leg = data.get('leg')
                state = data.get('state')
                
                if leg in [0, 1, 2, 3]:
                    if state == 'GREEN':
                        currentGreen = leg
                        currentYellow = 0
                        signals[leg].green = 15
                        print(f"[NORMAL] OVERRIDE: Leg {leg} forced to GREEN")
                    elif state == 'RED':
                        if currentGreen == leg:
                            currentYellow = 1
                            signals[leg].yellow = 2
                        signals[leg].red = 999
                        print(f"[NORMAL] OVERRIDE: Leg {leg} forced to RED")
                    elif state == 'RELEASE':
                        signals[leg].red = defaultRed
                        print(f"[NORMAL] OVERRIDE: Leg {leg} released to normal")
    except Exception as e:
        pass

# ============================================================================
# FORCE FIXED-TIMER MODE
# ============================================================================
prediction_model_mode = False
mj = None

# ============================================================================
# VEHICLE & SIMULATION CONFIGURATION
# ============================================================================
vehicleTypes = {0: 'car', 1: 'bus', 2: 'truck', 3: 'bike', 4: 'emergency'}
allowedVehicleTypes = {'car': True, 'bus': True, 'truck': True, 'bike': True, 'emergency': True}
speeds = {'car': 1.5, 'bus': 1.5, 'truck': 1.5, 'bike': 1.5, 'emergency': 1.5}
vehicleDimensions = {'car': (40, 20), 'bus': (50, 24), 'truck': (45, 22), 'bike': (30, 16), 'emergency': (45, 22)}
vehicleColors = {'car': (255, 0, 0), 'bus': (0, 0, 255), 'truck': (0, 255, 0), 'bike': (255, 255, 0), 'emergency': (255, 0, 0)}

def get_image_path(relative_path):
    current_dir = Path(__file__).parent
    full_path = current_dir / relative_path
    return str(full_path) if full_path.exists() else None

def create_fallback_vehicle_image(vehicle_type):
    dimensions = vehicleDimensions.get(vehicle_type, (40, 20))
    color = vehicleColors.get(vehicle_type, (255, 0, 0))
    surface = pygame.Surface(dimensions)
    surface.fill(color)
    pygame.draw.rect(surface, (0, 0, 0), surface.get_rect(), 1)
    return surface

# Signal timers - FIXED at 15 seconds
defaultGreen = {0: 15, 1: 15, 2: 15, 3: 15}
defaultRed = 45
defaultYellow = 3

signals = []
noOfSignals = 4
currentGreen = 0
nextGreen = 1
currentYellow = 0

# ============================================================================
# COORDINATES - INITIAL VALUES
# ============================================================================
INITIAL_X = {
    "right": [0, 0, 0],
    "down": [542, 563, 637],
    "left": [1400, 1400, 1400],
    "up": [680, 723, 819]
}

INITIAL_Y = {
    "right": [380, 410, 465],
    "down": [0, 0, 0],
    "left": [258, 315, 365],
    "up": [800, 800, 800]
}

x = copy.deepcopy(INITIAL_X)
y = copy.deepcopy(INITIAL_Y)

def reset_coordinates():
    """Reset vehicle spawn coordinates to initial positions"""
    global x, y
    x = copy.deepcopy(INITIAL_X)
    y = copy.deepcopy(INITIAL_Y)
    print("[NORMAL] Coordinates reset to standard positions")

# ============================================================================
# VEHICLE DATA STRUCTURES
# ============================================================================
vehicles = {
    "right": {0: [], 1: [], 2: [], "crossed": 0},
    "down": {0: [], 1: [], 2: [], "crossed": 0},
    "left": {0: [], 1: [], 2: [], "crossed": 0},
    "up": {0: [], 1: [], 2: [], "crossed": 0},
}

directionNumbers = {0: "right", 1: "down", 2: "left", 3: "up"}
signalCoods = [(400, 430), (690, 110), (970, 305), (690, 610)]
signalTimerCoods = [(450, 480), (760, 160), (1020, 355), (740, 660)]
stopLines = {"right": 350, "down": 197, "left": 1050, "up": 603}
defaultStop = {"right": 340, "down": 187, "left": 1060, "up": 610}

stoppingGap = 25
movingGap = 30

allowedVehicleTypesList = [i for i, vtype in vehicleTypes.items() if allowedVehicleTypes.get(vtype, False)]

vehiclesTurned = {"right": {1: [], 2: []}, "down": {1: [], 2: []}, "left": {1: [], 2: []}, "up": {1: [], 2: []}}
vehiclesNotTurned = {"right": {1: [], 2: []}, "down": {1: [], 2: []}, "left": {1: [], 2: []}, "up": {1: [], 2: []}}

rotationAngle = 3
mid = {"right": {"x": 560, "y": 465}, "down": {"x": 560, "y": 310}, "left": {"x": 860, "y": 310}, "up": {"x": 815, "y": 495}}

timeElapsed = 0
simulationTime = 300
count_Leg1 = count_Leg2 = count_Leg3 = count_Leg4 = 0
total_flow_count = 0

pygame.init()
simulation = pygame.sprite.Group()

class TrafficSignal:
    def __init__(self, red, yellow, green):
        self.red = red
        self.yellow = yellow
        self.green = green
        self.signalText = ""

class Vehicle(pygame.sprite.Sprite):
    def __init__(self, lane, vehicleClass, direction_number, direction, will_turn):
        pygame.sprite.Sprite.__init__(self)
        self.lane = lane
        self.vehicleClass = vehicleClass
        self.speed = speeds.get(vehicleClass, speeds['car'])
        self.direction_number = direction_number
        self.direction = direction
        self.x = x[direction][lane]
        self.y = y[direction][lane]
        self.crossed = 0
        self.willTurn = will_turn
        self.turned = 0
        self.rotateAngle = 0
        self.spawn_time = time.time()
        vehicles[direction][lane].append(self)
        self.index = len(vehicles[direction][lane]) - 1
        self.crossedIndex = 0
        
        image_path = get_image_path(f"images/{direction}/{vehicleClass}.png")
        if image_path:
            try:
                self.originalImage = pygame.image.load(image_path)
                self.image = pygame.image.load(image_path)
            except:
                self.originalImage = create_fallback_vehicle_image(vehicleClass)
                self.image = self.originalImage.copy()
        else:
            self.originalImage = create_fallback_vehicle_image(vehicleClass)
            self.image = self.originalImage.copy()

        if len(vehicles[direction][lane]) > 1 and vehicles[direction][lane][self.index - 1].crossed == 0:
            if direction == "right":
                self.stop = vehicles[direction][lane][self.index - 1].stop - vehicles[direction][lane][self.index - 1].image.get_rect().width - stoppingGap
            elif direction == "left":
                self.stop = vehicles[direction][lane][self.index - 1].stop + vehicles[direction][lane][self.index - 1].image.get_rect().width + stoppingGap
            elif direction == "down":
                self.stop = vehicles[direction][lane][self.index - 1].stop - vehicles[direction][lane][self.index - 1].image.get_rect().height - stoppingGap
            elif direction == "up":
                self.stop = vehicles[direction][lane][self.index - 1].stop + vehicles[direction][lane][self.index - 1].image.get_rect().height + stoppingGap
        else:
            self.stop = defaultStop[direction]

        if direction == "right":
            temp = self.image.get_rect().width + stoppingGap
            x[direction][lane] -= temp
        elif direction == "left":
            temp = self.image.get_rect().width + stoppingGap
            x[direction][lane] += temp
        elif direction == "down":
            temp = self.image.get_rect().height + stoppingGap
            y[direction][lane] -= temp
        elif direction == "up":
            temp = self.image.get_rect().height + stoppingGap
            y[direction][lane] += temp
        simulation.add(self)

    def render(self, screen):
        screen.blit(self.image, (self.x, self.y))

    def move(self):
        global vehicle_wait_times
        if self.direction == "right":
            if self.crossed == 0 and self.x + self.image.get_rect().width > stopLines[self.direction]:
                self.crossed = 1
                vehicles[self.direction]["crossed"] += 1
                wait_time = time.time() - self.spawn_time
                vehicle_wait_times.append(wait_time)
                if self.willTurn == 0:
                    vehiclesNotTurned[self.direction][self.lane].append(self)
                    self.crossedIndex = len(vehiclesNotTurned[self.direction][self.lane]) - 1
            if self.crossed == 0:
                if (self.x + self.image.get_rect().width <= self.stop or (currentGreen == 0 and currentYellow == 0)) and \
                   (self.index == 0 or self.x + self.image.get_rect().width < (vehicles[self.direction][self.lane][self.index - 1].x - movingGap)):
                    self.x += self.speed
            else:
                if (self.crossedIndex == 0) or (self.x + self.image.get_rect().width < (vehiclesNotTurned[self.direction][self.lane][self.crossedIndex - 1].x - movingGap)):
                    self.x += self.speed
        elif self.direction == "down":
            if self.crossed == 0 and self.y + self.image.get_rect().height > stopLines[self.direction]:
                self.crossed = 1
                vehicles[self.direction]["crossed"] += 1
                wait_time = time.time() - self.spawn_time
                vehicle_wait_times.append(wait_time)
                if self.willTurn == 0:
                    vehiclesNotTurned[self.direction][self.lane].append(self)
                    self.crossedIndex = len(vehiclesNotTurned[self.direction][self.lane]) - 1
            if self.crossed == 0:
                if (self.y + self.image.get_rect().height <= self.stop or (currentGreen == 1 and currentYellow == 0)) and \
                   (self.index == 0 or self.y + self.image.get_rect().height < (vehicles[self.direction][self.lane][self.index - 1].y - movingGap)):
                    self.y += self.speed
            else:
                if (self.crossedIndex == 0) or (self.y + self.image.get_rect().height < (vehiclesNotTurned[self.direction][self.lane][self.crossedIndex - 1].y - movingGap)):
                    self.y += self.speed
        elif self.direction == "left":
            if self.crossed == 0 and self.x < stopLines[self.direction]:
                self.crossed = 1
                vehicles[self.direction]["crossed"] += 1
                wait_time = time.time() - self.spawn_time
                vehicle_wait_times.append(wait_time)
                if self.willTurn == 0:
                    vehiclesNotTurned[self.direction][self.lane].append(self)
                    self.crossedIndex = len(vehiclesNotTurned[self.direction][self.lane]) - 1
            if self.crossed == 0:
                if (self.x >= self.stop or (currentGreen == 2 and currentYellow == 0)) and \
                   (self.index == 0 or self.x > (vehicles[self.direction][self.lane][self.index - 1].x + vehicles[self.direction][self.lane][self.index - 1].image.get_rect().width + movingGap)):
                    self.x -= self.speed
            else:
                if (self.crossedIndex == 0) or (self.x > (vehiclesNotTurned[self.direction][self.lane][self.crossedIndex - 1].x + vehiclesNotTurned[self.direction][self.lane][self.crossedIndex - 1].image.get_rect().width + movingGap)):
                    self.x -= self.speed
        elif self.direction == "up":
            if self.crossed == 0 and self.y < stopLines[self.direction]:
                self.crossed = 1
                vehicles[self.direction]["crossed"] += 1
                wait_time = time.time() - self.spawn_time
                vehicle_wait_times.append(wait_time)
                if self.willTurn == 0:
                    vehiclesNotTurned[self.direction][self.lane].append(self)
                    self.crossedIndex = len(vehiclesNotTurned[self.direction][self.lane]) - 1
            if self.crossed == 0:
                if (self.y >= self.stop or (currentGreen == 3 and currentYellow == 0)) and \
                   (self.index == 0 or self.y > (vehicles[self.direction][self.lane][self.index - 1].y + vehicles[self.direction][self.lane][self.index - 1].image.get_rect().height + movingGap)):
                    self.y -= self.speed
            else:
                if (self.crossedIndex == 0) or (self.y > (vehiclesNotTurned[self.direction][self.lane][self.crossedIndex - 1].y + vehiclesNotTurned[self.direction][self.lane][self.crossedIndex - 1].image.get_rect().height + movingGap)):
                    self.y -= self.speed

def initialize():
    """Initialize traffic signals with fixed timing"""
    for i in range(4):
        ts = TrafficSignal(defaultRed if i > 0 else 0, defaultYellow, defaultGreen[i])
        signals.append(ts)
    repeat()

def repeat():
    """Main signal control loop"""
    global currentGreen, currentYellow, nextGreen
    
    while signals[currentGreen].green > 0:
        check_override()
        updateValues()
        time.sleep(1)
    
    currentYellow = 1
    for i in range(0, 3):
        for vehicle in vehicles[directionNumbers[currentGreen]][i]:
            vehicle.stop = defaultStop[directionNumbers[currentGreen]]
    
    while signals[currentGreen].yellow > 0:
        check_override()
        updateValues()
        time.sleep(1)
    
    currentYellow = 0
    signals[currentGreen].green = defaultGreen[currentGreen]
    signals[currentGreen].yellow = defaultYellow
    signals[currentGreen].red = defaultRed
    
    currentGreen = nextGreen
    nextGreen = (currentGreen + 1) % noOfSignals
    signals[nextGreen].red = signals[currentGreen].yellow + signals[currentGreen].green
    
    repeat()

def updateValues():
    """Update signal timer values"""
    for i in range(0, noOfSignals):
        if i == currentGreen:
            if currentYellow == 0:
                signals[i].green -= 1
            else:
                signals[i].yellow -= 1
        else:
            signals[i].red -= 1

def generateVehicles():
    """Generate vehicles from traffic_generator.py pattern"""
    global total_flow_count, count_Leg1, count_Leg2, count_Leg3, count_Leg4, vehicle_type_counts, x, y
    
    mode = "NORMAL" if 'normal' in str(__file__).lower() else "AI"
    
    try:
        import sys
        sys.stdout.flush()
        
        print("\n" + "="*70, flush=True)
        print(f"[{mode}] VEHICLE GENERATION THREAD STARTED", flush=True)
        print(f"[{mode}] Time: {time.strftime('%Y-%m-%d %H:%M:%S')}", flush=True)
        print("="*70 + "\n", flush=True)
        
        pattern_file = Path(__file__).parent / 'traffic_pattern.json'
        print(f"[{mode}] Pattern file: {pattern_file}", flush=True)
        print(f"[{mode}] File exists: {pattern_file.exists()}", flush=True)
        
        # Reset coordinates
        print(f"[{mode}] Resetting coordinates...", flush=True)
        reset_coordinates()
        print(f"[{mode}] Coordinates reset", flush=True)
        
        if not pattern_file.exists():
            print(f"[{mode}] Pattern file not found!", flush=True)
            generateVehicles_random()
            return
        
        # Load pattern
        print(f"[{mode}] Loading pattern...", flush=True)
        with open(pattern_file, 'r') as f:
            pattern = json.load(f)
        
        print(f"[{mode}] Pattern loaded", flush=True)
        print(f"[{mode}] Pattern keys: {list(pattern.keys())}", flush=True)
        
        # CHECK FOR 'events' KEY
        if 'events' not in pattern:
            print(f"[{mode}] No 'events' key in pattern!", flush=True)
            print(f"[{mode}] Available keys: {list(pattern.keys())}", flush=True)
            generateVehicles_random()
            return
        
        events_list = pattern['events']
        print(f"[{mode}] Found {len(events_list)} events", flush=True)
        print(f"[{mode}] Scenario: {pattern.get('scenario', 'unknown')}", flush=True)
        print(f"[{mode}] Seed: {pattern.get('seed', 'unknown')}", flush=True)
        
        if len(events_list) > 0:
            print(f"[{mode}] First event: {events_list[0]}", flush=True)
        
        # Vehicle type mapping
        vehicleTypes_map = {0: 'car', 1: 'bus', 2: 'truck', 3: 'bike', 4: 'emergency'}
        directionNumbers_map = {0: "right", 1: "down", 2: "left", 3: "up"}
        
        start_time = time.time()
        spawned_count = 0
        error_count = 0
        
        print(f"[{mode}] Starting vehicle spawning loop...\n", flush=True)
        
        # Spawn vehicles
        for idx, event in enumerate(events_list):
            try:
                elapsed = time.time() - start_time
                spawn_time = event.get('time', 0)
                
                if elapsed < spawn_time:
                    wait_time = spawn_time - elapsed
                    if wait_time > 0:
                        time.sleep(wait_time)
                
                # Get properties
                vehicle_type_num = event.get('vehicle_type', 0)
                vehicle_class = vehicleTypes_map.get(vehicle_type_num, 'car')
                
                direction_num = event.get('direction', 0)
                lane = event.get('lane', 1)
                will_turn = event.get('will_turn', 0)
                
                # Validate
                if direction_num not in directionNumbers_map:
                    continue
                
                if lane not in [0, 1, 2]:
                    lane = 1
                
                direction = directionNumbers_map[direction_num]
                
                # Count legs
                if direction_num == 0:
                    count_Leg1 += 1
                elif direction_num == 1:
                    count_Leg2 += 1
                elif direction_num == 2:
                    count_Leg3 += 1
                elif direction_num == 3:
                    count_Leg4 += 1
                
                # Track types
                if vehicle_class in vehicle_type_counts:
                    vehicle_type_counts[vehicle_class] += 1
                else:
                    vehicle_type_counts[vehicle_class] = 1
                
                # Debug first 3
                if spawned_count < 3:
                    print(f"[{mode}] Spawning vehicle {spawned_count+1}:", flush=True)
                    print(f"[{mode}]   Type: {vehicle_class} (#{vehicle_type_num})", flush=True)
                    print(f"[{mode}]   Direction: {direction} (#{direction_num})", flush=True)
                    print(f"[{mode}]   Lane: {lane}", flush=True)
                    print(f"[{mode}]   Will turn: {will_turn}", flush=True)
                
                # CREATE VEHICLE
                Vehicle(lane, vehicle_class, direction_num, direction, will_turn)
                
                total_flow_count += 1
                spawned_count += 1
                
                if spawned_count == 1:
                    print(f"\n[{mode}] *** FIRST VEHICLE SPAWNED! ***\n", flush=True)
                elif spawned_count == 10:
                    print(f"[{mode}] 10 vehicles spawned\n", flush=True)
                elif spawned_count % 100 == 0:
                    print(f"[{mode}] Progress: {spawned_count}/{len(events_list)}", flush=True)
                
            except Exception as e:
                error_count += 1
                if error_count <= 5:
                    print(f"[{mode}] Error spawning vehicle {idx}: {e}", flush=True)
        
        # Final summary
        print(f"\n{'='*70}", flush=True)
        print(f"[{mode}] VEHICLE GENERATION COMPLETE", flush=True)
        print(f"[{mode}]   Spawned: {spawned_count} / {len(events_list)}", flush=True)
        print(f"[{mode}]   Legs: R={count_Leg1} D={count_Leg2} L={count_Leg3} U={count_Leg4}", flush=True)
        print(f"{'='*70}\n", flush=True)
        
    except Exception as e:
        print(f"\n[{mode}] FATAL ERROR: {e}", flush=True)
        import traceback
        traceback.print_exc()
        generateVehicles_random()

def generateVehicles_random():
    """Fallback random generation"""
    global total_flow_count, count_Leg1, count_Leg2, count_Leg3, count_Leg4, vehicle_type_counts
    
    print("[NORMAL] Using random vehicle generation (fallback)")
    
    vehicleTypes_map = {0: 'car', 1: 'bus', 2: 'truck', 3: 'bike'}
    
    while True:
        vehicle_type = random.choice(list(vehicleTypes_map.keys()))
        vehicle_class = vehicleTypes_map[vehicle_type]
        
        vehicle_type_counts[vehicle_class] += 1
        
        lane_number = random.randint(1, 2)
        will_turn = 1 if random.randint(0, 99) < 20 else 0
        temp = random.randint(0, 100)
        
        if temp < 25:
            direction_number = 0
            count_Leg1 += 1
        elif temp < 50:
            direction_number = 1
            count_Leg2 += 1
        elif temp < 75:
            direction_number = 2
            count_Leg3 += 1
        else:
            direction_number = 3
            count_Leg4 += 1
        
        try:
            Vehicle(lane_number, vehicle_class, direction_number, directionNumbers[direction_number], will_turn)
            total_flow_count += 1
            
            if total_flow_count % 50 == 0:
                print(f"[NORMAL] Spawned {total_flow_count} vehicles (random)")
        except Exception as e:
            print(f"[NORMAL] Error: {e}")
        
        time.sleep(1.25)

def simTime():
    """Simulation timer"""
    global timeElapsed, simulationTime
    
    print("[NORMAL] simTime thread started")
    
    while True:
        timeElapsed += 1
        write_metrics()
        time.sleep(1)
        
        if timeElapsed % 30 == 0:
            print(f"[NORMAL] Time: {timeElapsed}s, Vehicles: {total_flow_count}, Crossed: {sum([vehicles[d]['crossed'] for d in directionNumbers.values()])}")
        
        if timeElapsed >= simulationTime:
            print(f"[NORMAL] Simulation complete: {simulationTime}s")
            os._exit(1)

class Main:
    thread1 = threading.Thread(name="initialization", target=initialize, args=())
    thread1.daemon = True
    thread1.start()

    black = (0, 0, 0)
    white = (255, 255, 255)
    screenWidth = 1400
    screenHeight = 800
    screenSize = (screenWidth, screenHeight)

    background_path = get_image_path("images/intersection4.png")
    if background_path:
        try:
            background = pygame.image.load(background_path)
        except:
            background = pygame.Surface((screenWidth, screenHeight))
            background.fill((100, 100, 100))
    else:
        background = pygame.Surface((screenWidth, screenHeight))
        background.fill((100, 100, 100))

    screen = pygame.display.set_mode(screenSize)

    def load_signal_image(color):
        signal_path = get_image_path(f"images/signals/{color}.png")
        if signal_path:
            try:
                return pygame.image.load(signal_path)
            except:
                pass
        surface = pygame.Surface((40, 40), pygame.SRCALPHA)
        colors = {"red": (255, 0, 0), "yellow": (255, 255, 0), "green": (0, 255, 0)}
        pygame.draw.circle(surface, colors.get(color, (128, 128, 128)), (20, 20), 18)
        return surface

    redSignal = load_signal_image("red")
    yellowSignal = load_signal_image("yellow")
    greenSignal = load_signal_image("green")
    font = pygame.font.Font(None, 28)

    thread2 = threading.Thread(name="generateVehicles", target=generateVehicles, args=())
    thread2.daemon = True
    thread2.start()
    
    thread5 = threading.Thread(name="simTime", target=simTime, args=())
    thread5.daemon = True
    thread5.start()

    clock = pygame.time.Clock()
    loop_counter = 0
    
    print("[NORMAL] Simulation started (headless mode)")
    
    while True:
        try:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    sys.exit()

            screen.blit(background, (0, 0))
            
            for i in range(0, noOfSignals):
                if i == currentGreen:
                    if currentYellow == 1:
                        signals[i].signalText = signals[i].yellow
                        screen.blit(yellowSignal, signalCoods[i])
                    else:
                        signals[i].signalText = signals[i].green
                        screen.blit(greenSignal, signalCoods[i])
                else:
                    if signals[i].red <= 200:
                        signals[i].signalText = signals[i].red
                    else:
                        signals[i].signalText = "---"
                    screen.blit(redSignal, signalCoods[i])
            
            signalTexts = ["", "", "", ""]
            for i in range(0, noOfSignals):
                signalTexts[i] = font.render(str(signals[i].signalText), True, white, black)
                screen.blit(signalTexts[i], signalTimerCoods[i])

            for vehicle in simulation:
                screen.blit(vehicle.image, [vehicle.x, vehicle.y])
                vehicle.move()

            mode_text = font.render(f"FIXED TIMER - {timeElapsed}s", True, black, white)
            screen.blit(mode_text, (10, 30))

            pygame.display.flip()
            
            loop_counter += 1
            if loop_counter % 3 == 0:
                export_frame(screen)
            
            clock.tick(30)

        except Exception as e:
            print(f"[NORMAL] Error in main loop: {e}")
            import traceback
            traceback.print_exc()
            time.sleep(0.1)

if __name__ == "__main__":
    try:
        Main()
    except KeyboardInterrupt:
        print("[NORMAL] Simulation stopped")
        sys.exit(0)
    except Exception as e:
        print(f"[NORMAL] Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)