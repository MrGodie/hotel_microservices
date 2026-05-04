import requests

HABITACIONES_URL = "http://127.0.0.1:8001/habitaciones"
HUESPEDES_URL = "http://127.0.0.1:8002/huespedes"

def existe_huesped(huesped_id: int) -> bool:
    r = requests.get(f"{HUESPEDES_URL}/{huesped_id}")
    return r.status_code == 200

def obtener_habitacion(habitacion_id: int):
    r = requests.get(f"{HABITACIONES_URL}/{habitacion_id}")
    if r.status_code == 200:
        return r.json()
    return None