"""
Smart Traffic Analysis & Automation - Flask Web Application
Author: Raokarthik-max
Date: 2025-10-28 21:49:40 UTC
Description: Web-based traffic simulation platform with AI adaptive signals
"""

from flask import Flask, render_template, jsonify, request, send_from_directory
from flask_cors import CORS
from pathlib import Path
import subprocess
import sys
import json
import time
import random
import os
import signal
from datetime import datetime

# ✅ USE TRAFFIC GENERATOR
from traffic_generator import TrafficPatternGenerator

app = Flask(__name__, 
            static_folder='static',
            template_folder='static')
CORS(app)

# Configuration
BASE_DIR = Path(__file__).parent
METRICS_DIR = BASE_DIR
TRAFFIC_PATTERN_FILE = BASE_DIR / 'traffic_pattern.json'
HISTORY_FILE = BASE_DIR / 'session_history.json'

# Global process handles
normal_process = None
ai_process = None

# ============================================================================
# STARTUP BANNER
# ============================================================================
def print_banner():
    """Print application startup banner"""
    banner = """
======================================================================
🚦 SMART TRAFFIC ANALYSIS & AUTOMATION
======================================================================
Started: {timestamp} UTC
User: Raokarthik-max

Server starting...
Navigate to: http://localhost:5000

Features:
   • Synchronized traffic patterns (traffic_generator.py)
   • ML-powered adaptive signal timing (2-15s range)
   • Real-time performance metrics
   • Manual override controls
   • Session history tracking
======================================================================
    """.format(timestamp=datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'))
    print(banner)

# ============================================================================
# TRAFFIC PATTERN GENERATION
# ============================================================================
def generate_traffic_pattern(scenario='moderate', duration=300, enable_emergency=True):
    """
    Generate synchronized traffic pattern using TrafficPatternGenerator
    """
    print('============================================================')
    print('🚦 Generating synchronized traffic pattern...')
    print(f'Date/Time: {datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")} UTC')
    print(f'User: Raokarthik-max')
    
    seed = random.randint(1000, 9999)
    
    print(f'   Scenario: {scenario}')
    print(f'   Duration: {duration}s')
    print(f'   Seed: {seed}')
    print(f'   Using: TrafficPatternGenerator')
    
    # Use TrafficPatternGenerator
    generator = TrafficPatternGenerator(seed=seed, duration=duration, enable_emergency=enable_emergency)
    pattern = generator.generate_pattern(scenario=scenario)
    
    # Save pattern
    generator.save_pattern(pattern, filename='traffic_pattern.json')
    
    print(f'✅ Pattern generation complete!')
    print(f'   Total vehicles: {pattern["total_vehicles"]}')
    print(f'   Spawn rate: {pattern["spawn_rate"]}s')
    print('============================================================')
    
    return pattern

# ============================================================================
# SESSION HISTORY MANAGEMENT
# ============================================================================
def load_history():
    """Load session history from file"""
    try:
        if HISTORY_FILE.exists():
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        return []
    except Exception as e:
        print(f"Error loading history: {e}")
        return []

def save_history(history):
    """Save session history to file"""
    try:
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        print(f"Error saving history: {e}")

def add_to_history(session_data):
    """Add a completed session to history"""
    history = load_history()
    history.insert(0, session_data)
    
    if len(history) > 50:
        history = history[:50]
    
    save_history(history)

# ============================================================================
# METRICS READING
# ============================================================================
def read_metrics(filename):
    """Read metrics from JSON file with retry logic"""
    filepath = METRICS_DIR / filename
    
    if not filepath.exists():
        return {}
    
    max_retries = 3
    retry_delay = 0.05
    
    for attempt in range(max_retries):
        try:
            if filepath.stat().st_size == 0:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                return {}
            
            with open(filepath, 'r') as f:
                content = f.read()
                
            if content.strip():
                return json.loads(content)
            else:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                return {}
                
        except json.JSONDecodeError:
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                continue
            return {}
            
        except (IOError, PermissionError):
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                continue
            return {}
            
        except Exception as e:
            if attempt == max_retries - 1:
                print(f"Error reading {filename}: {e}")
            return {}
    
    return {}

# ============================================================================
# PROCESS MANAGEMENT
# ============================================================================
def stop_simulations():
    """Stop both simulation processes"""
    global normal_process, ai_process
    
    stopped = []
    
    if normal_process:
        try:
            if sys.platform == 'win32':
                normal_process.send_signal(signal.CTRL_BREAK_EVENT)
            else:
                normal_process.terminate()
            normal_process.wait(timeout=5)
            stopped.append('normal')
            print("Normal simulation stopped")
        except Exception as e:
            print(f"Error stopping normal simulation: {e}")
        finally:
            normal_process = None
    
    if ai_process:
        try:
            if sys.platform == 'win32':
                ai_process.send_signal(signal.CTRL_BREAK_EVENT)
            else:
                ai_process.terminate()
            ai_process.wait(timeout=5)
            stopped.append('ai')
            print("AI simulation stopped")
        except Exception as e:
            print(f"Error stopping AI simulation: {e}")
        finally:
            ai_process = None
    
    return stopped

# ============================================================================
# FLASK ROUTES
# ============================================================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/css/<path:filename>')
def serve_css(filename):
    return send_from_directory('static/css', filename)

@app.route('/js/<path:filename>')
def serve_js(filename):
    return send_from_directory('static/js', filename)

@app.route('/images/<path:filename>')
def serve_images(filename):
    return send_from_directory('images', filename)

@app.route('/api/health')
def health():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'simulations_running': {
            'normal': normal_process is not None and normal_process.poll() is None,
            'ai': ai_process is not None and ai_process.poll() is None
        }
    })

