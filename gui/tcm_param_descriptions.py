"""
Descriptions (tooltips) for TCM-X107 parameters.

Keys match the parameter keys used in gui/tcm_settings.py.
Values are dicts with 'en' and 'ru' translations.
"""

from __future__ import annotations


PARAM_DESCRIPTIONS: dict[str, dict[str, str]] = {
    # --- System / Status ---
    "model": {
        "en": "TCM-X107 model identification.\nShows the connected thermostat/controller model name.\nRead-only.",
        "ru": ("Идентификация модели терморегулятора TCM-X107.\nПоказывает модель подключённого "
               "терморегулятора.\nТолько для чтения."),
    },
    "info": {
        "en": ("Full instrument status string (21 bits + fault text).\nSummary of the controller state and any "
               "active faults.\nRead-only."),
        "ru": ("Полная строка статуса прибора (21 бит + текст неисправности).\nКраткое состояние контроллера и "
               "активные неисправности.\nТолько для чтения."),
    },
    # --- Telemetry ---
    "actual_temp": {
        "en": ("Actual measured temperature of the control target (°C).\nThe real-time temperature read by the "
               "connected temperature sensor.\nRead-only."),
        "ru": ("Измеренная фактическая температура объекта управления (°C).\nРеальная температура, показываемая "
               "подключённым датчиком.\nТолько для чтения."),
    },
    "actual_voltage": {
        "en": ("Actual TEC output voltage (V).\nPositive = cooling (TEC+ > TEC−); negative = heating "
               "(TEC− > TEC+).\nRead-only."),
        "ru": ("Фактическое выходное напряжение ТЭС (В).\nПоложительное = охлаждение (TEC+ > TEC−); "
               "отрицательное = нагрев (TEC− > TEC+).\nТолько для чтения."),
    },
    "actual_current": {
        "en": ("Actual TEC output current (A).\nAbsolute value of the current flowing through the TEC or "
               "actuator.\nRead-only."),
        "ru": ("Фактический ток выхода ТЭС (А).\nАбсолютное значение тока, протекающего через ТЭС или "
               "исполнительный элемент.\nТолько для чтения."),
    },
    "set_voltage": {
        "en": ("PID-calculated ideal output voltage (V).\nThe voltage the PID controller would like to apply. "
               "Should be close to actual voltage.\nRead-only."),
        "ru": ("Идеальное выходное напряжение, рассчитанное ПИД-регулятором (В).\nНапряжение, которое ПИД хочет "
               "подать. Должно быть близким к фактическому.\nТолько для чтения."),
    },
    "set_temp": {
        "en": ("Calculated setpoint (°C).\nMoves toward Adjust Temperature at Ramp Speed. The Actual "
               "Temperature tracks this value.\nRead-only."),
        "ru": ("Расчётная уставка температуры (°C).\nДвигается к целевой температуре со скоростью рампы. "
               "Фактическая температура следует за этим значением.\nТолько для чтения."),
    },
    # --- Output control ---
    "sw": {
        "en": "User output switch: 0 = OFF, 1 = ON.\nTurns the thermostat output on/off if no error is present.",
        "ru": ("Пользовательский выключатель выхода: 0 = ВЫКЛ, 1 = ВКЛ.\nВключает/выключает выход термостата, "
               "если нет ошибок."),
    },
    "oe": {
        "en": ("Actual amplifier output state: 0 = Disabled, 1 = Enabled.\nShows whether power output is "
               "actually enabled. Even if SW is ON, errors can shut it off.\nRead-only."),
        "ru": ("Фактическое состояние усилителя: 0 = ВЫКЛ, 1 = ВКЛ.\nПоказывает, действительно ли включён "
               "силовой выход. Даже при SW=ON ошибки могут отключить выход.\nТолько для чтения."),
    },
    "mode": {
        "en": ("Control mode: 0 = Cooler, 1 = Heater, 2 = Bidirectional.\nCooler = cooling only; Heater = "
               "heating only; Bidirectional = both. \nWrite only when output is OFF."),
        "ru": ("Режим управления: 0 = Охлаждение, 1 = Нагрев, 2 = Двунаправленный.\nТолько охлаждение / только нагрев "
               "/ и то и другое. \nЗапись только при выключенном выходе."),
    },
    "max_v": {
        "en": ("Max |output voltage| (V).\nSafety limit for the TEC/actuator. Too high may damage the TEC; too "
               "low may reduce power. \nWrite only when output is OFF."),
        "ru": ("Максимальное |выходное напряжение| (В).\nПредохранительный лимит для ТЭС/исполнительного "
               "элемента. Слишком высокое может повредить ТЭС, слишком низкое — снизить мощность. \nЗапись только "
               "при выключенном выходе."),
    },
    "cool_v_ratio": {
        "en": ("Cooling voltage divider.\nRatio of max cooling voltage to max heating voltage. <1 reduces "
               "cooling, >1 reduces heating. \nUsually leave at default."),
        "ru": ("Делитель охлаждающего напряжения.\nОтношение макс. напряжения охлаждения к макс. напряжению "
               "нагрева. <1 уменьшает охлаждение, >1 уменьшает нагрев.\n Обычно оставляют по умолчанию."),
    },
    # --- Setpoint / Ramp ---
    "adjust_temp": {
        "en": ("User target temperature (°C).\nLimited by Min/Max Set Temperature. Changed immediately when set "
               "by the user."),
        "ru": ("Целевая температура пользователя (°C).\nОграничена мин./макс. уставкой. Меняется немедленно при "
               "установке пользователем."),
    },
    "ramp_speed": {
        "en": ("Setpoint change speed (°C/s).\nLimits how fast the working setpoint moves toward the target. "
               "Lower = smoother, slower changes."),
        "ru": ("Скорость изменения уставки (°C/с).\nОграничивает, как быстро рабочая уставка движется к цели. "
               "Меньше = плавнее и медленнее."),
    },
    "max_set_temp": {
        "en": ("Upper limit for Adjust Temperature (°C).\nPrevents the user from setting the target above the "
               "safe range."),
        "ru": "Верхний предел целевой температуры (°C).\nЗапрещает устанавливать цель выше безопасного диапазона.",
    },
    "min_set_temp": {
        "en": ("Lower limit for Adjust Temperature (°C).\nPrevents the user from setting the target below the "
               "safe range."),
        "ru": "Нижний предел целевой температуры (°C).\nЗапрещает устанавливать цель ниже безопасного диапазона.",
    },
    "step_temp": {
        "en": "Step value of Adjust Temperature.\nDoes not affect temperature control resolution.",
        "ru": "Шаг изменения целевой температуры.\nНе влияет на разрешение регулирования температуры.",
    },
    "decimal_digits": {
        "en": "Number of decimal digits shown.",
        "ru": "Количество знаков после запятой.",
    },
    # --- Sensor / Calibration ---
    "temp_sensor": {
        "en": ("Sensor type: 0 = NTC thermistor, 1 = PT platinum resistance.\nNTC = thermistor; PT = platinum "
               "resistance (RTD)."),
        "ru": ("Тип датчика: 0 = термистор NTC, 1 = платиновое сопротивление PT.\nNTC = термистор; "
               "PT = платиновый датчик сопротивления (RTD)."),
    },
    "sensor_offset": {
        "en": ("Offset added to measured temperature for one-point calibration (°C).\nCompensates manufacturing "
               "deviations. Not guaranteed to be accurate across the whole range."),
        "ru": ("Смещение, добавляемое к измеренной температуре для калибровки в одной точке (°C).\nКомпенсирует "
               "производственные отклонения. Не гарантирует точность на всём диапазоне."),
    },
    "r0": {
        "en": "Reference resistance.\nNTC: resistance of the thermistor at 25 °C (kΩ). PT1000 → 1, PT10000 → 10.",
        "ru": "Опорное сопротивление.\nNTC: сопротивление термистора при 25 °C (кОм). PT1000 → 1, PT10000 → 10.",
    },
    "rs": {
        "en": ("Reference resistor for selected sensor interface pins.\nDepends on which pins the sensor is "
               "connected to."),
        "ru": ("Опорный резистор для выбранных контактов интерфейса датчика.\nЗависит от того, к каким пинам "
               "подключён датчик."),
    },
    "ntc_cal": {
        "en": ("NTC calibration formula: 0 = Exponential (Beta), 1 = Steinhart–Hart.\nExponential is simpler; "
               "Steinhart–Hart is more accurate over a wide range."),
        "ru": ("Формула калибровки NTC: 0 = экспоненциальная (Beta), 1 = Стейнхарт–Харт.\nЭкспоненциальная "
               "проще; Стейнхарт–Харт точнее в широком диапазоне."),
    },
    "ntc_beta": {
        "en": ("NTC Beta constant for exponential equation (e.g. 3950).\nUsed only when NTC calibration formula "
               "= Exponential."),
        "ru": ("Константа Beta NTC для экспоненциального уравнения (например, 3950).\nИспользуется только когда "
               "формула NTC = экспоненциальная."),
    },
    "ntc_c1": {
        "en": "Steinhart–Hart C1 coefficient.\nUsed only when NTC calibration formula = Steinhart–Hart.",
        "ru": "Коэффициент C1 уравнения Стейнхарт–Харт.\nИспользуется только когда формула NTC = Стейнхарт–Харт.",
    },
    "ntc_c2": {
        "en": "Steinhart–Hart C2 coefficient.\nUsed only when NTC calibration formula = Steinhart–Hart.",
        "ru": "Коэффициент C2 уравнения Стейнхарт–Харт.\nИспользуется только когда формула NTC = Стейнхарт–Харт.",
    },
    "ntc_c3": {
        "en": "Steinhart–Hart C3 coefficient.\nUsed only when NTC calibration formula = Steinhart–Hart.",
        "ru": "Коэффициент C3 уравнения Стейнхарт–Харт.\nИспользуется только когда формула NTC = Стейнхарт–Харт.",
    },
    "ptc_a": {
        "en": "PT equation C1 coefficient.\nUsed when a platinum resistance sensor is selected.",
        "ru": "Коэффициент C1 уравнения для платинового сопротивления.\nИспользуется при выборе платинового датчика.",
    },
    "ptc_b": {
        "en": "PT equation C2 coefficient.\nUsed when a platinum resistance sensor is selected.",
        "ru": "Коэффициент C2 уравнения для платинового сопротивления.\nИспользуется при выборе платинового датчика.",
    },
    # --- PID ---
    "pid_type": {
        "en": ("Regulator type: 0 = P, 1 = PI, 2 = PID.\nPI or PID usually recommended; PID may reduce "
               "overshoot but is more noise-sensitive."),
        "ru": ("Тип регулятора: 0 = P, 1 = PI, 2 = PID.\nОбычно рекомендуются PI или PID; PID может уменьшить "
               "перерегулирование, но чувствительнее к шуму."),
    },
    "pid_p": {
        "en": ("Proportional coefficient P.\nHigher P speeds up response and reduces static error, but "
               "increases oscillation."),
        "ru": ("Пропорциональный коэффициент P.\nБольше P — быстрее отклик и меньше статическая ошибка, но "
               "больше колебаний."),
    },
    "pid_ti": {
        "en": "Integration time (s).\nLarger Ti reduces overshoot/oscillation, but slows elimination of static error.",
        "ru": ("Время интегрирования (с).\nБольше Ti — меньше перерегулирование/колебания, но медленнее "
               "устраняется статическая ошибка."),
    },
    "pid_td": {
        "en": ("Differentiation time (s).\nLarger Td reduces oscillation/overshoot, but makes control more "
               "sensitive to noise."),
        "ru": ("Время дифференцирования (с).\nБольше Td — меньше колебания/перерегулирование, но выше "
               "чувствительность к шуму."),
    },
    "ctrl_interval": {
        "en": "Control interval (ms).\nUsually use default; after Auto Tune, use the generated value.",
        "ru": ("Интервал управления (мс).\nОбычно используется значение по умолчанию; после Auto Tune — "
               "сгенерированное значение."),
    },
    "pid_cal": {
        "en": ("PID algorithm: 0 = Positional, 1 = Incremental, 2 = Max + Out, 3 = Max - Out, 4 = Auto "
               "Tune.\nAuto Tune measures system response and calculates PID parameters automatically.\n\n"
               "- Clicking 'Apply' writes Auto Tune and switches the output ON so tuning starts immediately.\n"
               "- Clicking 'Apply and Close' writes Auto Tune without switching the output ON; tuning starts "
               "when you switch the output ON in the main window."),
        "ru": ("Алгоритм ПИД: 0 = Позиционный, 1 = Инкрементальный, 2 = Max + Out, 3 = Max - Out, 4 = Авто "
               "тюнинг.\nАвто тюнинг измеряет отклик системы и автоматически рассчитывает параметры ПИД.\n\n"
               "- Кнопка 'Применить' записывает Авто тюнинг и включает выход, чтобы настройка началась сразу.\n"
               "- Кнопка 'Применить и закрыть' записывает Авто тюнинг без включения выхода; настройка начнётся, "
               "когда вы включите выход в главном окне."),
    },
    "tune_status": {
        "en": "Auto Tune progress (%).\n100 = completed. The output turns off automatically when done.",
        "ru": "Прогресс авто тюнинга (%).\n100 = завершён. Выход отключается автоматически по окончании.",
    },
    "pid_window": {
        "en": "Bang–Bang window (°C).\nWhen temperature difference exceeds this value, output runs at maximum voltage.",
        "ru": ("Окно срабатывания по границе (°C).\nКогда разница температур превышает это значение, выход "
               "работает на максимальном напряжении."),
    },
    "pid_acc_window": {
        "en": "Variable-speed integration window (°C).\nIncrease if slow oscillation persists around the setpoint.",
        "ru": ("Окно переменной скорости интегрирования (°C).\nУвеличьте, если вокруг уставки сохраняются "
               "медленные колебания."),
    },
    # --- Protections ---
    "rto_cef": {
        "en": ("Sensor open-circuit flag: 0 = Error, 1 = OK, 2 = Disabled.\nDetects disconnected or faulty "
               "temperature sensor.\nRead-only."),
        "ru": ("Флаг обрыва датчика: 0 = Ошибка, 1 = Норма, 2 = Отключено.\nОбнаруживает отключённый или "
               "неисправный датчик температуры.\nТолько для чтения."),
    },
    "rto_cpe": {
        "en": ("Sensor open-circuit protection enable.\nTurns off output if measured temperature goes outside "
               "the protection range."),
        "ru": ("Разрешение защиты от обрыва датчика.\nОтключает выход, если измеренная температура выходит за "
               "диапазон защиты."),
    },
    "rto_cplt": {
        "en": "Low temperature protection threshold (°C).\nTemperature below this is treated as abnormal/open sensor.",
        "ru": ("Нижний порог защиты по температуре (°C).\nТемпература ниже этого значения считается "
               "аномальной/обрывом датчика."),
    },
    "rto_cpht": {
        "en": "High temperature protection threshold (°C).\nTemperature above this is treated as abnormal/open sensor.",
        "ru": ("Верхний порог защиты по температуре (°C).\nТемпература выше этого значения считается "
               "аномальной/обрывом датчика."),
    },
    "ovpe": {
        "en": "Overvoltage protection enable.\nProtects TEC/actuator from excessive output voltage.",
        "ru": ("Разрешение защиты от перенапряжения.\nЗащищает ТЭС/исполнительный элемент от чрезмерного "
               "выходного напряжения."),
    },
    "adjust_ovpv": {
        "en": "OVP threshold (V).\nSet 0.5 V below the external voltage source. Write only when output is OFF.",
        "ru": ("Порог OVP (В).\nЗадаётся на 0,5 В ниже внешнего источника напряжения. Запись только при "
               "выключенном выходе."),
    },
    "ovpf": {
        "en": ("OVP flag: 0 = Error, 1 = OK, 2 = Disabled.\nLatched until next power-on to show that "
               "overvoltage occurred.\nRead-only."),
        "ru": ("Флаг защиты от перенапряжения: 0 = Ошибка, 1 = Норма, 2 = Отключено.\nСохраняется до следующего "
               "включения, показывая, что перенапряжение было.\nТолько для чтения."),
    },
    "ovpv": {
        "en": "OVP voltage (V).\nActual overvoltage protection threshold.\nRead-only.",
        "ru": ("Действующий порог защиты от перенапряжения (В).\nФактическое значение порога защиты от "
               "перенапряжения.\nТолько для чтения."),
    },
    "actual_sys_voltage": {
        "en": "External supply voltage (V).\nVoltage feeding the TCM-X107 module.\nRead-only.",
        "ru": "Внешнее напряжение питания (В).\nНапряжение, подаваемое на модуль TCM-X107.\nТолько для чтения.",
    },
    # --- Memory ---
    "mem_wp": {
        "en": ("Memory write protect: 0 = save allowed, 1 = forbidden. \nFor advanced users: after saving all "
               "parameters, enable to prevent accidental overwrites."),
        "ru": ("Защита памяти от записи: 0 = сохранение разрешено, 1 = запрещено. \nДля продвинутых "
               "пользователей: после сохранения всех параметров рекомендуется включить, \nчтобы предотвратить "
               "случайную перезапись последнего сохранённого значения."),
    },
    # --- OCP ---
    "adjust_ocpc": {
        "en": ("Adjustable OCP threshold (A).\nShould be slightly above max required current and below TEC max "
               "withstand current. \nWrite only when output is OFF."),
        "ru": ("Регулируемый порог защиты от перегрузки по току (А).\nДолжен быть немного выше макс. требуемого "
               "тока и ниже предельного тока ТЭС. \nЗапись только при выключенном выходе."),
    },
    "ocpc": {
        "en": "Effective OCP threshold (A).\nActual overcurrent protection threshold.\nRead-only.",
        "ru": ("Действующий порог защиты от перегрузки по току (А).\nФактический порог защиты от перегрузки по "
               "току.\nТолько для чтения."),
    },
    "ocef": {
        "en": ("Overcurrent flag: 0 = Error, 1 = OK, 2 = Disabled.\nLatched until next power-on to show that "
               "overcurrent occurred.\nRead-only."),
        "ru": ("Флаг защиты от перегрузки по току: 0 = Ошибка, 1 = Норма, 2 = Отключено.\nСохраняется до "
               "следующего включения, показывая, что перегрузка была.\nТолько для чтения."),
    },
    "ocle": {
        "en": "Current limiting enable.\nController tries to limit current before OCP trips.",
        "ru": "Разрешение токоограничения.\nКонтроллер пытается ограничить ток до срабатывания защиты от перегрузки.",
    },
    "oclc": {
        "en": ("Current limit level (A).\nTypically OCP threshold minus margin; controller tries to keep "
               "current below this value.\nRead-only."),
        "ru": ("Уровень ограничения тока (А).\nОбычно порог защиты минус запас; контроллер старается удерживать "
               "ток ниже этого значения.\nТолько для чтения."),
    },
    # --- OTP ---
    "otpe": {
        "en": ("Object over-temperature protection enable.\nTurns off output if target temperature exceeds the "
               "safe range."),
        "ru": ("Разрешение защиты от перегрева объекта.\nОтключает выход, если температура объекта выходит за "
               "безопасный диапазон."),
    },
    "otp_mode": {
        "en": "OTP mode: \n1. Position: Low = Low Threshold; High = High Threshold \n2. Range: Low = Adjust Temp - Low "
              "Threshold; High = Adjust Temp + High Threshold \n3. Low Pos & High Range: Low = Low Threshold; "
              "High = Adjust Temp + High Threshold \n4. Low Range & High Pos: Low = Adjust Temp - Low Threshold; "
              "High = High Threshold",
        "ru": ("Режим защиты от перегрева: \n1. Позиционный: Низ = Нижний порог; Выс = Верхний порог "
               "\n2. Диапазонный: Низ = Т_уставки - Нижний порог; Выс = Т_уставки + Верхний порог "
               "\n3. Поз. Низ / Диап. Выс: Низ = Нижний порог; Выс = Т_уставки + Верхний порог "
               "\n4. Диап. Низ / Поз. Выс: Низ = Т_уставки - Нижний порог; Выс = Верхний порог"),
    },
    "otp_lt": {
        "en": ("OTP lower threshold (°C).\nMeaning depends on OTP mode: fixed low limit or offset from target "
               "temperature."),
        "ru": ("Нижний порог защиты от перегрева (°C).\nЗначение зависит от режима OTP: фиксированный нижний "
               "предел или смещение от целевой температуры."),
    },
    "otp_ht": {
        "en": ("OTP upper threshold (°C).\nMeaning depends on OTP mode: fixed high limit or offset from target "
               "temperature."),
        "ru": ("Верхний порог защиты от перегрева (°C).\nЗначение зависит от режима OTP: фиксированный верхний "
               "предел или смещение от целевой температуры."),
    },
    "otp_hyst": {
        "en": ("OTP hysteresis (°C).\nAfter OTP trips, temperature must return inside the safe range by this "
               "amount before normal state is restored."),
        "ru": ("Гистерезис защиты от перегрева (°C).\nПосле срабатывания OTP температура должна вернуться "
               "внутрь диапазона на эту величину, чтобы восстановилось нормальное состояние."),
    },
    "otpf": {
        "en": "OTP flag: 0 = Error, 1 = OK, 2 = Disabled.",
        "ru": "Флаг защиты от перегрева: 0 = Ошибка, 1 = Норма, 2 = Отключено."
    },
    # --- Auto-recovery ---
    "are": {
        "en": ("Auto-recovery enable.\nIf enabled, output is restored automatically after OVP/OCP/OTP error "
               "disappears.\nOnly works when output switch is ON."),
        "ru": ("Разрешение автовосстановления.\nЕсли включено, выход восстанавливается автоматически после "
               "исчезновения ошибки OVP/OCP/OTP.\nРаботает только когда выключатель выхода включён."),
    },
    "max_ar": {
        "en": "Max auto-recoveries; 255 = unlimited.\nMaximum number of automatic recovery attempts.",
        "ru": ("Макс. число автовосстановлений; 255 = без ограничений.\nМаксимальное число попыток "
               "автоматического восстановления."),
    },
    "arcnt": {
        "en": "Number of auto-recoveries performed.\nIncreased by one each time the module auto-recovers.\nRead-only.",
        "ru": ("Число выполненных автовосстановлений.\nУвеличивается на единицу каждый раз, когда модуль "
               "автовостанавливается.\nТолько для чтения."),
    },
    "ar_delay": {
        "en": "Delay before auto-recovery (s).\nMinimum time from error occurrence before auto-recovery is allowed.",
        "ru": ("Задержка перед автовосстановлением (с).\nМинимальное время с момента ошибки до разрешения "
               "автовосстановления."),
    },
    # --- Error status ---
    "ext_status": {
        "en": ("External status: 0 = Error, 1 = OK, 2 = Disabled.\nRecords external causes: supply voltage "
               "problem, PCB over-temperature, external control = 0, external lock.\nRead-only."),
        "ru": ("Внешний статус: 0 = Ошибка, 1 = Норма, 2 = Отключено.\nФиксирует внешние причины: проблема "
               "напряжения питания, перегрев PCB, внешнее управление = 0, внешняя блокировка.\nТолько для чтения."),
    },
    "error_log": {
        "en": ("Error log since power-on, 8-bit bitmask.\n1 = normal, 0 = error. Bits: 0 External, 1 OVP, 2 OCP, "
               "3 OTP, 4 Sensor open.\nRead-only."),
        "ru": ("Журнал ошибок с момента включения, 8-битная маска.\n1 = норма, 0 = ошибка. Биты: 0 внешняя, 1 OVP, "
               "2 OCP, 3 OTP, 4 обрыв датчика.\nТолько для чтения."),
    },
    "error_status": {
        "en": ("Current error status, 8-bit bitmask.\n1 = normal, 0 = error. Bits: 0 External, 1 OVP, 2 OCP, 3 OTP, "
               "4 Sensor open.\nRead-only."),
        "ru": ("Текущий статус ошибок, 8-битная маска.\n1 = норма, 0 = ошибка. Биты: 0 внешняя, 1 OVP, 2 OCP, 3 OTP, "
               "4 обрыв датчика.\nТолько для чтения."),
    },
    "error_mask": {
        "en": ("Error mask for auto-recovery eligibility, 8-bit bitmask.\n1 = auto-recovery allowed, "
               "0 = auto-recovery not allowed for that error bit."),
        "ru": ("Маска ошибок для автовосстановления, 8-битная маска.\n1 = автовосстановление разрешено, "
               "0 = автовосстановление для этого бита запрещено."),
    },
}


def get_description(key: str, language: str = "en") -> str:
    """Return the tooltip text for a parameter key in the given language."""
    entry = PARAM_DESCRIPTIONS.get(key)
    if entry is None:
        return ""
    return entry.get(language, entry.get("en", ""))
