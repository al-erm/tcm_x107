"""
TCM-X107 settings dialog.

Shows all 44 protocol parameters grouped by category.
Read-only parameters are displayed as labels.
Writable parameters have spin boxes / checkboxes; changes are buffered
and written to the instrument only when the user clicks **Apply**.
"""

from __future__ import annotations

from typing import Any

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox, QFormLayout,
    QLabel, QPushButton, QDoubleSpinBox, QSpinBox, QCheckBox,
    QScrollArea, QWidget, QMessageBox, QComboBox
)
from PyQt6.QtGui import QFont

from gui.i18n import tr, get_language
from gui.tcm_param_descriptions import get_description


class _ParamRow:
    """Descriptor for one parameter row in the settings dialog."""

    def __init__(
        self,
        key: str,
        label_key: str,
        getter,
        setter=None,
        *,
        decimals: int = 3,
        min_val: float | None = None,
        max_val: float | None = None,
        step: float = 1.0,
        is_int: bool = False,
        is_bool: bool = False,
        rw_only_when_sw_off: bool = False,
        options: list[tuple[str, int]] | None = None,
    ) -> None:
        self.key = key
        self.label_key = label_key
        self.getter = getter
        self.setter = setter
        self.decimals = decimals
        self.min_val = min_val
        self.max_val = max_val
        self.step = step
        self.is_int = is_int
        self.is_bool = is_bool
        self.rw_only_when_sw_off = rw_only_when_sw_off
        self.options = options  # list of (display_text, int_value) for QComboBox
        self.widget = None