@app.route('/api/start', methods=['POST'])
def start_simulations():
    """Start both simulations with synchronized traffic"""
    global normal_process, ai_process
    
    try:
        try:
            data = request.get_json(force=True, silent=True) or {}
        except:
            data = {}
        
        scenario = data.get('scenario', 'moderate')
        enable_emergency = data.get('enable_emergency', True)
        
        print(f'\n🚦 Starting simulations...')
        print(f'   Scenario: {scenario}')
        print(f'   Emergency: {"ENABLED" if enable_emergency else "DISABLED"}')
        print(f'   Time: {datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")} UTC')
        
        # Stop existing
        stop_simulations()
        
        # Delete old pattern
        if TRAFFIC_PATTERN_FILE.exists():
            try:
                os.remove(TRAFFIC_PATTERN_FILE)
                print(f'   Deleted old pattern')
            except Exception as e:
                print(f'   Warning: {e}')
        
        # Generate pattern
        pattern = generate_traffic_pattern(
            scenario=scenario, 
            duration=300,
            enable_emergency=enable_emergency
        )
        
        # Verify
        if not TRAFFIC_PATTERN_FILE.exists():
            raise Exception("Failed to create traffic pattern")
        
        print(f'\n📋 Pattern verified:')
        print(f'   File: {TRAFFIC_PATTERN_FILE}')
        print(f'   Size: {TRAFFIC_PATTERN_FILE.stat().st_size} bytes')
        print(f'   Events: {pattern["total_vehicles"]}')
        
        # Start simulations
        normal_cmd = [sys.executable, 'main_normal_web.py']
        normal_process = subprocess.Popen(
            normal_cmd,
            stdout=open('log_normal.txt', 'w'),
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
        )
        print(f"\n🚗 Normal simulation started (PID: {normal_process.pid})")
        
        ai_cmd = [sys.executable, 'main_ai_web.py']
        ai_process = subprocess.Popen(
            ai_cmd,
            stdout=open('log_ai.txt', 'w'),
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
        )
        print(f"🤖 AI simulation started (PID: {ai_process.pid})")
        
        time.sleep(2)
        
        print(f"✅ Simulations started successfully\n")
        
        return jsonify({
            'status': 'success',
            'message': 'Simulations started',
            'scenario': scenario,
            'scenario_description': pattern.get('scenario_description', ''),
            'total_vehicles': pattern['total_vehicles'],
            'duration': pattern['duration'],
            'seed': pattern['seed'],
            'spawn_rate': pattern['spawn_rate'],
            'emergency_enabled': enable_emergency,
            'normal_pid': normal_process.pid,
            'ai_pid': ai_process.pid,
            'timestamp': datetime.utcnow().isoformat()
        })
        
    except Exception as e:
        print(f'❌ Error: {e}')
        import traceback
        traceback.print_exc()
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/stop', methods=['POST'])
def stop():
    try:
        stopped = stop_simulations()
        
        normal_metrics = read_metrics('metrics_normal.json')
        ai_metrics = read_metrics('metrics_ai.json')
        
        if normal_metrics and ai_metrics:
            session_data = {
                'timestamp': datetime.utcnow().isoformat(),
                'scenario': normal_metrics.get('scenario', 'unknown'),
                'duration': normal_metrics.get('time_elapsed', 0),
                'normal': {
                    'total_crossed': normal_metrics.get('total_crossed', 0),
                    'avg_wait': normal_metrics.get('avg_wait', 0)
                },
                'ai': {
                    'total_crossed': ai_metrics.get('total_crossed', 0),
                    'avg_wait': ai_metrics.get('avg_wait', 0)
                }
            }
            add_to_history(session_data)
        
        return jsonify({
            'status': 'success',
            'message': f'Stopped: {", ".join(stopped)}',
            'stopped': stopped
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/metrics')
def get_metrics():
    try:
        normal = read_metrics('metrics_normal.json')
        ai = read_metrics('metrics_ai.json')
        
        return jsonify({
            'status': 'success',
            'normal': normal,
            'ai': ai,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/frames')
def get_frames():
    try:
        normal_frame = read_metrics('frame_normal.json')
        ai_frame = read_metrics('frame_ai.json')
        
        return jsonify({
            'status': 'success',
            'normal': normal_frame,
            'ai': ai_frame
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/override', methods=['POST'])
def manual_override():
    try:
        data = request.json
        leg = data.get('leg')
        state = data.get('state')
        
        if leg is None or state is None:
            return jsonify({
                'status': 'error',
                'message': 'Missing leg or state'
            }), 400
        
        override_file = BASE_DIR / 'override_normal.json'
        override_data = {
            'leg': leg,
            'state': state,
            'timestamp': time.time()
        }
        
        with open(override_file, 'w') as f:
            json.dump(override_data, f)
        
        print(f"Override: Leg {leg} -> {state}")
        
        return jsonify({
            'status': 'success',
            'message': f'Override: Leg {leg} -> {state}'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/history')
def get_history():
    try:
        history = load_history()
        return jsonify({
            'status': 'success',
            'history': history,
            'count': len(history)
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/history/clear', methods=['POST'])
def clear_history():
    try:
        save_history([])
        return jsonify({
            'status': 'success',
            'message': 'History cleared'
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/api/export/<format>')
def export_data(format):
    try:
        normal = read_metrics('metrics_normal.json')
        ai = read_metrics('metrics_ai.json')
        
        if format == 'json':
            return jsonify({
                'export_time': datetime.utcnow().isoformat(),
                'normal': normal,
                'ai': ai
            })
        
        elif format == 'csv':
            csv_lines = [
                'Metric,Fixed Timer,AI Adaptive',
                f'Time Elapsed,{normal.get("time_elapsed", 0)},{ai.get("time_elapsed", 0)}',
                f'Total Vehicles,{normal.get("total_vehicles", 0)},{ai.get("total_vehicles", 0)}',
                f'Vehicles Crossed,{normal.get("total_crossed", 0)},{ai.get("total_crossed", 0)}',
                f'Average Wait Time,{normal.get("avg_wait", 0)},{ai.get("avg_wait", 0)}'
            ]
            
            return '\n'.join(csv_lines), 200, {
                'Content-Type': 'text/csv',
                'Content-Disposition': f'attachment; filename=traffic_metrics_{int(time.time())}.csv'
            }
        
        else:
            return jsonify({
                'status': 'error',
                'message': 'Invalid format'
            }), 400
            
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

# ============================================================================
# MAIN
# ============================================================================
if __name__ == '__main__':
    print_banner()
    
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    os.makedirs('images', exist_ok=True)
    
    try:
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True,
            use_reloader=True
        )
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down...")
        stop_simulations()
        print("✅ Stopped")