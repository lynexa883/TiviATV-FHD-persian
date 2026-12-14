from Components.Converter.Converter import Converter
from Components.Element import cached
from enigma import iServiceInformation
from Tools.Transponder import ConvertToHumanReadable


class TiviAtvChannelInfo(Converter):

    def __init__(self, type):
        Converter.__init__(self, type)
        self.mode = type

    @cached
    def getText(self):
        try:
            ref = self.source.service
            info = self.source.info

            if not ref or not info:
                return ""

            raw = info.getInfoObject(
                ref, iServiceInformation.sTransponderData
            )

            if not raw:
                return ""

            data = ConvertToHumanReadable(raw)
            if not data:
                return ""

            if self.mode == "Satellite":
                return str(data.get("orbital_position", ""))

            if self.mode == "Frequency":
                frequency = data.get("frequency")
                if frequency is None:
                    return ""

                frequency = int(round(float(frequency) / 1000))
                polarization = data.get("polarization_abbreviation", "")
                symbol_rate = data.get("symbol_rate")
                if symbol_rate is None:
                    return "%d MHz %s" % (frequency, polarization)

                symbol_rate = float(symbol_rate)
                if symbol_rate > 1000000:
                    symbol_rate /= 1000

                return "%d MHz %s %d" % (
                    frequency, polarization, int(round(symbol_rate))
                )

        except Exception:
            return ""

        return ""

    text = property(getText)
