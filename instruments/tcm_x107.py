"""
TCM-X107 temperature controller driver via virtual COM port (USB->RS-232).

Protocol (from communication dump):
  - each command ends with marker @0
  - query:   TC1:TCACTUALTEMP?      -> response: TC1:TCACTUALTEMP=24.06@0
  - write:   TC1:TCADJUSTTEMP=35    -> response: CMD:REPLY=1@0
  - all numbers use DOT as decimal separator
"""

from __future__ import annotations

import threading
import time
from typing import Optional

import serial

from config import TCM_PORT, TCM_BAUDRATE, TCM_TIMEOUT, TCM_WRITE_TIMEOUT


class TCMX107Error(Exception):
    pass


class TCMX107:
    def __init__(self, port: str = TCM_PORT, baudrate: int = TCM_BAUDRATE,
                 timeout: float = TCM_TIMEOUT, write_timeout: float = TCM_WRITE_TIMEOUT) -> None:
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.write_timeout = write_timeout
        self._ser: Optional[serial.Serial] = None
        self._lock = threading.Lock()
        self._connected = False

    # ------------------------------------------------------------------ #
    # Connect / disconnect
    # ------------------------------------------------------------------ #
    def connect(self) -> None:
        if self._connected:
            return
        try:
            self._ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=self.timeout,
                write_timeout=self.write_timeout,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
            )
            time.sleep(0.5)
            self._ser.reset_input_buffer()
            self._ser.reset_output_buffer()
            self._connected = True
        except serial.SerialException as exc:
            raise TCMX107Error(f"Failed to open port {self.port}: {exc}") from exc

    def disconnect(self) -> None:
        with self._lock:
            if self._ser is not None:
                try:
                    self._ser.close()
                except serial.SerialException:
                    pass
                self._ser = None
        self._connected = False

    @property
    def is_connected(self) -> bool:
        return self._connected

    # ------------------------------------------------------------------ #
    # Low-level communication
    # ------------------------------------------------------------------ #
    def _send(self, command: str) -> str:
        if not self._connected or self._ser is None:
            raise TCMX107Error("Instrument not connected")

        full = f"{command}@0\r"  # the character used as a line terminator is \r (CR), not \r\n (CRLF)
        data = full.encode("ascii", errors="ignore")

        with self._lock:
            try:
                self._ser.reset_output_buffer()
                self._ser.write(data)
                self._ser.flush()
                response = self._ser.read_until(b"@0", size=256)
            except serial.SerialException as exc:
                raise TCMX107Error(f"Communication error with instrument: {exc}") from exc

        if not response:
            raise TCMX107Error("Empty response from instrument (timeout)")

        text = response.decode("ascii", errors="ignore").strip()
        if text.endswith("@0"):
            text = text[:-2]
        # set command (contains '=', does not contain '?') expects CMD:REPLY=1
        if "=" in command and "?" not in command:
            if "REPLY=1" not in text:
                raise TCMX107Error(
                    f"Expected REPLY=1 for command '{command}', got: {text}"
                )
        elif "REPLY=3" in text:
            raise TCMX107Error(f"Command rejected by instrument: {command}")
        return text

    def query(self, command: str) -> str:
        text = self._send(command)
        if "=" in text:
            _, value = text.split("=", 1)
            return value.strip()
        return text.strip()

    def set(self, command: str) -> str:
        return self._send(command)

    # --- Temperature and setpoint ------------------------------------- #
    def get_actual_temp(self) -> float:
        """Measured temperature."""
        raw = self.query("TC1:TCACTUALTEMP?")
        return float(raw)

    def get_set_temp(self) -> float:
        """Calculated setpoint.

        Smoothly tracks TCADJUSTTEMP per TCRAMPSPEED; equals TCACTUALTEMP
        when output is off (anti-jump)."""
        raw = self.query("TC1:TCSETTEMP?")
        return float(raw)

    def set_adjust_temp(self, value: float) -> None:
        """Target temperature; limited by TCMINSETTEMP/TCMAXSETTEMP."""
        self.set(f"TC1:TCADJUSTTEMP={value:.2f}")

    def get_adjust_temp(self) -> float:
        """Target temperature."""
        raw = self.query("TC1:TCADJUSTTEMP?")
        return float(raw)

    def get_ramp_speed(self) -> float:
        """Ramp speed limit for TCSETTEMP."""
        raw = self.query("TC1:TCRAMPSPEED?")
        return float(raw)

    def set_ramp_speed(self, value: float) -> None:
        """Ramp speed limit for TCSETTEMP."""
        self.set(f"TC1:TCRAMPSPEED={value:.6f}")

    def get_max_set_temp(self) -> float:
        """Upper limit for TCADJUSTTEMP."""
        raw = self.query("TC1:TCMAXSETTEMP?")
        return float(raw)

    def get_min_set_temp(self) -> float:
        """Lower limit for TCADJUSTTEMP."""
        raw = self.query("TC1:TCMINSETTEMP?")
        return float(raw)

    def get_step_temp(self) -> float:
        """Setpoint step for button/encoder adjustment."""
        raw = self.query("TC1:TCSTEPTEMP?")
        return float(raw)

    def get_decimal_digits(self) -> int:
        """Number of decimal places."""
        raw = self.query("TC1:TCDECIMALDIGITS?")
        return int(raw)

    # --- Output ------------------------------------------------------- #
    def get_max_v(self) -> float:
        """Maximum output voltage."""
        raw = self.query("TC1:TCMAXV?")
        return float(raw)

    def set_max_v(self, value: float) -> None:
        """Maximum output voltage.

        Writable only when output is off; range 0.1 V … OVP threshold."""
        self.set(f"TC1:TCMAXV={value:.3f}")

    def get_cool_v_ratio(self) -> float:
        """Cooling-to-heating max voltage ratio."""
        raw = self.query("TC1:TCCOOLVRATIO?")
        return float(raw)

    def set_cool_v_ratio(self, value: float) -> None:
        """Cooling-to-heating max voltage ratio.

        <1: cooling = ratio×MAXV; >1: heating = MAXV/ratio."""
        self.set(f"TC1:TCCOOLVRATIO={value:.2f}")

    def get_mode(self) -> int:
        """Control mode: 0=Cooler, 1=Heater, 2=Bidirectional."""
        raw = self.query("TC1:TCMODE?")
        return int(raw)

    def set_mode(self, value: int) -> None:
        """Control mode: 0=Cooler, 1=Heater, 2=Bidirectional.

        Cannot be changed while output is on."""
        self.set(f"TC1:TCMODE={int(value)}")

    def get_sw(self) -> int:
        """Output switch: 0=OFF, 1=ON - user-controlled output switch."""
        raw = self.query("TC1:TCSW?")
        return int(raw)

    def set_sw(self, state: int) -> None:
        """Output switch: 0=OFF, 1=ON - user-controlled output switch."""
        self.set(f"TC1:TCSW={int(state)}")

    def get_oe(self) -> int:
        """Output enable state: 0=Disabled, 1=Enabled."""
        raw = self.query("TC1:TCOE?")
        return int(raw)

    def set_oe(self, state: int) -> None:
        """Output enable: 0=Disabled, 1=Enabled - turn output amplifier on/off."""
        self.set(f"TC1:TCOE={int(state)}")

    def get_set_voltage(self) -> float:
        """Calculated output voltage."""
        raw = self.query("TC1:TCSETVOLTAGE?")
        return float(raw)

    def get_actual_voltage(self) -> float:
        """Actual output voltage; absolute value ≤ TCMAXV."""
        raw = self.query("TC1:TCACTUALVOLTAGE?")
        return float(raw)

    def get_actual_current(self) -> float:
        """Magnitude of actual output current."""
        raw = self.query("TC1:TCACTUALCURRENT?")
        return float(raw)

    # --- Information / status ----------------------------------------- #
    def get_info(self) -> str:
        """Status/flags string from the instrument (contains NOFAULT or fault bits)."""
        raw = self.query("MENU:INFO?")
        return raw

    def get_model(self) -> str:
        """Model identification (TCM-X107)."""
        raw = self.query("SYSTEM:SYSMODEL?")
        return raw

    def get_actual_sys_voltage(self) -> float:
        """Actual system supply voltage."""
        raw = self.query("SYSTEM:SYSPVIN?")
        return float(raw)

    # --- Sensor / calibration ----------------------------------------- #
    def get_temp_sensor(self) -> int:
        """Temperature sensor type: 0=NTC, 1=PT."""
        raw = self.query("TC1:TCTEMPSENSOR?")
        return int(raw)

    def set_temp_sensor(self, value: int) -> None:
        """Temperature sensor type: 0=NTC, 1=PT."""
        self.set(f"TC1:TCTEMPSENSOR={int(value)}")

    def get_sensor_offset(self) -> float:
        """Sensor calibration offset (added to the measurement)."""
        raw = self.query("TC1:TCSENSOROFFSET?")
        return float(raw)

    def set_sensor_offset(self, value: float) -> None:
        """Sensor calibration offset (added to the measurement)."""
        self.set(f"TC1:TCSENSOROFFSET={value:.4f}")

    def get_r0(self) -> float:
        """Sensor reference resistance."""
        raw = self.query("TC1:TCR0?")
        return float(raw)

    def set_r0(self, value: float) -> None:
        """Sensor reference resistance.

        NTC at 25 °C; PT1000 = 1; PT10000 = 10."""
        self.set(f"TC1:TCR0={value:.4f}")

    def get_rs(self) -> float:
        """Interface reference resistor (depends on selected pins)."""
        raw = self.query("TC1:TCRS?")
        return float(raw)

    def set_rs(self, value: float) -> None:
        """Interface reference resistor (depends on selected pins)."""
        self.set(f"TC1:TCRS={value:.4f}")

    def get_ntc_cal(self) -> int:
        """NTC calculation mode: 0=Exponential, 1=S&H."""
        raw = self.query("TC1:TCNTCCAL?")
        return int(raw)

    def set_ntc_cal(self, value: int) -> None:
        """NTC calculation mode: 0=Exponential, 1=S&H."""
        self.set(f"TC1:TCNTCCAL={int(value)}")

    def get_ntc_beta(self) -> float:
        """NTC beta for exponential formula."""
        raw = self.query("TC1:TCNTCBETA?")
        return float(raw)

    def set_ntc_beta(self, value: float) -> None:
        """NTC beta for exponential formula."""
        self.set(f"TC1:TCNTCBETA={value:.1f}")

    def get_ntc_c1(self) -> float:
        """Steinhart-Hart C1 coefficient."""
        raw = self.query("TC1:TCNTCC1?")
        return float(raw)

    def set_ntc_c1(self, value: float) -> None:
        """Steinhart-Hart C1 coefficient."""
        self.set(f"TC1:TCNTCC1={value:.4f}")

    def get_ntc_c2(self) -> float:
        """Steinhart-Hart C2 coefficient."""
        raw = self.query("TC1:TCNTCC2?")
        return float(raw)

    def set_ntc_c2(self, value: float) -> None:
        """Steinhart-Hart C2 coefficient."""
        self.set(f"TC1:TCNTCC2={value:.4f}")

    def get_ntc_c3(self) -> float:
        """Steinhart-Hart C3 coefficient."""
        raw = self.query("TC1:TCNTCC3?")
        return float(raw)

    def set_ntc_c3(self, value: float) -> None:
        """Steinhart-Hart C3 coefficient."""
        self.set(f"TC1:TCNTCC3={value:.4f}")

    def get_ptc_a(self) -> float:
        """Pt coefficient A."""
        raw = self.query("TC1:TCPTC1?")
        return float(raw)

    def set_ptc_a(self, value: float) -> None:
        """Pt coefficient A."""
        self.set(f"TC1:TCPTC1={value:.5f}")

    def get_ptc_b(self) -> float:
        """Pt coefficient B."""
        raw = self.query("TC1:TCPTC2?")
        return float(raw)

    def set_ptc_b(self, value: float) -> None:
        """Pt coefficient B."""
        self.set(f"TC1:TCPTC2={value:.5f}")

    # --- PID ---------------------------------------------------------- #
    def get_pid_type(self) -> int:
        """PID type: 0=P, 1=PI, 2=PID."""
        raw = self.query("TC1:TCPIDTYPE?")
        return int(raw)

    def set_pid_type(self, value: int) -> None:
        """PID type: 0=P, 1=PI, 2=PID."""
        self.set(f"TC1:TCPIDTYPE={int(value)}")

    def get_pid_p(self) -> float:
        """Proportional coefficient."""
        raw = self.query("TC1:TCP?")
        return float(raw)

    def set_pid_p(self, value: float) -> None:
        """Proportional coefficient."""
        self.set(f"TC1:TCP={value:.3f}")

    def get_pid_ti(self) -> float:
        """Integration time."""
        raw = self.query("TC1:TCTI?")
        return float(raw)

    def set_pid_ti(self, value: float) -> None:
        """Integration time."""
        self.set(f"TC1:TCTI={value:.2f}")

    def get_pid_td(self) -> float:
        """Differentiation time."""
        raw = self.query("TC1:TCTD?")
        return float(raw)

    def set_pid_td(self, value: float) -> None:
        """Differentiation time."""
        self.set(f"TC1:TCTD={value:.2f}")

    def get_ctrl_interval(self) -> int:
        """Control interval in ms (default or from Auto Tune)."""
        raw = self.query("TC1:TCCTRLINTERVAL?")
        return int(raw)

    def set_ctrl_interval(self, value: int) -> None:
        """Control interval in ms (default or from Auto Tune)."""
        self.set(f"TC1:TCCTRLINTERVAL={int(value)}")

    def get_pid_cal(self) -> int:
        """PID calculation."""
        raw = self.query("TC1:TCPIDCAL?")
        return int(raw)

    def set_pid_cal(self, value: int) -> None:
        """PID calculation.

        0=Positional, 1=Incremental, 2=Max+Out, 3=Max−Out,
        4=Auto Tune, 5=Slave."""
        self.set(f"TC1:TCPIDCAL={int(value)}")

    def get_tune_status(self) -> int:
        """Auto Tune progress; 100% = ready."""
        raw = self.query("TC1:TCTUNESTATUS?")
        return int(raw)

    def get_pid_window(self) -> float:
        """Bang-Bang window; output goes to MAXV when ΔT is larger."""
        raw = self.query("TC1:TCPIDWINDOW?")
        return float(raw)

    def set_pid_window(self, value: float) -> None:
        """Bang-Bang window; output goes to MAXV when ΔT is larger."""
        self.set(f"TC1:TCPIDWINDOW={value:.3f}")

    def get_pid_acc_window(self) -> float:
        """Variable integration speed window."""
        raw = self.query("TC1:TCPIDACCWINDOW?")
        return float(raw)

    def set_pid_acc_window(self, value: float) -> None:
        """Variable integration speed window."""
        self.set(f"TC1:TCPIDACCWINDOW={value:.3f}")

    # --- Memory ---------------------------------------------------------- #
    def get_mem_wp(self) -> int:
        """Write protection: 0=save allowed, 1=save forbidden."""
        raw = self.query("MEMORY:MEMWP?")
        return int(raw)

    def set_mem_wp(self, value: int) -> None:
        """Write protection: 0=save allowed, 1=save forbidden."""
        self.set(f"MEMORY:MEMWP={int(value)}")

    # --- Temperature and setpoint (setters) --------------------------- #
    def set_max_set_temp(self, value: float) -> None:
        """Upper limit for TCADJUSTTEMP."""
        self.set(f"TC1:TCMAXSETTEMP={value:.2f}")

    def set_min_set_temp(self, value: float) -> None:
        """Lower limit for TCADJUSTTEMP."""
        self.set(f"TC1:TCMINSETTEMP={value:.2f}")

    def set_step_temp(self, value: float) -> None:
        """Setpoint step for button/encoder adjustment."""
        self.set(f"TC1:TCSTEPTEMP={value:.3f}")

    def set_decimal_digits(self, value: int) -> None:
        """Number of decimal places."""
        self.set(f"TC1:TCDECIMALDIGITS={int(value)}")

    # --- Over-current protection (OCP) ---------------------------------- #
    def get_adjust_ocpc(self) -> float:
        """OCP threshold."""
        raw = self.query("TC1:TCADJUSTOCPC?")
        return float(raw)

    def set_adjust_ocpc(self, value: float) -> None:
        """OCP threshold.

        Writable only when output is off; slightly above max current,
        below TEC limit."""
        self.set(f"TC1:TCADJUSTOCPC={value:.2f}")

    def get_ocpc(self) -> float:
        """Actual OCP threshold."""
        raw = self.query("TC1:TCOCPC?")
        return float(raw)

    def get_ocef(self) -> int:
        """OCP flag: 0=Error, 1=OK, 2=Disabled."""
        raw = self.query("TC1:TCOCEF?")
        return int(raw)

    def get_ocle(self) -> int:
        """Current limiting: 0=Disabled, 1=Enabled."""
        raw = self.query("TC1:TCOCLE?")
        return int(raw)

    def set_ocle(self, value: int) -> None:
        """Current limiting: 0=Disabled, 1=Enabled.

        Limit current before OCP trips."""
        self.set(f"TC1:TCOCLE={int(value)}")

    def get_oclc(self) -> float:
        """Current limit threshold = OCP − margin."""
        raw = self.query("TC1:TCOCLC?")
        return float(raw)

    def get_ovpv(self) -> float:
        """Actual OVP threshold."""
        raw = self.query("TC1:TCOVPV?")
        return float(raw)

    def get_ovpf(self) -> int:
        """OVP flag: 0=Error, 1=OK, 2=Disabled (latched until reset)."""
        raw = self.query("TC1:TCOVEF?")
        return int(raw)

    # --- Over-temperature protection (OTP) ------------------------------ #
    def get_otpe(self) -> int:
        """OTP enable: 0=Disabled, 1=Enabled."""
        raw = self.query("TC1:TCOTPE?")
        return int(raw)

    def set_otpe(self, value: int) -> None:
        """OTP enable: 0=Disabled, 1=Enabled."""
        self.set(f"TC1:TCOTPE={int(value)}")

    def get_otp_mode(self) -> int:
        """OTP mode: 0=Position, 1=Range, 2=LP&HR, 3=LR&HP.."""
        raw = self.query("TC1:TCOTPMODE?")
        return int(raw)

    def set_otp_mode(self, value: int) -> None:
        """OTP mode: 0=Position, 1=Range, 2=LP&HR, 3=LR&HP.

        How thresholds are calculated."""
        self.set(f"TC1:TCOTPMODE={int(value)}")

    def get_otp_lt(self) -> float:
        """Lower OTP threshold."""
        raw = self.query("TC1:TCOTPLT?")
        return float(raw)

    def set_otp_lt(self, value: float) -> None:
        """Lower OTP threshold."""
        self.set(f"TC1:TCOTPLT={value:.2f}")

    def get_otp_ht(self) -> float:
        """Upper OTP threshold."""
        raw = self.query("TC1:TCOTPHT?")
        return float(raw)

    def set_otp_ht(self, value: float) -> None:
        """Upper OTP threshold."""
        self.set(f"TC1:TCOTPHT={value:.2f}")

    def get_otp_hyst(self) -> float:
        """OTP hysteresis for return."""
        raw = self.query("TC1:TCOTPHYS?")
        return float(raw)

    def set_otp_hyst(self, value: float) -> None:
        """OTP hysteresis for return.

        E.g. 50 °C → return below 49 °C."""
        self.set(f"TC1:TCOTPHYS={value:.2f}")

    def get_otpf(self) -> float:
        """OTP flag/status."""
        raw = self.query("TC1:TCOTEF?")
        return float(raw)

    # --- Auto-recovery -------------------------------------------------- #
    def get_are(self) -> int:
        """Auto-recovery: 0=Disabled, 1=Enabled."""
        raw = self.query("TC1:TCARE?")
        return int(raw)

    def set_are(self, value: int) -> None:
        """Auto-recovery: 0=Disabled, 1=Enabled.

        Recover automatically after error clears."""
        self.set(f"TC1:TCARE={int(value)}")

    def get_max_ar(self) -> int:
        """Max number of auto-recoveries (255 = always)."""
        raw = self.query("TC1:TCMAXAR?")
        return int(raw)

    def set_max_ar(self, value: int) -> None:
        """Max number of auto-recoveries (255 = always)."""
        self.set(f"TC1:TCMAXAR={int(value)}")

    def get_arcnt(self) -> int:
        """Number of auto-recoveries already performed."""
        raw = self.query("TC1:TCARCNT?")
        return int(raw)

    def get_ar_delay(self) -> float:
        """Delay before auto-recovery."""
        raw = self.query("TC1:TCARDELAY?")
        return float(raw)

    def set_ar_delay(self, value: float) -> None:
        """Delay before auto-recovery."""
        self.set(f"TC1:TCARDELAY={value:.1f}")

    # --- Statuses and errors -------------------------------------------- #
    def get_ext_status(self) -> int:
        """External status: 0=Error, 1=OK, 2=Disabled.

        External faults (power, PCB overheat, TCEXTCTRL=0, external lock)."""
        raw = self.query("TC1:TCEXTSTATUS?")
        return int(raw)

    def get_error_log(self) -> int:
        """Error log: 8 bits.

        Bit 0 External, 1 OV, 2 OC, 3 OT, 4 Sensor open;
        1=normal, 0=error occurred."""
        raw = self.query("TC1:TCERRORLOG?")
        return int(raw)

    def get_error_status(self) -> int:
        """Current error status (same bits as error log)."""
        raw = self.query("TC1:TCERRORSTATUS?")
        return int(raw)

    def get_error_mask(self) -> int:
        """Error mask: bits of non-recoverable errors."""
        raw = self.query("TC1:TCERRORMASK?")
        return int(raw)

    def set_error_mask(self, value: int) -> None:
        """Error mask: bits of non-recoverable errors.

        Bit 0 = auto-recovery forbidden (e.g. 249 = 11111001)."""
        self.set(f"TC1:TCERRORMASK={int(value)}")

    # --- Sensor break and over-voltage protection (RTO / OVP) --------- #
    def get_rto_cef(self) -> int:
        """Sensor break flag: 0=Error, 1=OK, 2=Disabled."""
        raw = self.query("TC1:TCRTOCEF?")
        return int(raw)

    def get_rto_cpe(self) -> int:
        """Sensor break protection: 0=Disabled, 1=Enabled."""
        raw = self.query("TC1:TCRTOCPE?")
        return int(raw)

    def set_rto_cpe(self, value: int) -> None:
        """Sensor break protection: 0=Disabled, 1=Enabled."""
        self.set(f"TC1:TCRTOCPE={int(value)}")

    def get_rto_cplt(self) -> float:
        """Lower threshold of sensor-break protection zone."""
        raw = self.query("TC1:TCRTOCPLT?")
        return float(raw)

    def set_rto_cplt(self, value: float) -> None:
        """Lower threshold of sensor-break protection zone."""
        self.set(f"TC1:TCRTOCPLT={value:.3f}")

    def get_rto_cpht(self) -> float:
        """Upper threshold of sensor-break protection zone."""
        raw = self.query("TC1:TCRTOCPHT?")
        return float(raw)

    def set_rto_cpht(self, value: float) -> None:
        """Upper threshold of sensor-break protection zone."""
        self.set(f"TC1:TCRTOCPHT={value:.3f}")

    def get_ovpe(self) -> int:
        """OVP enable: 0=Disabled, 1=Enabled."""
        raw = self.query("TC1:TCOVPE?")
        return int(raw)

    def set_ovpe(self, value: int) -> None:
        """OVP enable: 0=Disabled, 1=Enabled.

        Over-voltage protection."""
        self.set(f"TC1:TCOVPE={int(value)}")

    def get_adjust_ovpv(self) -> float:
        """OVP threshold."""
        raw = self.query("TC1:TCADJUSTOVPV?")
        return float(raw)

    def set_adjust_ovpv(self, value: float) -> None:
        """OVP threshold.

        Writable only when output is off;
        must be > TCMAXV by at least 1 V."""
        self.set(f"TC1:TCADJUSTOVPV={value:.1f}")

    # --- Safety -------------------------------------------------- #
    def emergency_stop(self) -> None:
        try:
            self.set_sw(0)
            self.set_oe(0)
        except TCMX107Error:
            pass

    # ------------------------------------------------------------------ #
    # Context manager
    # ------------------------------------------------------------------ #
    def __enter__(self) -> "TCMX107":
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.disconnect()
