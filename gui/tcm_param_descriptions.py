"""
Descriptions (tooltips) for TCM-X107 parameters.

Keys match the parameter keys used in gui/tcm_settings.py.
Values are dicts with 'en' and 'ru' translations.
"""

from __future__ import annotations


PARAM_DESCRIPTIONS: dict[str, dict[str, str]] = {
    # --- System / Status ---
    "model": {
        "en": "TCM-X107 model identification.",
        "ru": "Идентификация модели терморегулятора TCM-X107.",
    },
    "info": {
        "en": "Full instrument status string (21 bits + fault text).",
        "ru": "Полная строка статуса прибора (21 бит + текст неисправности).",
    },
    # --- Telemetry ---
    "actual_temp": {
        "en": "Actual measured temperature of the control target (°C).",
        "ru": "Измеренная фактическая температура объекта управления (°C).",
    },
    "actual_voltage": {
        "en": "Actual TEC output voltage (V).",
        "ru": "Фактическое выходное напряжение ТЭС (В).",
    },
    "actual_current": {
        "en": "Actual TEC output current (A).",
        "ru": "Фактический ток выхода ТЭС (А).",
    },
    "set_voltage": {
        "en": "PID-calculated ideal output voltage (V).",
        "ru": "Идеальное выходное напряжение, рассчитанное ПИД-регулятором (В).",
    },
    "set_temp": {
        "en": "Calculated setpoint. Moves toward Adjust Temperature at Ramp Speed.",
        "ru": "Расчётная уставка. Двигается к целевой температуре со скоростью рампы.",
    },
    # --- Output control ---
    "sw": {
        "en": "User output switch: 0 = OFF, 1 = ON.",
        "ru": "Пользовательский выключатель выхода: 0 = ВЫКЛ, 1 = ВКЛ.",
    },
    "oe": {
        "en": "Actual amplifier output state: 0 = Disabled, 1 = Enabled. Read-only.",
        "ru": "Фактическое состояние усилителя: 0 = ВЫКЛ, 1 = ВКЛ. Только для чтения.",
    },
    "mode": {
        "en": "Control mode: 0 = Cooler, 1 = Heater, 2 = Bidirectional. Write only when output is OFF.",
        "ru": "Режим управления: 0 = Охлаждение, 1 = Нагрев, 2 = Двунаправленный. "
              "Запись только при выключенном выходе.",
    },
    "max_v": {
        "en": "Max |output voltage| (V). Write only when output is OFF. Must be ≤ OVP threshold − 1 V.",
        "ru": "Максимальное |выходное напряжение| (В). Запись только при выключенном выходе. "
              f"Должно быть ≤ порога ОВП − 1 В.",
    },
    "cool_v_ratio": {
        "en": "Cooling voltage divider. <1 reduces cooling, >1 reduces heating.",
        "ru": "Делитель охлаждающего напряжения. <1 уменьшает охлаждение, >1 уменьшает нагрев.",
    },
    # --- Setpoint / Ramp ---
    "adjust_temp": {
        "en": "User target temperature (°C). Limited by Min/Max Set Temperature.",
        "ru": "Целевая температура пользователя (°C). Ограничена мин./макс. уставкой.",
    },
    "ramp_speed": {
        "en": "Setpoint change speed (°C/s). Limits how fast the setpoint moves toward target.",
        "ru": "Скорость изменения уставки (°C/c). Ограничивает скорость движения уставки к цели.",
    },
    "max_set_temp": {
        "en": "Upper limit for Adjust Temperature (°C). Prevents exceeding safe range.",
        "ru": "Верхний предел целевой температуры (°C). Предотвращает выход за безопасный диапазон.",
    },
    "min_set_temp": {
        "en": "Lower limit for Adjust Temperature (°C). Prevents exceeding safe range.",
        "ru": "Нижний предел целевой температуры (°C). Предотвращает выход за безопасный диапазон.",
    },
    "step_temp": {
        "en": "Step value for knob/button adjustment of Adjust Temperature.",
        "ru": "Шаг изменения целевой температуры при вращении ручки/нажатии кнопки.",
    },
    "decimal_digits": {
        "en": "Number of decimal digits shown on the instrument display.",
        "ru": "Количество знаков после запятой на дисплее прибора.",
    },
    # --- Sensor / Calibration ---
    "temp_sensor": {
        "en": "Sensor type: 0 = NTC thermistor, 1 = PT platinum resistance.",
        "ru": "Тип датчика: 0 = термистор NTC, 1 = платиновое сопротивление PT.",
    },
    "sensor_offset": {
        "en": "Offset added to measured temperature for one-point calibration (°C).",
        "ru": "Смещение, добавляемое к измеренной температуре для калибровки в одной точке (°C).",
    },
    "r0": {
        "en": "Reference resistance. NTC: resistance at 25 °C (kΩ). PT1000 → 1, PT10000 → 10.",
        "ru": "Опорное сопротивление. NTC: сопротивление при 25 °C (кОм). PT1000 → 1, PT10000 → 10.",
    },
    "rs": {
        "en": "Reference resistor for selected sensor interface pins.",
        "ru": "Опорный резистор для выбранных контактов интерфейса датчика.",
    },
    "ntc_cal": {
        "en": "NTC calibration formula: 0 = Exponential (Beta), 1 = Steinhart–Hart.",
        "ru": "Формула калибровки NTC: 0 = экспоненциальная (Beta), 1 = Стейнхарт–Харт.",
    },
    "ntc_beta": {
        "en": "NTC Beta constant for exponential equation (e.g. 3950).",
        "ru": "Константа Beta NTC для экспоненциального уравнения (например, 3950).",
    },
    "ntc_c1": {
        "en": "Steinhart–Hart C1 coefficient (used when NTCCAL=1).",
        "ru": "Коэффициент C1 уравнения Стейнхарт–Харт (используется при NTCCAL=1).",
    },
    "ntc_c2": {
        "en": "Steinhart–Hart C2 coefficient.",
        "ru": "Коэффициент C2 уравнения Стейнхарт–Харт.",
    },
    "ntc_c3": {
        "en": "Steinhart–Hart C3 coefficient.",
        "ru": "Коэффициент C3 уравнения Стейнхарт–Харт.",
    },
    "ptc_a": {
        "en": "PT equation C1 coefficient.",
        "ru": "Коэффициент C1 уравнения для платинового сопротивления.",
    },
    "ptc_b": {
        "en": "PT equation C2 coefficient.",
        "ru": "Коэффициент C2 уравнения для платинового сопротивления.",
    },
    # --- PID ---
    "pid_type": {
        "en": "Regulator type: 0 = P, 1 = PI, 2 = PID.",
        "ru": "Тип регулятора: 0 = P, 1 = PI, 2 = PID.",
    },
    "pid_p": {
        "en": "Proportional coefficient P.",
        "ru": "Пропорциональный коэффициент P.",
    },
    "pid_ti": {
        "en": "Integration time (s).",
        "ru": "Время интегрирования (с).",
    },
    "pid_td": {
        "en": "Differentiation time (s).",
        "ru": "Время дифференцирования (с).",
    },
    "ctrl_interval": {
        "en": "Control interval (ms).",
        "ru": "Интервал управления (мс).",
    },
    "pid_cal": {
        "en": "PID algorithm: 0 = Positional, 1 = Incremental, 2 = Max + Out, 3 = Max - Out, 4 = Auto Tune.",
        "ru": "Алгоритм ПИД: 0 = Позиционный, 1 = Инкрементальный, 2 = Max + Out, 3 = Max - Out, 4 = Авто тюнинг.",
    },
    "tune_status": {
        "en": "Auto Tune progress (%). 100 = completed.",
        "ru": "Прогресс авто тюнинга (%). 100 = завершён.",
    },
    "pid_window": {
        "en": "Bang–Bang window (°C).",
        "ru": "Окно срабатывания по границе (°C).",
    },
    "pid_acc_window": {
        "en": "Variable-speed integration window (°C).",
        "ru": "Окно переменной скорости интегрирования (°C).",
    },
    # --- Protections ---
    "rto_cef": {
        "en": "Sensor open-circuit flag: 0 = Error, 1 = OK, 2 = Disabled.",
        "ru": "Флаг обрыва датчика: 0 = Ошибка, 1 = Норма, 2 = Отключено.",
    },
    "rto_cpe": {
        "en": "Sensor open-circuit protection enable.",
        "ru": "Разрешение защиты от обрыва датчика.",
    },
    "rto_cplt": {
        "en": "Low temperature protection threshold (°C).",
        "ru": "Нижний порог защиты по температуре (°C).",
    },
    "rto_cpht": {
        "en": "High temperature protection threshold (°C).",
        "ru": "Верхний порог защиты по температуре (°C).",
    },
    "ovpe": {
        "en": "Overvoltage protection enable.",
        "ru": "Разрешение защиты от перенапряжения.",
    },
    "adjust_ovpv": {
        "en": "OVP threshold (V). It is set to 0.5 V below the external voltage source. Write only when output is OFF.",
        "ru": "Порог OVP (В). Задается на 0,5 В ниже внешнего источника напряжения. "
              "Запись только при выключенном выходе.",
    },
    "ovpf": {
        "en": "OVP flag.",
        "ru": "Флаг защиты от перенапряжения.",
    },
    "ovpv": {
        "en": "OVP voltage (V). Read-only.",
        "ru": "Действующий порог защиты от перенапряжения (В). Только для чтения.",
    },
    "actual_sys_voltage": {
        "en": "External supply voltage (V). Read-only.",
        "ru": "Внешнее напряжение питания (В). Только для чтения.",
    },
    # --- Memory ---
    "mem_wp": {
        "en": "Memory write protect: 0 = save allowed, 1 = forbidden. \n"
              "For advanced users: after saving all parameters, enable to prevent accidental overwrites.",
        "ru": "Защита памяти от записи: 0 = сохранение разрешено, 1 = запрещено. \n"
              "Для продвинутых пользователей: после сохранения всех параметров рекомендуется включить, \n"
              "чтобы предотвратить случайную перезапись последнего сохранённого значения.",
    },
    # --- OCP ---
    "adjust_ocpc": {
        "en": "Adjustable OCP threshold (A). Write only when output is OFF.",
        "ru": "Регулируемый порог защиты от перегрузки по току (А). Запись только при выключенном выходе.",
    },
    "ocpc": {
        "en": "Effective OCP threshold (A). Read-only.",
        "ru": "Действующий порог защиты от перегрузки по току (А). Только для чтения.",
    },
    "ocef": {
        "en": "Overcurrent flag: 0 = Error, 1 = OK, 2 = Disabled.",
        "ru": "Флаг защиты от перегрузки по току: 0 = Ошибка, 1 = Норма, 2 = Отключено.",
    },
    "ocle": {
        "en": "Current limiting enable.",
        "ru": "Разрешение токоограничения.",
    },
    "oclc": {
        "en": "Current limit level (A). Read-only.",
        "ru": "Уровень ограничения тока (А). Только для чтения.",
    },
    # --- OTP ---
    "otpe": {
        "en": "Object over-temperature protection enable.",
        "ru": "Разрешение защиты от перегрева объекта.",
    },
    "otp_mode": {
        "en": "OTP mode:\n"
              "1. Position: Low = Low Threshold; High = High Threshold\n"
              "2. Range: Low = Adjust Temp - Low Threshold; High = Adjust Temp + High Threshold\n"
              "3. Low Pos & High Range: Low = Low Threshold; High = Adjust Temp + High Threshold\n"
              "4. Low Range & High Pos: Low = Adjust Temp - Low Threshold; High = High Threshold",
        "ru": "Режим защиты от перегрева:\n"
              "1. Позиционный: Низ = Нижний порог; Выс = Верхний порог\n"
              "2. Диапазонный: Низ = Т_уставки - Нижний порог; Выс = Т_уставки + Верхний порог\n"
              "3. Поз. Низ / Диап. Выс: Низ = Нижний порог; Выс = Т_уставки + Верхний порог\n"
              "4. Диап. Низ / Поз. Выс: Низ = Т_уставки - Нижний порог; Выс = Верхний порог",
    },
    "otp_lt": {
        "en": "OTP lower threshold (°C).",
        "ru": "Нижний порог защиты от перегрева (°C).",
    },
    "otp_ht": {
        "en": "OTP upper threshold (°C).",
        "ru": "Верхний порог защиты от перегрева (°C).",
    },
    "otp_hyst": {
        "en": "OTP hysteresis (°C).",
        "ru": "Гистерезис защиты от перегрева (°C).",
    },
    "otpf": {
        "en": "OTP flag: 0 = Error, 1 = OK, 2 = Disabled.",
        "ru": "Флаг защиты от перегрева: 0 = Ошибка, 1 = Норма, 2 = Отключено."
    },
    # --- Auto-recovery ---
    "are": {
        "en": "Auto-recovery enable.",
        "ru": "Разрешение автовосстановления.",
    },
    "max_ar": {
        "en": "Max auto-recoveries; 255 = unlimited.",
        "ru": "Макс. число автовосстановлений; 255 = без ограничений.",
    },
    "arcnt": {
        "en": "Number of auto-recoveries performed. Read-only.",
        "ru": "Число выполненных автовосстановлений. Только для чтения.",
    },
    "ar_delay": {
        "en": "Delay before auto-recovery (s).",
        "ru": "Задержка перед автовосстановлением (с).",
    },
    # --- Error status ---
    "ext_status": {
        "en": "External status: 0 = Error, 1 = OK, 2 = Disabled.",
        "ru": "Внешний статус: 0 = Ошибка, 1 = Норма, 2 = Отключено.",
    },
    "error_log": {
        "en": "Error log since power-on, 8-bit bitmask.",
        "ru": "Журнал ошибок с момента включения, 8-битная маска.",
    },
    "error_status": {
        "en": "Current error status, 8-bit bitmask.",
        "ru": "Текущий статус ошибок, 8-битная маска.",
    },
    "error_mask": {
        "en": "Error mask for auto-recovery eligibility, 8-bit bitmask.",
        "ru": "Маска ошибок для автовосстановления, 8-битная маска.",
    },
}


def get_description(key: str, language: str = "en") -> str:
    """Return the tooltip text for a parameter key in the given language."""
    entry = PARAM_DESCRIPTIONS.get(key)
    if entry is None:
        return ""
    return entry.get(language, entry.get("en", ""))
