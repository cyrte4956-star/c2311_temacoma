
import subprocess
import json
import time

from PySide6.QtCore import QObject, Signal, QTimer

from config import (
    UPDATE_INTERVAL,
    BATTERY_SCAN_INTERVAL
)


class DeviceMonitor(QObject):

    devices_updated = Signal(list)

    AUDIO_KEYWORDS = (
        "headphone",
        "headset",
        "earbuds",
        "airpods",
        "buds",
        "jbl",
        "sony",
        "soundcore",
        "galaxy",
        "гарнитур",
        "наушник",
        "навушник",
        "audio"
    )

    def __init__(self, database):

        super().__init__()

        self.db = database

        self.last_battery_scan = 0

        self.current_mouse_clicks = 0
        self.current_keyboard_presses = 0

        self.mouse_enabled = True
        self.keyboard_enabled = True

        self.bluetooth_devices = []

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update)

    # -------------------------
    # ЗАПУСК И ОСТАНОВКА
    # -------------------------

    def start(self):

        self.scan_bluetooth()

        self.last_battery_scan = time.monotonic()

        self.timer.start(UPDATE_INTERVAL)

        self.update()

    def stop(self):

        self.timer.stop()

    # -------------------------
    # ОТСЛЕЖИВАНИЕ СОБЫТИЙ
    # -------------------------

    def register_event(self, event):

        if event in ("left", "right", "middle"):

            self.current_mouse_clicks += 1

        elif event == "keyboard":

            self.current_keyboard_presses += 1

    # -------------------------
    # ПОИСК BLUETOOTH
    # -------------------------

    def scan_bluetooth(self):

        script = r"""
        $ErrorActionPreference = 'SilentlyContinue'

        $devices = @(
            Get-PnpDevice -Class Bluetooth |
            Where-Object { $_.Status -eq 'OK' } |
            ForEach-Object {

                $name = $_.FriendlyName
                $instance = $_.InstanceId
                $battery = $null

                $properties = @(
                    'DEVPKEY_Device_BatteryLife',
                    'System.Devices.Aep.BatteryLife'
                )

                foreach ($property in $properties) {

                    $result = Get-PnpDeviceProperty `
                        -InstanceId $instance `
                        -KeyName $property

                    if ($null -ne $result.Data) {

                        $value = $result.Data

                        if ($value -is [array]) {
                            $value = $value[0]
                        }

                        $parsed = 0

                        if ([int]::TryParse(
                            [string]$value,
                            [ref]$parsed
                        )) {

                            if ($parsed -ge 0 -and $parsed -le 100) {

                                $battery = $parsed
                                break

                            }
                        }
                    }
                }

                [PSCustomObject]@{
                    name = $name
                    battery = $battery
                    connection = 'Bluetooth'
                    status = 'Подключено'
                }
            }
        )

        ConvertTo-Json -InputObject $devices -Compress -Depth 3
        """

        try:

            result = subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-Command",
                    script
                ],
                capture_output=True,
                text=True,
                timeout=8,
                creationflags=subprocess.CREATE_NO_WINDOW
            )

            if result.returncode != 0:
                return

            output = result.stdout.strip()

            if not output:
                self.bluetooth_devices = []
                return

            data = json.loads(output)

            if isinstance(data, dict):
                data = [data]

            if isinstance(data, list):

                self.bluetooth_devices = [
                    device
                    for device in data
                    if isinstance(device, dict)
                    and device.get("name")
                ]

        except (
            subprocess.TimeoutExpired,
            subprocess.SubprocessError,
            json.JSONDecodeError,
            OSError
        ):

            pass

    # -------------------------
    # ОПРЕДЕЛЕНИЕ НАУШНИКОВ
    # -------------------------

    def is_audio_device(self, device):

        name = str(
            device.get("name", "")
        ).lower()

        return any(
            keyword in name
            for keyword in self.AUDIO_KEYWORDS
        )

    # -------------------------
    # ОБНОВЛЕНИЕ УСТРОЙСТВ
    # -------------------------

    def update(self):

        now = time.monotonic()

        if (
            now - self.last_battery_scan
            >= BATTERY_SCAN_INTERVAL
        ):

            self.scan_bluetooth()

            self.last_battery_scan = now

        devices = []

        # Проводная мышь

        if self.mouse_enabled:

            devices.append({

                "name": "Mouse",

                "battery": 100,

                "connection": "Wired",

                "status": "Active",

                "virtual": True,

                "wired": True,

                "icon": "mouse"

            })

        # Проводная клавиатура

        if self.keyboard_enabled:

            devices.append({

                "name": "Keyboard",

                "battery": 100,

                "connection": "Wired",

                "status": "Active",

                "virtual": True,

                "wired": True,

                "icon": "keyboard"

            })

        # Bluetooth-наушники

        for device in self.bluetooth_devices:

            if not self.is_audio_device(device):
                continue

            devices.append({

                "name": device.get(
                    "name",
                    "Bluetooth"
                ),

                "battery": device.get("battery"),

                "connection": "Bluetooth",

                "status": device.get(
                    "status",
                    "Unknown"
                ),

                "virtual": False,

                "wired": False,

                "icon": "headphones"

            })

        self.devices_updated.emit(devices)
