from Components.Converter.Converter import Converter
from Components.Converter.Poll import Poll
from Components.Element import cached
import socket
import struct
import fcntl

class TiviAtvSystemInfo(Poll, Converter, object):

    def __init__(self, type):
        Converter.__init__(self, type)
        Poll.__init__(self)
        self.poll_interval = 1000
        self.poll_enabled = True
        self.mode = type
        self.cpu_previous = None

    def readCPU(self):
        try:
            with open("/proc/stat") as f:
                values = list(map(int, f.readline().split()[1:]))
            idle = values[3] + values[4]
            total = sum(values)

            previous = self.cpu_previous
            self.cpu_previous = (total, idle)

            if previous is None:
                return None

            dt = total - previous[0]
            di = idle - previous[1]

            if dt <= 0:
                return None

            return max(0, min(100, int(round(100.0 * (dt - di) / dt))))
        except Exception:
            return None

    def readTemp(self):
        paths = (
            "/sys/class/thermal/thermal_zone0/temp",
            "/proc/stb/sensors/temp0/value"
        )
        for path in paths:
            try:
                with open(path) as f:
                    value = float(f.read().strip())
                if value > 200:
                    value /= 1000.0
                return value
            except Exception:
                pass
        return None

    def readIP(self):
        interfaces = []
        try:
            with open("/proc/net/route") as f:
                next(f)
                for line in f:
                    fields = line.split()
                    if len(fields) > 3 and fields[1] == "00000000":
                        interfaces.append(fields[0])
        except Exception:
            pass

        interfaces.extend(["eth0", "wlan0", "ra0"])

        for interface in dict.fromkeys(interfaces):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                request = struct.pack("256s", interface[:15].encode())
                result = fcntl.ioctl(sock.fileno(), 0x8915, request)
                sock.close()
                address = socket.inet_ntoa(result[20:24])
                if address != "0.0.0.0":
                    return address
            except Exception:
                pass
        return None

    @cached
    def getText(self):
        if self.mode == "CPU":
            value = self.readCPU()
            return "" if value is None else "CPU %d%%" % value

        if self.mode == "TEMP":
            value = self.readTemp()
            return "" if value is None else "%.1f°C" % value

        if self.mode == "IP":
            return self.readIP() or "IP: --"

        return ""

    text = property(getText)
