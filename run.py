# run.py
from app import create_app, socketio  # ✅ ahora importamos desde app/__init__.py

app, socketio = create_app()  # la función devuelve ambos objetos

if __name__ == "__main__":
    socketio.run(app, host="127.0.0.1", port=5000, debug=True)