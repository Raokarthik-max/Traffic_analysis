# config_shared.py - Shared configuration for both simulations
# Author: Raokarthik-max
# Date: 2025-10-28 20:35:21 UTC

"""
Shared configuration to ensure both simulations use IDENTICAL settings
"""

# ============================================================================
# VEHICLE SPAWN COORDINATES (MUST BE IDENTICAL IN BOTH SIMULATIONS)
# ============================================================================

# Initial X coordinates for vehicle spawning
# Format: {"direction": [lane0, lane1, lane2]}
INITIAL_X_COORDINATES = {
    "right": [0, 0, 0],
    "down": [542, 563, 637],
    "left": [1400, 1400, 1400],
    "up": [680, 723, 819]
}

# Initial Y coordinates for vehicle spawning
# Format: {"direction": [lane0, lane1, lane2]}
INITIAL_Y_COORDINATES = {
    "right": [380, 410, 465],
    "down": [0, 0, 0],
    "left": [258, 315, 365],
    "up": [800, 800, 800]
}

# ============================================================================
# INTERSECTION LAYOUT
# ============================================================================

# Traffic signal positions on screen
SIGNAL_COORDINATES = [
    (400, 430),  # Right
    (690, 110),  # Down
    (970, 305),  # Left
    (690, 610)   # Up
]

# Signal timer text positions
SIGNAL_TIMER_COORDINATES = [
    (450, 480),  # Right
    (760, 160),  # Down
    (1020, 355), # Left
    (740, 660)   # Up
]

# Stop lines for each direction
STOP_LINES = {
    "right": 350,
    "down": 197,
    "left": 1050,
    "up": 603
}

# Default stop positions
DEFAULT_STOP = {
    "right": 340,
    "down": 187,
    "left": 1060,
    "up": 610
}

# Vehicle spacing
STOPPING_GAP = 25
MOVING_GAP = 30

# ============================================================================
# VEHICLE PROPERTIES
# ============================================================================

VEHICLE_TYPES = {
    0: 'car',
    1: 'bus',
    2: 'truck',
    3: 'bike',
    4: 'emergency'
}

VEHICLE_SPEEDS = {
    'car': 1.62,
    'bus': 1.4,
    'truck': 1.3,
    'bike': 1.8,
    'emergency': 2.0
}

VEHICLE_DIMENSIONS = {
    'car': (40, 20),
    'bus': (50, 24),
    'truck': (45, 22),
    'bike': (30, 16),
    'emergency': (45, 22)
}

VEHICLE_COLORS = {
    'car': (255, 0, 0),
    'bus': (0, 0, 255),
    'truck': (0, 255, 0),
    'bike': (255, 255, 0),
    'emergency': (255, 0, 0)
}

# ============================================================================
# DISPLAY SETTINGS
# ============================================================================

SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 800

# Turning positions
MID_POINTS = {
    "right": {"x": 560, "y": 465},
    "down": {"x": 560, "y": 310},
    "left": {"x": 860, "y": 310},
    "up": {"x": 815, "y": 495}
}

# Direction number mapping
DIRECTION_NUMBERS = {
    0: "right",
    1: "down",
    2: "left",
    3: "up"
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_fresh_coordinates():
    """
    Return fresh copies of coordinate dictionaries
    This ensures each simulation gets its own independent copy
    """
    import copy
    return (
        copy.deepcopy(INITIAL_X_COORDINATES),
        copy.deepcopy(INITIAL_Y_COORDINATES)
    )