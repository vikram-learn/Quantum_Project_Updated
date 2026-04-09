from flask import Flask, render_template
from flask_socketio import SocketIO
import time
import random
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = 'aquaspec_secret!'
socketio = SocketIO(app, cors_allowed_origins="*")

thread = None
thread_lock = threading.Lock()

def background_telemetry_thread():
    """Generates dummy telemetry data."""
    lat, lon = 26.9530, 75.8460 
    
    while True:
        socketio.sleep(1)
        lat += random.uniform(-0.0001, 0.0001)
        lon += random.uniform(-0.0001, 0.0001)
        spectral_data = [random.uniform(10, 100) for _ in range(18)]
        
        payload = {
            "telemetry": {
                "latitude": round(lat, 6),
                "longitude": round(lon, 6),
                "battery": round(random.uniform(40, 100), 1),
                "status": "Mission Mode"
            },
            "ai_prediction": {
                "class": random.choice(["Clean Water", "Plastic Detected", "High Chlorophyll"]),
                "confidence": round(random.uniform(75.0, 99.9), 1)
            },
            "spectral_bands": spectral_data
        }
        socketio.emit('update_data', payload)

# --- FLASK ROUTES FOR SEPARATE PAGES ---
@app.route('/')
def index():
    return render_template('index.html', active_page='home')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html', active_page='dashboard')

@app.route('/map')
def map_view():
    return render_template('map.html', active_page='map')

@app.route('/control')
def control():
    return render_template('control.html', active_page='control')

@socketio.on('connect')
def test_connect():
    global thread
    with thread_lock:
        if thread is None:
            thread = socketio.start_background_task(background_telemetry_thread)
    print("Client Connected.")

@socketio.on('robot_command')
def handle_command(data):
    print(f"Command received: {data['cmd']}")

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)