class TcmSettingsDialog(QDialog):
    """Dialog showing all TCM-X107 parameters (44 commands)."""

    def __init__(self, tcm, parent=None) -> None:
        super().__init__(parent)
        self.tcm = tcm
        self.setWindowTitle(tr("dlg.tcm_settings_title"))
        self.setModal(True)
        self.resize(500, 800)

        self._rows: list[_ParamRow] = []
        self._widgets: dict[str, object] = {}
        self._pending: dict[str, Any] = {}

        self._build_rows()
        self._build_ui()
        self._refresh()

        # Timer for polling Auto Tune progress while the dialog is open
        self._tune_timer = QTimer(self)
        self._tune_timer.timeout.connect(self._refresh_tune_status)

    def _build_rows(self) -> None:
        t = self.tcm
        # --- System / Status (read-only) ---
        self._rows.append(_ParamRow("model", "lbl.model", t.get_model))
        self._rows.append(_ParamRow("info", "lbl.info_full", t.get_info))

        # --- Telemetry (read-only) ---
        self._rows.append(_ParamRow("actual_temp", "lbl.actual_temp_full", t.get_actual_temp, decimals=2))
        self._rows.append(_ParamRow("actual_voltage", "lbl.actual_voltage_full", t.get_actual_voltage, decimals=3))
        self._rows.append(_ParamRow("actual_current", "lbl.actual_current_full", t.get_actual_current, decimals=3))
        self._rows.append(_ParamRow("set_voltage", "lbl.set_voltage_full", t.get_set_voltage, decimals=3))
        self._rows.append(_ParamRow("set_temp", "lbl.set_temp_full", t.get_set_temp, decimals=2))

        # --- Output control ---
        # SW (TCSW) – read-only in settings dialog (user toggles it on main window)
        self._rows.append(_ParamRow("sw", "lbl.sw", t.get_sw, is_bool=True))
        # OE (TCOE) – read-only, shown as lamp in main window
        self._rows.append(_ParamRow("oe", "lbl.oe", t.get_oe, is_bool=True))
        # MODE – RW (when OFF) (only when TCSW=0)
        self._rows.append(_ParamRow("mode", "lbl.mode", t.get_mode, t.set_mode, is_int=True, rw_only_when_sw_off=True,
                                    options=[("Cooler", 0), ("Heater", 1), ("Bidirectional", 2)]))
        # MAXV – RW (when OFF) (only when TCSW=0)
        self._rows.append(_ParamRow("max_v", "lbl.max_v", t.get_max_v, t.set_max_v, decimals=3, min_val=0.0,
                                    max_val=22.0, step=0.1, rw_only_when_sw_off=True))
        # COOL_V_RATIO – RW
        self._rows.append(_ParamRow("cool_v_ratio", "lbl.cool_v_ratio", t.get_cool_v_ratio, t.set_cool_v_ratio,
                                    decimals=2, min_val=0.1, max_val=10.0, step=0.1))

        # --- Setpoint / Ramp ---
        self._rows.append(_ParamRow("adjust_temp", "lbl.adjust_temp", t.get_adjust_temp, t.set_adjust_temp,
                                    decimals=2, min_val=-50.0, max_val=150.0, step=0.1))
        self._rows.append(_ParamRow("ramp_speed", "lbl.ramp_speed", t.get_ramp_speed, t.set_ramp_speed,
                                    decimals=3, min_val=0.001, max_val=10.0, step=0.001))
        self._rows.append(_ParamRow("max_set_temp", "lbl.max_set_temp", t.get_max_set_temp,
                                    t.set_max_set_temp, decimals=2, max_val=170))
        self._rows.append(_ParamRow("min_set_temp", "lbl.min_set_temp", t.get_min_set_temp,
                                    t.set_min_set_temp, decimals=2, min_val=-50))
        self._rows.append(_ParamRow("step_temp", "lbl.step_temp", t.get_step_temp, t.set_step_temp, decimals=3))
        self._rows.append(_ParamRow("decimal_digits", "lbl.decimal_digits", t.get_decimal_digits,
                                    t.set_decimal_digits, is_int=True))

        # --- Sensor / Calibration (RW) ---
        self._rows.append(_ParamRow("temp_sensor", "lbl.temp_sensor", t.get_temp_sensor, t.set_temp_sensor,
                                    is_int=True, options=[("NTC", 0), ("PT", 1)]))
        self._rows.append(_ParamRow("sensor_offset", "lbl.sensor_offset", t.get_sensor_offset,
                                    t.set_sensor_offset, decimals=4))
        self._rows.append(_ParamRow("r0", "lbl.r0", t.get_r0, t.set_r0, decimals=4))
        self._rows.append(_ParamRow("rs", "lbl.rs", t.get_rs, t.set_rs, decimals=4))
        self._rows.append(_ParamRow("ntc_cal", "lbl.ntc_cal", t.get_ntc_cal, t.set_ntc_cal, is_int=True,
                                    options=[("Exponential (Beta)", 0), ("Steinhart–Hart", 1)]))
        self._rows.append(_ParamRow("ntc_beta", "lbl.ntc_beta", t.get_ntc_beta, t.set_ntc_beta,
                                    decimals=1, max_val=10000))
        self._rows.append(_ParamRow("ntc_c1", "lbl.ntc_c1", t.get_ntc_c1, t.set_ntc_c1, decimals=4))
        self._rows.append(_ParamRow("ntc_c2", "lbl.ntc_c2", t.get_ntc_c2, t.set_ntc_c2, decimals=4))
        self._rows.append(_ParamRow("ntc_c3", "lbl.ntc_c3", t.get_ntc_c3, t.set_ntc_c3, decimals=4))
        self._rows.append(_ParamRow("ptc_a", "lbl.ptc_a", t.get_ptc_a, t.set_ptc_a, decimals=4))
        self._rows.append(_ParamRow("ptc_b", "lbl.ptc_b", t.get_ptc_b, t.set_ptc_b, decimals=4, min_val=-100))

        # --- PID (RW) ---
        self._rows.append(_ParamRow("pid_type", "lbl.pid_type", t.get_pid_type, t.set_pid_type, is_int=True,
                                    options=[("P", 0), ("PI", 1), ("PID", 2)]))
        self._rows.append(_ParamRow("pid_p", "lbl.pid_p", t.get_pid_p, t.set_pid_p, decimals=3))
        self._rows.append(_ParamRow("pid_ti", "lbl.pid_ti", t.get_pid_ti, t.set_pid_ti, decimals=2))
        self._rows.append(_ParamRow("pid_td", "lbl.pid_td", t.get_pid_td, t.set_pid_td, decimals=2))
        self._rows.append(_ParamRow("ctrl_interval", "lbl.ctrl_interval", t.get_ctrl_interval,
                                    t.set_ctrl_interval, is_int=True))
        self._rows.append(_ParamRow("pid_cal", "lbl.pid_cal", t.get_pid_cal, t.set_pid_cal, is_int=True,
                                    options=[("Positional", 0), ("Incremental", 1), ("Max+Out", 2), ("Max−Out", 3),
                                             ("Auto Tune", 4), ("Slave", 5)]))
        self._rows.append(_ParamRow("tune_status", "lbl.tune_status", t.get_tune_status, is_int=True))
        self._rows.append(_ParamRow("pid_window", "lbl.pid_window", t.get_pid_window, t.set_pid_window, decimals=3))
        self._rows.append(_ParamRow("pid_acc_window", "lbl.pid_acc_window", t.get_pid_acc_window,
                                    t.set_pid_acc_window, decimals=3))

        # --- Protections ---
        self._rows.append(_ParamRow("rto_cpe", "lbl.rto_cpe", t.get_rto_cpe, t.set_rto_cpe, is_int=True,
                                    options=[("Disabled", 0), ("Enabled", 1)]))
        self._rows.append(_ParamRow("rto_cplt", "lbl.rto_cplt", t.get_rto_cplt, t.set_rto_cplt,
                                    decimals=3, min_val=-50))
        self._rows.append(_ParamRow("rto_cpht", "lbl.rto_cpht", t.get_rto_cpht, t.set_rto_cpht,
                                    decimals=3, max_val=170))
        self._rows.append(_ParamRow("rto_cef", "lbl.rto_cef", t.get_rto_cef, is_int=True,
                                    options=[("Error", 0), ("OK", 1), ("Disabled", 2)]))

        # --- Memory ---
        self._rows.append(_ParamRow("mem_wp", "lbl.mem_wp", t.get_mem_wp, t.set_mem_wp, is_int=True,
                                    options=[("Disabled", 0), ("Enabled", 1)]))

        # --- OVP ---
        self._rows.append(_ParamRow("ovpe", "lbl.ovpe", t.get_ovpe, t.set_ovpe, is_int=True,
                                    options=[("Disabled", 0), ("Enabled", 1)]))
        self._rows.append(_ParamRow("actual_sys_voltage", "lbl.actual_sys_voltage",
                                    t.get_actual_sys_voltage, decimals=2))
        # ADJUST_OVPV – RW (when OFF) (only when TCSW=0)
        self._rows.append(_ParamRow("adjust_ovpv", "lbl.adjust_ovpv", t.get_adjust_ovpv, t.set_adjust_ovpv,
                                    decimals=1, rw_only_when_sw_off=True))
        self._rows.append(_ParamRow("ovpv", "lbl.ovpv", t.get_ovpv, decimals=2))
        self._rows.append(_ParamRow("ovpf", "lbl.ovpf", t.get_ovpf, is_int=True,
                                    options=[("Error", 0), ("OK", 1), ("Disabled", 2)]))

        # --- OCP ---
        self._rows.append(_ParamRow("adjust_ocpc", "lbl.adjust_ocpc", t.get_adjust_ocpc, t.set_adjust_ocpc,
                                    decimals=2, rw_only_when_sw_off=True))
        self._rows.append(_ParamRow("ocpc", "lbl.ocpc", t.get_ocpc, decimals=2))
        self._rows.append(_ParamRow("ocef", "lbl.ocef", t.get_ocef, is_int=True,
                                    options=[("Error", 0), ("OK", 1), ("Disabled", 2)]))
        self._rows.append(_ParamRow("ocle", "lbl.ocle", t.get_ocle, t.set_ocle, is_int=True,
                                    options=[("Disabled", 0), ("Enabled", 1)]))
        self._rows.append(_ParamRow("oclc", "lbl.oclc", t.get_oclc, decimals=2))

        # --- OTP ---
        self._rows.append(_ParamRow("otpe", "lbl.otpe", t.get_otpe, t.set_otpe, is_int=True,
                                    options=[("Disabled", 0), ("Enabled", 1)]))
        self._rows.append(_ParamRow("otp_mode", "lbl.otp_mode", t.get_otp_mode, t.set_otp_mode, is_int=True,
                                    options=[("Position", 0), ("Range", 1), ("LP&HR", 2), ("LR&HP", 3)]))
        self._rows.append(_ParamRow("otp_lt", "lbl.otp_lt", t.get_otp_lt, t.set_otp_lt, decimals=2, min_val=-50))
        self._rows.append(_ParamRow("otp_ht", "lbl.otp_ht", t.get_otp_ht, t.set_otp_ht, decimals=2, max_val=170))
        self._rows.append(_ParamRow("otp_hyst", "lbl.otp_hyst", t.get_otp_hyst, t.set_otp_hyst, decimals=2))
        self._rows.append(_ParamRow("otpf", "lbl.otpf", t.get_otpf, is_int=True,
                                    options=[("Error", 0), ("OK", 1), ("Disabled", 2)]))

        # --- Auto-recovery ---
        self._rows.append(_ParamRow("are", "lbl.are", t.get_are, t.set_are, is_int=True,
                                    options=[("Disabled", 0), ("Enabled", 1)]))
        self._rows.append(_ParamRow("max_ar", "lbl.max_ar", t.get_max_ar, t.set_max_ar, is_int=True))
        self._rows.append(_ParamRow("arcnt", "lbl.arcnt", t.get_arcnt, is_int=True))
        self._rows.append(_ParamRow("ar_delay", "lbl.ar_delay", t.get_ar_delay, t.set_ar_delay, decimals=1))

        # --- Error status ---
        self._rows.append(_ParamRow("ext_status", "lbl.ext_status", t.get_ext_status, is_int=True,
                                    options=[("Error", 0), ("OK", 1), ("Disabled", 2)]))
        self._rows.append(_ParamRow("error_log", "lbl.error_log", t.get_error_log, is_int=True))
        self._rows.append(_ParamRow("error_status", "lbl.error_status", t.get_error_status, is_int=True))
        self._rows.append(_ParamRow("error_mask", "lbl.error_mask", t.get_error_mask, t.set_error_mask, is_int=True))

    def _build_ui(self) -> None:
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)

        container = QWidget()
        container_layout = QVBoxLayout(container)

        group_names = [
            "dlg.tcm_settings_group_system",
            "dlg.tcm_settings_group_telemetry",
            "dlg.tcm_settings_group_output",
            "dlg.tcm_settings_group_setpoint",
            "dlg.tcm_settings_group_sensor",
            "dlg.tcm_settings_group_pid",
            "dlg.tcm_settings_group_socp_protection",
            "dlg.tcm_settings_group_ovp_protection",
            "dlg.tcm_settings_group_ocp_protection",
            "dlg.tcm_settings_group_otp_protection",
        ]
        groups = {name: [] for name in group_names}

        group_map = {
            "model": "dlg.tcm_settings_group_system",
            "info": "dlg.tcm_settings_group_system",
            # Telemetry
            "actual_temp": "dlg.tcm_settings_group_telemetry",
            "actual_voltage": "dlg.tcm_settings_group_telemetry",
            "actual_current": "dlg.tcm_settings_group_telemetry",
            "set_voltage": "dlg.tcm_settings_group_telemetry",
            "set_temp": "dlg.tcm_settings_group_telemetry",
            # Output
            "sw": "dlg.tcm_settings_group_output",
            "oe": "dlg.tcm_settings_group_output",
            "mode": "dlg.tcm_settings_group_output",
            "max_v": "dlg.tcm_settings_group_output",
            "cool_v_ratio": "dlg.tcm_settings_group_output",
            # Temperature setpoint
            "adjust_temp": "dlg.tcm_settings_group_setpoint",
            "ramp_speed": "dlg.tcm_settings_group_setpoint",
            "max_set_temp": "dlg.tcm_settings_group_setpoint",
            "min_set_temp": "dlg.tcm_settings_group_setpoint",
            "step_temp": "dlg.tcm_settings_group_setpoint",
            "decimal_digits": "dlg.tcm_settings_group_setpoint",
            # Sensor
            "temp_sensor": "dlg.tcm_settings_group_sensor",
            "sensor_offset": "dlg.tcm_settings_group_sensor",
            "r0": "dlg.tcm_settings_group_sensor",
            "rs": "dlg.tcm_settings_group_sensor",
            "ntc_cal": "dlg.tcm_settings_group_sensor",
            "ntc_beta": "dlg.tcm_settings_group_sensor",
            "ntc_c1": "dlg.tcm_settings_group_sensor",
            "ntc_c2": "dlg.tcm_settings_group_sensor",
            "ntc_c3": "dlg.tcm_settings_group_sensor",
            "ptc_a": "dlg.tcm_settings_group_sensor",
            "ptc_b": "dlg.tcm_settings_group_sensor",
            # PID
            "pid_type": "dlg.tcm_settings_group_pid",
            "pid_p": "dlg.tcm_settings_group_pid",
            "pid_ti": "dlg.tcm_settings_group_pid",
            "pid_td": "dlg.tcm_settings_group_pid",
            "ctrl_interval": "dlg.tcm_settings_group_pid",
            "pid_cal": "dlg.tcm_settings_group_pid",
            "tune_status": "dlg.tcm_settings_group_pid",
            "pid_window": "dlg.tcm_settings_group_pid",
            "pid_acc_window": "dlg.tcm_settings_group_pid",
            # Sensor open circuit protection
            "rto_cef": "dlg.tcm_settings_group_socp_protection",
            "rto_cpe": "dlg.tcm_settings_group_socp_protection",
            "rto_cplt": "dlg.tcm_settings_group_socp_protection",
            "rto_cpht": "dlg.tcm_settings_group_socp_protection",
            # Over voltage protection
            "actual_sys_voltage": "dlg.tcm_settings_group_ovp_protection",
            "adjust_ovpv": "dlg.tcm_settings_group_ovp_protection",
            "ovpe": "dlg.tcm_settings_group_ovp_protection",
            "ovpv": "dlg.tcm_settings_group_ovp_protection",
            "ovpf": "dlg.tcm_settings_group_ovp_protection",
            # Overcurrent protection
            "adjust_ocpc": "dlg.tcm_settings_group_ocp_protection",
            "ocpc": "dlg.tcm_settings_group_ocp_protection",
            "ocef": "dlg.tcm_settings_group_ocp_protection",
            "ocle": "dlg.tcm_settings_group_ocp_protection",
            "oclc": "dlg.tcm_settings_group_ocp_protection",
            # Over temperature Protection
            "otpe": "dlg.tcm_settings_group_otp_protection",
            "otp_mode": "dlg.tcm_settings_group_otp_protection",
            "otp_lt": "dlg.tcm_settings_group_otp_protection",
            "otp_ht": "dlg.tcm_settings_group_otp_protection",
            "otp_hyst": "dlg.tcm_settings_group_otp_protection",
            "otpf": "dlg.tcm_settings_group_otp_protection",
        }

        for row in self._rows:
            group_name = group_map.get(row.key, "dlg.tcm_settings_group_system")
            groups[group_name].append(row)

        for group_name, rows in groups.items():
            if not rows:
                continue
            group_box = QGroupBox(tr(group_name))
            form = QFormLayout()
            form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)

            for row in rows:
                label = QLabel(tr(row.label_key))
                tooltip = get_description(row.key, get_language())
                if tooltip:
                    label.setToolTip(tooltip)
                if row.options is not None:
                    # QComboBox for discrete parameters (0/1, NTC/PT, P/PI/PID, etc.)
                    widget = QComboBox()
                    for display_text, value in row.options:
                        widget.addItem(display_text, value)
                    if row.setter is None:
                        # Read-only: display only, user cannot change
                        widget.setEnabled(False)
                    else:
                        widget.currentIndexChanged.connect(lambda idx, k=row.key: self._on_option_changed(k, idx))
                    self._widgets[row.key] = widget
                    form.addRow(label, widget)
                elif row.setter is not None:
                    if row.is_bool:
                        widget = QCheckBox()
                        widget.stateChanged.connect(lambda s, k=row.key: self._on_bool_changed(k, s))
                    elif row.is_int:
                        widget = QSpinBox()
                        widget.setRange(-1000000, 1000000)
                        widget.setSingleStep(int(row.step))
                        widget.valueChanged.connect(lambda v, k=row.key: self._on_int_changed(k, v))
                    else:
                        widget = QDoubleSpinBox()
                        widget.setDecimals(row.decimals)
                        if row.min_val is not None:
                            widget.setMinimum(row.min_val)
                        if row.max_val is not None:
                            widget.setMaximum(row.max_val)
                        widget.setSingleStep(row.step)
                        widget.valueChanged.connect(lambda v, k=row.key: self._on_float_changed(k, v))
                    self._widgets[row.key] = widget
                    form.addRow(label, widget)
                else:
                    value_label = QLabel()
                    value_label.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
                    value_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
                    self._widgets[row.key] = value_label
                    form.addRow(label, value_label)

            group_box.setLayout(form)
            container_layout.addWidget(group_box)

        container_layout.addStretch()
        scroll.setWidget(container)

        btn_layout = QHBoxLayout()
        self.btn_refresh = QPushButton(tr("btn.refresh"))
        self.btn_refresh.clicked.connect(self._refresh)
        btn_layout.addWidget(self.btn_refresh)

        btn_layout.addStretch()

        self.btn_apply = QPushButton(tr("btn.apply"))
        self.btn_apply.clicked.connect(lambda: self._apply(enable_output_after=True))
        btn_layout.addWidget(self.btn_apply)

        self.btn_apply_and_close = QPushButton(tr("btn.apply_and_close"))
        self.btn_apply_and_close.clicked.connect(self._apply_and_accept)
        btn_layout.addWidget(self.btn_apply_and_close)

        self.btn_cancel = QPushButton(tr("btn.cancel"))
        self.btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(self.btn_cancel)

        main_layout = QVBoxLayout(self)
        main_layout.addWidget(scroll)
        main_layout.addLayout(btn_layout)

    def _apply(self, enable_output_after: bool = False) -> None:
        """Write all pending changes to the instrument and refresh the dialog.

        If any write fails, an error dialog is shown and the remaining
        pending changes are still attempted.  After finishing, the pending
        buffer is cleared and the dialog is re-read from the instrument.

        If enable_output_after is True and Auto Tune (pid_cal=4) was
        successfully written, the TCM output (SW) is switched ON so that
        autotuning starts immediately.
        """
        errors: list[str] = []
        pid_cal_set_to_auto_tune = False
        for key, value in list(self._pending.items()):
            row = next((r for r in self._rows if r.key == key), None)
            if row and row.setter:
                try:
                    row.setter(value)
                    if key == "pid_cal" and value == 4:
                        pid_cal_set_to_auto_tune = True
                except Exception as exc:
                    errors.append(f"{row.label_key or key}: {exc}")
        self._pending.clear()

        if pid_cal_set_to_auto_tune:
            parent = self.parent()
            if parent is not None and hasattr(parent, "set_auto_tune_active"):
                parent.set_auto_tune_active(True)
            if enable_output_after:
                try:
                    self.tcm.set_sw(1)
                    # Start polling Auto Tune progress so the user sees percentages
                    self._tune_timer.start(1000)
                except Exception as exc:
                    errors.append(tr("err.auto_tune_enable_output_failed").format(exc=exc))

        if errors:
            QMessageBox.warning(self, tr("err.generic"), "\n".join(errors))
        self._refresh()

    def _apply_and_accept(self) -> None:
        # "Apply and Close": write parameters but do NOT switch the output ON.
        # Autotuning will start when the user switches the output ON in the main window.
        self._apply(enable_output_after=False)
        self.accept()

    def _refresh(self) -> None:
        """Read all parameters from the instrument and update widgets."""
        # Read SW state once to decide whether RW (when OFF) widgets should be enabled
        sw_enabled = False
        try:
            sw_enabled = bool(self.tcm.get_sw())
        except Exception:
            pass

        for row in self._rows:
            try:
                value = row.getter()
                widget = self._widgets[row.key]
                if row.options is not None:
                    # QComboBox: find index matching the value
                    widget.blockSignals(True)
                    for i in range(widget.count()):
                        if widget.itemData(i) == value:
                            widget.setCurrentIndex(i)
                            break
                    widget.blockSignals(False)
                elif row.is_bool:
                    widget.blockSignals(True)
                    widget.setChecked(bool(value))
                    widget.blockSignals(False)
                elif row.is_int:
                    widget.blockSignals(True)
                    widget.setValue(int(value))
                    widget.blockSignals(False)
                else:
                    if isinstance(widget, QDoubleSpinBox):
                        widget.blockSignals(True)
                        widget.setValue(float(value))
                        widget.blockSignals(False)
                    else:
                        widget.setText(f"{value}")

                # Enable/disable RW (when OFF) widgets based on SW state
                if row.rw_only_when_sw_off and isinstance(widget, (QDoubleSpinBox, QSpinBox, QCheckBox, QComboBox)):
                    widget.setEnabled(not sw_enabled)
            except Exception:
                widget = self._widgets[row.key]
                if isinstance(widget, QLabel):
                    widget.setText("\u2014")
                elif isinstance(widget, QCheckBox):
                    widget.blockSignals(True)
                    widget.setChecked(False)
                    widget.blockSignals(False)
                elif isinstance(widget, (QSpinBox, QDoubleSpinBox)):
                    widget.blockSignals(True)
                    widget.setValue(0)
                    widget.blockSignals(False)

    def _refresh_tune_status(self) -> None:
        """Poll Auto Tune progress (%) while the dialog is open.

        Stops automatically when progress reaches 100 (tuning finished).
        """
        row = next((r for r in self._rows if r.key == "tune_status"), None)
        if row is None or row.key not in self._widgets:
            return
        try:
            value = int(row.getter())
        except Exception:
            return
        widget = self._widgets[row.key]
        if isinstance(widget, QLabel):
            widget.setText(f"{value}")
        if value >= 100:
            self._tune_timer.stop()

    def _on_bool_changed(self, key: str, state: int) -> None:
        self._pending[key] = 1 if state else 0

    def _on_int_changed(self, key: str, value: int) -> None:
        self._pending[key] = value

    def _on_float_changed(self, key: str, value: float) -> None:
        self._pending[key] = value

    def _on_option_changed(self, key: str, index: int) -> None:
        row = next((r for r in self._rows if r.key == key), None)
        if row and row.options:
            self._pending[key] = row.options[index][1]

    def closeEvent(self, event) -> None:
        """Stop the Auto Tune progress timer when the dialog is closed."""
        self._tune_timer.stop()
        super().closeEvent(event)
