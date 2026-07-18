import requests

ACCESS_TOKEN = "WfF40O5ak7XjW629l8ho"
THINGSBOARD_URL = f"http://localhost:8080/api/v1/{ACCESS_TOKEN}/telemetry"

payload = {
    "status_run": False,
    "status_alarm": False,
    "status_filter_dirty": False,

    "t_outdoor": 0,
    "t_setpoint": 0,
    "t_supply": 0,

    "filter_dp": 0,

    "damper_pos": 0,

    "fan_supply_rpm": 0,
    "fan_extract_rpm": 0,

    "valve_heating": 0,
    "valve_cooling": 0,

    "humidity": 0
}

try:
    response = requests.post(
        THINGSBOARD_URL,
        json=payload,
        timeout=2
    )

    if response.status_code == 200:
        print("Состояние установки успешно сброшено.")
    else:
        print(f"Ошибка ThingsBoard: {response.status_code}")

except requests.exceptions.RequestException as e:
    print(f"Ошибка сети: {e}")