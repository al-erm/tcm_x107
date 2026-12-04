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
        text = text.strip("\r\n ")
        return text

    def query(self, command: str) -> str:
        text = self._send(command)
        if "=" in text:
            _, value = text.split("=", 1)
            return value.strip()
        return text.strip()

    def set(self, command: str) -> str:
        return self._send(command)

    # --- Temperature --------------------------------------------------- #
    def get_actual_temp(self) -> float:
        raw = self.query("TC1:TCACTUALTEMP?")
        return float(raw)

    def get_set_temp(self) -> float:
        raw = self.query("TC1:TCSETTEMP?")
        return float(raw)

    def set_adjust_temp(self, value: float) -> None:
        self.set(f"TC1:TCADJUSTTEMP={f'{value:.2f}'}")

    def get_adjust_temp(self) -> float:
        raw = self.query("TC1:TCADJUSTTEMP?")
        return float(raw)

    # --- Temperature change speed ------------------------------------- #
    def get_ramp_speed(self) -> float:
        raw = self.query("TC1:TCRAMPSPEED?")
        return float(raw)

    def set_ramp_speed(self, value: float) -> None:
        text = f"{value:.6f}"
        self.set(f"TC1:TCRAMPSPEED={text}")

    # --- Temperature limits --------------------------------------------- #
    def get_max_set_temp(self) -> float:
        raw = self.query("TC1:TCMAXSETTEMP?")
        return float(raw)

    def get_min_set_temp(self) -> float:
        raw = self.query("TC1:TCMINSETTEMP?")
        return float(raw)

    def get_step_temp(self) -> float:
        raw = self.query("TC1:TCSTEPTEMP?")
        return float(raw)

    def get_decimal_digits(self) -> int:
        raw = self.query("TC1:TCDECIMALDIGITS?")
        return int(raw)

    # --- Voltage / current on TEC ------------------------------------- #
    def get_max_v(self) -> float:
        raw = self.query("TC1:TCMAXV?")
        return float(raw)

    def set_max_v(self, value: float) -> None:
        text = f"{value:.3f}"
        self.set(f"TC1:TCMAXV={text}")

    def get_cool_v_ratio(self) -> float:
        raw = self.query("TC1:TCCOOLVRATIO?")
        return float(raw)

    def set_cool_v_ratio(self, value: float) -> None:
        text = f"{value:.2f}"
        self.set(f"TC1:TCCOOLVRATIO={text}")

    def get_mode(self) -> int:
        raw = self.query("TC1:TCMODE?")
        return int(raw)

    def set_mode(self, value: int) -> None:
        self.set(f"TC1:TCMODE={int(value)}")

    def get_sw(self) -> int:
        raw = self.query("TC1:TCSW?")
        return int(raw)

    def set_sw(self, state: int) -> None:
        self.set(f"TC1:TCSW={int(state)}")

    def get_oe(self) -> int:
        raw = self.query("TC1:TCOE?")
        return int(raw)

    def set_oe(self, state: int) -> None:
        self.set(f"TC1:TCOE={int(state)}")

    def get_set_voltage(self) -> float:
        raw = self.query("TC1:TCSETVOLTAGE?")
        return float(raw)

    def get_actual_voltage(self) -> float:
        raw = self.query("TC1:TCACTUALVOLTAGE?")
        return float(raw)

    def get_actual_current(self) -> float:
        raw = self.query("TC1:TCACTUALCURRENT?")
        return float(raw)

    # --- Information / status ------------------------------------------ #
    def get_info(self) -> str:
        raw = self.query("MENU:INFO?")
        return raw

    def get_model(self) -> str:
        raw = self.query("SYSTEM:SYSMODEL?")
        return raw

    def get_actual_sys_voltage(self) -> float:
        raw = self.query("SYSTEM:SYSPVIN?")
        return float(raw)

    # --- Sensor / calibration ------------------------------------------ #
    def get_temp_sensor(self) -> int:
        raw = self.query("TC1:TCTEMPSENSOR?")
        return int(raw)

    def set_temp_sensor(self, value: int) -> None:
        self.set(f"TC1:TCTEMPSENSOR={int(value)}")

    def get_sensor_offset(self) -> float:
        raw = self.query("TC1:TCSENSOROFFSET?")
        return float(raw)

    def set_sensor_offset(self, value: float) -> None:
        self.set(f"TC1:TCSENSOROFFSET={f'{value:.4f}'}")

    def get_r0(self) -> float:
        raw = self.query("TC1:TCR0?")
        return float(raw)

    def set_r0(self, value: float) -> None:
        self.set(f"TC1:TCR0={f'{value:.4f}'}")

    def get_rs(self) -> float:
        raw = self.query("TC1:TCRS?")
        return float(raw)

    def set_rs(self, value: float) -> None:
        self.set(f"TC1:TCRS={f'{value:.4f}'}")

    def get_ntc_cal(self) -> int:
        raw = self.query("TC1:TCNTCCAL?")
        return int(raw)

    def set_ntc_cal(self, value: int) -> None:
        self.set(f"TC1:TCNTCCAL={int(value)}")

    def get_ntc_beta(self) -> float:
        raw = self.query("TC1:TCNTCBETA?")
        return float(raw)

    def set_ntc_beta(self, value: float) -> None:
        self.set(f"TC1:TCNTCBETA={f'{value:.1f}'}")

    def get_ntc_c1(self) -> float:
        raw = self.query("TC1:TCNTCC1?")
        return float(raw)

    def set_ntc_c1(self, value: float) -> None:
        self.set(f"TC1:TCNTCC1={f'{value:.4f}'}")

    def get_ntc_c2(self) -> float:
        raw = self.query("TC1:TCNTCC2?")
        return float(raw)

    def set_ntc_c2(self, value: float) -> None:
        self.set(f"TC1:TCNTCC2={f'{value:.4f}'}")

    def get_ntc_c3(self) -> float:
        raw = self.query("TC1:TCNTCC3?")
        return float(raw)

    def set_ntc_c3(self, value: float) -> None:
        self.set(f"TC1:TCNTCC3={f'{value:.4f}'}")

    def get_ptc_a(self) -> float:
        raw = self.query("TC1:TCPTC1?")
        return float(raw)

    def set_ptc_a(self, value: float) -> None:
        self.set(f"TC1:TCPTC1={f'{value:.5f}'}")

    def get_ptc_b(self) -> float:
        raw = self.query("TC1:TCPTC2?")
        return float(raw)

    def set_ptc_b(self, value: float) -> None:
        self.set(f"TC1:TCPTC2={f'{value:.5f}'}")

    # --- PID ----------------------------------------------------------- #
    def get_pid_type(self) -> int:
        raw = self.query("TC1:TCPIDTYPE?")
        return int(raw)

    def set_pid_type(self, value: int) -> None:
        self.set(f"TC1:TCPIDTYPE={int(value)}")

    def get_pid_p(self) -> float:
        raw = self.query("TC1:TCP?")
        return float(raw)

    def set_pid_p(self, value: float) -> None:
        self.set(f"TC1:TCP={f'{value:.3f}'}")

    def get_pid_ti(self) -> float:
        raw = self.query("TC1:TCTI?")
        return float(raw)

    def set_pid_ti(self, value: float) -> None:
        self.set(f"TC1:TCTI={f'{value:.2f}'}")

    def get_pid_td(self) -> float:
        raw = self.query("TC1:TCTD?")
        return float(raw)

    def set_pid_td(self, value: float) -> None:
        self.set(f"TC1:TCTD={f'{value:.2f}'}")

    def get_ctrl_interval(self) -> int:
        raw = self.query("TC1:TCCTRLINTERVAL?")
        return int(raw)

    def set_ctrl_interval(self, value: int) -> None:
        self.set(f"TC1:TCCTRLINTERVAL={int(value)}")

    def get_pid_cal(self) -> int:
        raw = self.query("TC1:TCPIDCAL?")
        return int(raw)

    def set_pid_cal(self, value: int) -> None:
        self.set(f"TC1:TCPIDCAL={int(value)}")

    def get_tune_status(self) -> int:
        raw = self.query("TC1:TCTUNESTATUS?")
        return int(raw)

    def get_pid_window(self) -> float:
        raw = self.query("TC1:TCPIDWINDOW?")
        return float(raw)

    def set_pid_window(self, value: float) -> None:
        self.set(f"TC1:TCPIDWINDOW={f'{value:.3f}'}")

    def get_pid_acc_window(self) -> float:
        raw = self.query("TC1:TCPIDACCWINDOW?")
        return float(raw)

    def set_pid_acc_window(self, value: float) -> None:
        self.set(f"TC1:TCPIDACCWINDOW={f'{value:.3f}'}")

    # --- Memory ---------------------------------------------------------- #
    def get_mem_wp(self) -> int:
        raw = self.query("MEMORY:MEMWP?")
        return int(raw)

    def set_mem_wp(self, value: int) -> None:
        self.set(f"MEMORY:MEMWP={int(value)}")

    # --- Temperature limits / step / digits (setters) ------------------- #
    def set_max_set_temp(self, value: float) -> None:
        self.set(f"TC1:TCMAXSETTEMP={f'{value:.2f}'}")

    def set_min_set_temp(self, value: float) -> None:
        self.set(f"TC1:TCMINSETTEMP={f'{value:.2f}'}")

    def set_step_temp(self, value: float) -> None:
        self.set(f"TC1:TCSTEPTEMP={f'{value:.3f}'}")

    def set_decimal_digits(self, value: int) -> None:
        self.set(f"TC1:TCDECIMALDIGITS={int(value)}")

    # --- OCP (over-current protection) ---------------------------------- #
    def get_adjust_ocpc(self) -> float:
        raw = self.query("TC1:TCADJUSTOCPC?")
        return float(raw)

    def set_adjust_ocpc(self, value: float) -> None:
        self.set(f"TC1:TCADJUSTOCPC={f'{value:.2f}'}")

    def get_ocpc(self) -> float:
        raw = self.query("TC1:TCOCPC?")
        return float(raw)

    def get_ocef(self) -> int:
        raw = self.query("TC1:TCOCEF?")
        return int(raw)

    def get_ovpv(self) -> float:
        raw = self.query("TC1:TCOVPV?")
        return float(raw)

    def get_ovpf(self) -> int:
        raw = self.query("TC1:TCOVEF?")
        return int(raw)

    def get_ocle(self) -> int:
        raw = self.query("TC1:TCOCLE?")
        return int(raw)

    def set_ocle(self, value: int) -> None:
        self.set(f"TC1:TCOCLE={int(value)}")

    def get_oclc(self) -> float:
        raw = self.query("TC1:TCOCLC?")
        return float(raw)

    # --- OTP (over-temperature protection) ------------------------------ #
    def get_otpe(self) -> int:
        raw = self.query("TC1:TCOTPE?")
        return int(raw)

    def set_otpe(self, value: int) -> None:
        self.set(f"TC1:TCOTPE={int(value)}")

    def get_otp_mode(self) -> int:
        raw = self.query("TC1:TCOTPMODE?")
        return int(raw)

    def set_otp_mode(self, value: int) -> None:
        self.set(f"TC1:TCOTPMODE={int(value)}")

    def get_otp_lt(self) -> float:
        raw = self.query("TC1:TCOTPLT?")
        return float(raw)

    def set_otp_lt(self, value: float) -> None:
        self.set(f"TC1:TCOTPLT={f'{value:.2f}'}")

    def get_otp_ht(self) -> float:
        raw = self.query("TC1:TCOTPHT?")
        return float(raw)

    def set_otp_ht(self, value: float) -> None:
        self.set(f"TC1:TCOTPHT={f'{value:.2f}'}")

    def get_otp_hyst(self) -> float:
        raw = self.query("TC1:TCOTPHYS?")
        return float(raw)

    def set_otp_hyst(self, value: float) -> None:
        self.set(f"TC1:TCOTPHYS={f'{value:.2f}'}")

    def get_otpf(self) -> float:
        raw = self.query("TC1:TCOTEF?")
        return float(raw)

    # --- Auto-recovery --------------------------------------------------- #
    def get_are(self) -> int:
        raw = self.query("TC1:TCARE?")
        return int(raw)

    def set_are(self, value: int) -> None:
        self.set(f"TC1:TCARE={int(value)}")

    def get_max_ar(self) -> int:
        raw = self.query("TC1:TCMAXAR?")
        return int(raw)

    def set_max_ar(self, value: int) -> None:
        self.set(f"TC1:TCMAXAR={int(value)}")

    def get_arcnt(self) -> int:
        raw = self.query("TC1:TCARCNT?")
        return int(raw)

    def get_ar_delay(self) -> float:
        raw = self.query("TC1:TCARDELAY?")
        return float(raw)

    def set_ar_delay(self, value: float) -> None:
        self.set(f"TC1:TCARDELAY={f'{value:.1f}'}")

    # --- Error status ---------------------------------------------------- #
    def get_ext_status(self) -> int:
        raw = self.query("TC1:TCEXTSTATUS?")
        return int(raw)

    def get_error_log(self) -> int:
        raw = self.query("TC1:TCERRORLOG?")
        return int(raw)

    def get_error_status(self) -> int:
        raw = self.query("TC1:TCERRORSTATUS?")
        return int(raw)

    def get_error_mask(self) -> int:
        raw = self.query("TC1:TCERRORMASK?")
        return int(raw)

    def set_error_mask(self, value: int) -> None:
        self.set(f"TC1:TCERRORMASK={int(value)}")

    # --- Protections --------------------------------------------------- #
    def get_rto_cef(self) -> int:
        raw = self.query("TC1:TCRTOCEF?")
        return int(raw)

    def get_rto_cpe(self) -> int:
        raw = self.query("TC1:TCRTOCPE?")
        return int(raw)

    def set_rto_cpe(self, value: int) -> None:
        self.set(f"TC1:TCRTOCPE={int(value)}")

    def get_rto_cplt(self) -> float:
        raw = self.query("TC1:TCRTOCPLT?")
        return float(raw)

    def set_rto_cplt(self, value: float) -> None:
        self.set(f"TC1:TCRTOCPLT={f'{value:.3f}'}")

    def get_rto_cpht(self) -> float:
        raw = self.query("TC1:TCRTOCPHT?")
        return float(raw)

    def set_rto_cpht(self, value: float) -> None:
        self.set(f"TC1:TCRTOCPHT={f'{value:.3f}'}")

    def get_ovpe(self) -> int:
        raw = self.query("TC1:TCOVPE?")
        return int(raw)

    def set_ovpe(self, value: int) -> None:
        self.set(f"TC1:TCOVPE={int(value)}")

    def get_adjust_ovpv(self) -> float:
        raw = self.query("TC1:TCADJUSTOVPV?")
        return float(raw)

    def set_adjust_ovpv(self, value: float) -> None:
        self.set(f"TC1:TCADJUSTOVPV={f'{value:.1f}'}")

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
