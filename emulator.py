import time
import requests
import math

# --- Настройка подключения ---
ACCESS_TOKEN = "WfF40O5ak7XjW629l8ho" # ЗАМЕНИТЕ НА СВОЙ ТОКЕН УСТРОЙСТВА!!
THINGSBOARD_URL = f"http://localhost:8080/api/v1/{ACCESS_TOKEN}/telemetry"

# --- Начальные параметры модели ПВУ ---
status_run = True            # Установка запущена
status_alarm = False         # Статус аварии
status_filter_dirty = False  # Статус фильтра (чистый/грязный)

t_outdoor = 15.0             # Температура на улице
t_setpoint = 22.0            # Уставка
t_supply = 16.5              # Температура приточного воздуха

filter_dp = 50.0             # Перепад давления на фильтре (Па)

damper_pos = 100.0           # Заслонка (%)

fan_supply_rpm = 1450        # Приточный вентилятор
fan_extract_rpm = 1400       # Вытяжной вентилятор

valve_heating = 0.0         # Клапан нагрева (%)
valve_cooling = 0.0          # Клапан охлаждения (%)

humidity = 55.0              # Влажность

iteration = 0

print("Эмулятор ПВ-установки запущен. Отправка данных в ThingsBoard...")

try:
    while True:
        iteration += 1

        time_factor = time.time()

        # Небольшие естественные колебания температуры
        temp_noise = 0.2 * math.sin(time_factor / 10)

        # Плавное приближение температуры к уставке
        t_supply += (t_setpoint - t_supply) * 0.1 + temp_noise

        if status_run:

            # Суточное изменение наружной температуры
            t_outdoor = 15.0 + 3.0 * math.sin(time_factor / 100)

            # Управление нагревом/охлаждением
            error = t_setpoint - t_supply

            if error > 0:
                valve_heating = min(100.0, error * 20.0)
                valve_cooling = 0.0
            else:
                valve_heating = 0.0
                valve_cooling = min(100.0, abs(error) * 20.0)

            # Обороты вентиляторов немного меняются
            fan_supply_rpm = int(1450 + 15 * math.sin(time_factor / 5))
            fan_extract_rpm = int(1400 + 12 * math.cos(time_factor / 5))

        # Постепенное загрязнение фильтра
        if status_run:
            filter_dp += 1

        # Предупреждение о загрязнении
        if filter_dp > 250:
            status_filter_dirty = True

        # Авария
        if filter_dp > 350:
            status_alarm = True
            status_run = False

            fan_supply_rpm = 0
            fan_extract_rpm = 0

            damper_pos = 0

            valve_heating = 0
            valve_cooling = 0

        payload = {
            "status_run": status_run,
            "status_alarm": status_alarm,
            "status_filter_dirty": status_filter_dirty,

            "t_outdoor": round(t_outdoor, 2),
            "t_setpoint": round(t_setpoint, 2),
            "t_supply": round(t_supply, 2),

            "filter_dp": round(filter_dp, 2),

            "damper_pos": damper_pos if status_run else 0,

            "fan_supply_rpm": fan_supply_rpm if status_run else 0,
            "fan_extract_rpm": fan_extract_rpm if status_run else 0,

            "valve_heating": round(valve_heating, 2) if status_run else 0,
            "valve_cooling": round(valve_cooling, 2) if status_run else 0,

            "humidity": round(humidity + math.sin(time_factor / 20), 1)
        }

        try:
            response = requests.post(
                THINGSBOARD_URL,
                json=payload,
                timeout=2
            )

            if response.status_code == 200:
                print(
                    f"[Шаг {iteration}] "
                    f"Tпр={payload['t_supply']}°C | "
                    f"Нагрев={payload['valve_heating']}% | "
                    f"Охлаждение={payload['valve_cooling']}% | "
                    f"dP={payload['filter_dp']} Па"
                )
            else:
                print(f"Ошибка ThingsBoard: {response.status_code}")

        except requests.exceptions.RequestException as e:
            print(f"Ошибка сети: {e}")

        time.sleep(2)

except KeyboardInterrupt:
    print("\nЭмулятор остановлен пользователем.")