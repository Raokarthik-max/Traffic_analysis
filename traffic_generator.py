"""
Centralized Traffic Pattern Generator
Generates identical traffic sequences for fair comparison

Author: Raokarthik-max
Date: 2025-10-28 21:47:33 UTC
"""

import json
import random
import numpy as np
from pathlib import Path
from datetime import datetime

class TrafficPatternGenerator:
    def __init__(self, seed=42, duration=300, enable_emergency=True):
        """
        Generate deterministic traffic pattern
        
        Args:
            seed: Random seed for reproducibility
            duration: Simulation duration in seconds
            enable_emergency: Include emergency vehicles
        """
        self.seed = seed
        self.duration = duration
        self.enable_emergency = enable_emergency
        random.seed(seed)
        np.random.seed(seed)
        
    def generate_pattern(self, scenario='moderate'):
        """Generate traffic pattern based on scenario"""
        
        scenarios = {
            'light': {
                'spawn_rate': 2.0,
                'description': 'Light traffic - minimal congestion',
                'vehicle_distribution': [0.05, 0.11, 0.56, 1.01]
            },
            'moderate': {
                'spawn_rate': 1.25,
                'description': 'Moderate traffic - normal flow',
                'vehicle_distribution': [0.05, 0.11, 0.56, 1.01]
            },
            'heavy': {
                'spawn_rate': 0.8,
                'description': 'Heavy traffic - significant congestion',
                'vehicle_distribution': [0.05, 0.11, 0.56, 1.01]
            },
            'rush_hour': {
                'spawn_rate': 0.5,
                'description': 'Rush hour - maximum congestion',
                'vehicle_distribution': [0.05, 0.11, 0.56, 1.01]
            }
        }
        
        config = scenarios.get(scenario, scenarios['moderate'])
        spawn_rate = config['spawn_rate']
        distribution = config['vehicle_distribution']
        
        events_list = []  # ← Changed name
        current_time = 0
        
        vehicle_counts = {
            'car': 0,
            'bus': 0,
            'truck': 0,
            'bike': 0,
            'emergency': 0
        }
        
        print(f"Generating pattern for {self.duration}s with seed {self.seed}...")
        
        # Generate traffic events for entire simulation duration
        while current_time < self.duration:
            # Determine vehicle type
            type_rand = random.random()
            
            if self.enable_emergency and type_rand < 0.10:
                vehicle_type_str = 'emergency'
                vehicle_type_num = 4
            elif type_rand < 0.40:
                vehicle_type_str = 'car'
                vehicle_type_num = 0
            elif type_rand < 0.65:
                vehicle_type_str = 'bike'
                vehicle_type_num = 3
            elif type_rand < 0.85:
                vehicle_type_str = 'bus'
                vehicle_type_num = 1
            else:
                vehicle_type_str = 'truck'
                vehicle_type_num = 2
            
            vehicle_counts[vehicle_type_str] += 1
            
            # Determine lane (0, 1, or 2)
            lane_number = random.randint(0, 2)
            
            # Determine if vehicle will turn (20% chance)
            will_turn = 1 if random.random() < 0.2 else 0
            
            # Determine direction
            temp = random.random() * 100
            if temp < distribution[0] * 100:
                direction_number = 1  # down
            elif temp < distribution[1] * 100:
                direction_number = 3  # up
            elif temp < distribution[2] * 100:
                direction_number = 0  # right
            else:
                direction_number = 2  # left
            
            # ✅ CREATE EVENT (MATCHING SIMULATION FORMAT)
            event = {
                'time': round(current_time, 2),  # ← 'time' not 'spawn_time'
                'vehicle_type': vehicle_type_num,  # ← Integer 0-3
                'direction': direction_number,
                'lane': lane_number,
                'will_turn': will_turn  # ← Integer 0 or 1
            }
            
            events_list.append(event)
            
            # Increment time
            current_time += spawn_rate
        
        # ✅ CREATE PATTERN (MATCHING SIMULATION FORMAT)
        pattern = {
            'scenario': scenario,
            'scenario_description': config['description'],
            'duration': self.duration,
            'spawn_rate': spawn_rate,
            'seed': self.seed,
            'enable_emergency': self.enable_emergency,
            'generation_time': datetime.utcnow().isoformat(),
            'total_vehicles': len(events_list),
            'events': events_list  # ← KEY: 'events' not 'vehicles'
        }
        
        total = len(events_list)
        print(f"\nGenerated {total} vehicles:")
        for vtype, count in vehicle_counts.items():
            percentage = (count / total * 100) if total > 0 else 0
            emoji = {'car': '🚗', 'bus': '🚌', 'truck': '🚚', 'bike': '🏍️', 'emergency': '🚑'}
            print(f"  {emoji.get(vtype, '🚗')} {vtype.capitalize()}: {count} ({percentage:.1f}%)")
        
        return pattern
    
    def save_pattern(self, pattern, filename='traffic_pattern.json'):
        """Save traffic pattern to file"""
        filepath = Path(__file__).parent / filename
        with open(filepath, 'w') as f:
            json.dump(pattern, f, indent=2)
        
        print(f"\n✅ Traffic pattern saved to: {filepath}")
        print(f"   Total vehicles: {pattern['total_vehicles']}")
        print(f"   Duration: {pattern['duration']}s")
        print(f"   Scenario: {pattern['scenario']}")
        print(f"   Seed: {pattern['seed']}")
    
    def load_pattern(self, filename='traffic_pattern.json'):
        """Load traffic pattern from file"""
        filepath = Path(__file__).parent / filename
        if filepath.exists():
            with open(filepath, 'r') as f:
                pattern = json.load(f)
            print(f"✅ Traffic pattern loaded from: {filepath}")
            print(f"   Total vehicles: {pattern.get('total_vehicles', 0)}")
            return pattern
        else:
            print(f"❌ Pattern file not found: {filepath}")
            return None


# Command line interface
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate traffic patterns for simulation')
    parser.add_argument('--seed', type=int, default=42, help='Random seed (default: 42)')
    parser.add_argument('--duration', type=int, default=300, help='Duration in seconds (default: 300)')
    parser.add_argument('--scenario', type=str, default='moderate', 
                       choices=['light', 'moderate', 'heavy', 'rush_hour'],
                       help='Traffic scenario (default: moderate)')
    parser.add_argument('--output', type=str, default='traffic_pattern.json',
                       help='Output filename (default: traffic_pattern.json)')
    parser.add_argument('--no-emergency', action='store_true',
                       help='Disable emergency vehicles')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🚦 TRAFFIC PATTERN GENERATOR")
    print("=" * 60)
    print(f"Date/Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print(f"User: Raokarthik-max")
    print(f"\nParameters:")
    print(f"  Seed: {args.seed}")
    print(f"  Duration: {args.duration}s")
    print(f"  Scenario: {args.scenario}")
    print(f"  Emergency: {'DISABLED' if args.no_emergency else 'ENABLED'}")
    print(f"  Output: {args.output}")
    print("=" * 60)
    
    generator = TrafficPatternGenerator(
        seed=args.seed, 
        duration=args.duration,
        enable_emergency=not args.no_emergency
    )
    pattern = generator.generate_pattern(scenario=args.scenario)
    generator.save_pattern(pattern, filename=args.output)
    
    print("\n✅ Pattern generation complete!")
    print("   Both simulations will now use identical traffic!")