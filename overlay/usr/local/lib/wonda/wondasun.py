"""Offline sunrise / sunset for WondaOS automatic dark mode (original code).

The location comes from the system timezone: tzdata's zone1970.tab / zone.tab coordinates when present,
else a small built-in table of the main zones. Default: Asia/Tehran.
Sun times use the NOAA solar calculator equations (general solar position, zenith 90.833 deg)."""
import math
import os
import datetime as dt

DEFAULT_TZ = "Asia/Tehran"

# zone -> (city, lat, lon); used when tzdata's tables are missing
ZONES = {
    "Asia/Tehran": ("Tehran", 35.69, 51.42), "Asia/Dubai": ("Dubai", 25.20, 55.27), "Asia/Baghdad": ("Baghdad", 33.31, 44.36),
    "Asia/Riyadh": ("Riyadh", 24.71, 46.68), "Asia/Kabul": ("Kabul", 34.53, 69.17), "Asia/Karachi": ("Karachi", 24.86, 67.01),
    "Asia/Kolkata": ("Kolkata", 22.57, 88.36), "Asia/Dhaka": ("Dhaka", 23.81, 90.41), "Asia/Bangkok": ("Bangkok", 13.76, 100.50),
    "Asia/Shanghai": ("Shanghai", 31.23, 121.47), "Asia/Hong_Kong": ("Hong Kong", 22.32, 114.17), "Asia/Singapore": ("Singapore", 1.35, 103.82),
    "Asia/Tokyo": ("Tokyo", 35.68, 139.69), "Asia/Seoul": ("Seoul", 37.57, 126.98), "Asia/Jakarta": ("Jakarta", -6.21, 106.85),
    "Asia/Istanbul": ("Istanbul", 41.01, 28.98), "Europe/Istanbul": ("Istanbul", 41.01, 28.98), "Asia/Baku": ("Baku", 40.41, 49.87),
    "Asia/Yerevan": ("Yerevan", 40.18, 44.51), "Asia/Tbilisi": ("Tbilisi", 41.72, 44.79), "Asia/Tashkent": ("Tashkent", 41.30, 69.24),
    "Asia/Jerusalem": ("Jerusalem", 31.78, 35.22), "Asia/Beirut": ("Beirut", 33.89, 35.50), "Asia/Qatar": ("Doha", 25.29, 51.53),
    "Europe/London": ("London", 51.51, -0.13), "Europe/Dublin": ("Dublin", 53.35, -6.26), "Europe/Paris": ("Paris", 48.86, 2.35),
    "Europe/Berlin": ("Berlin", 52.52, 13.40), "Europe/Madrid": ("Madrid", 40.42, -3.70), "Europe/Rome": ("Rome", 41.90, 12.50),
    "Europe/Amsterdam": ("Amsterdam", 52.37, 4.90), "Europe/Stockholm": ("Stockholm", 59.33, 18.07), "Europe/Moscow": ("Moscow", 55.76, 37.62),
    "Europe/Kyiv": ("Kyiv", 50.45, 30.52), "Europe/Kiev": ("Kyiv", 50.45, 30.52), "Europe/Athens": ("Athens", 37.98, 23.73),
    "Europe/Warsaw": ("Warsaw", 52.23, 21.01), "Europe/Vienna": ("Vienna", 48.21, 16.37), "Europe/Zurich": ("Zurich", 47.37, 8.54),
    "Africa/Cairo": ("Cairo", 30.04, 31.24), "Africa/Lagos": ("Lagos", 6.52, 3.38), "Africa/Nairobi": ("Nairobi", -1.29, 36.82),
    "Africa/Johannesburg": ("Johannesburg", -26.20, 28.05), "Africa/Casablanca": ("Casablanca", 33.57, -7.59),
    "America/New_York": ("New York", 40.71, -74.01), "America/Chicago": ("Chicago", 41.88, -87.63), "America/Denver": ("Denver", 39.74, -104.99),
    "America/Los_Angeles": ("Los Angeles", 34.05, -118.24), "America/Toronto": ("Toronto", 43.65, -79.38), "America/Vancouver": ("Vancouver", 49.28, -123.12),
    "America/Mexico_City": ("Mexico City", 19.43, -99.13), "America/Sao_Paulo": ("Sao Paulo", -23.55, -46.63),
    "America/Argentina/Buenos_Aires": ("Buenos Aires", -34.60, -58.38), "America/Bogota": ("Bogota", 4.71, -74.07), "America/Lima": ("Lima", -12.05, -77.04),
    "Australia/Sydney": ("Sydney", -33.87, 151.21), "Australia/Melbourne": ("Melbourne", -37.81, 144.96), "Australia/Perth": ("Perth", -31.95, 115.86),
    "Pacific/Auckland": ("Auckland", -36.85, 174.76), "Pacific/Honolulu": ("Honolulu", 21.31, -157.86),
}


def system_tz():
    try:
        z = open("/etc/timezone").read().strip()
        if z: return z
    except OSError:
        pass
    try:
        p = os.path.realpath("/etc/localtime")
        if "/zoneinfo/" in p: return p.split("/zoneinfo/", 1)[1]
    except OSError:
        pass
    return DEFAULT_TZ


def _iso6709(s):
    # +DDMM[SS]+DDDMM[SS]
    i = max(s.rfind("+"), s.rfind("-"))
    def conv(x, degs):
        sign = -1 if x[0] == "-" else 1; x = x[1:]
        d, m, sec = int(x[:degs]), int(x[degs:degs + 2]), int(x[degs + 2:degs + 4] or 0)
        return sign * (d + m / 60 + sec / 3600)
    return conv(s[:i], 2), conv(s[i:], 3)


def location(tz=None):
    """(zone, city, lat, lon) for the timezone (system zone by default)"""
    tz = tz or system_tz()
    if tz in ZONES:
        c, la, lo = ZONES[tz]; return tz, c, la, lo
    for tab in ("/usr/share/zoneinfo/zone1970.tab", "/usr/share/zoneinfo/zone.tab"):
        try:
            for line in open(tab):
                if line.startswith("#"): continue
                f = line.rstrip("\n").split("\t")
                if len(f) >= 3 and f[2] == tz:
                    la, lo = _iso6709(f[1]); return tz, tz.rsplit("/", 1)[-1].replace("_", " "), la, lo
        except (OSError, ValueError):
            continue
    c, la, lo = ZONES[DEFAULT_TZ]; return DEFAULT_TZ, c, la, lo


def _tzinfo(tz):
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(tz)
    except Exception:
        return None


def sun_times(day=None, tz=None):
    """(sunrise, sunset) as aware local datetimes for `day` (date); None, None in polar night; 'up','up' in midnight sun"""
    zone, _c, lat, lon = location(tz)
    zi = _tzinfo(zone)
    if day is None:
        day = dt.datetime.now(zi).date() if zi else dt.date.today()
    noon_local = dt.datetime(day.year, day.month, day.day, 12, tzinfo=zi) if zi else dt.datetime(day.year, day.month, day.day, 12).astimezone()
    off = noon_local.utcoffset().total_seconds() / 3600
    # NOAA: Julian day at local noon
    jd = day.toordinal() + 1721424.5 + 0.5 - off / 24
    t = (jd - 2451545.0) / 36525.0
    L0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360
    M = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    Mr = math.radians(M)
    C = math.sin(Mr) * (1.914602 - t * (0.004817 + 0.000014 * t)) + math.sin(2 * Mr) * (0.019993 - 0.000101 * t) + math.sin(3 * Mr) * 0.000289
    true_long = L0 + C
    omega = 125.04 - 1934.136 * t
    app_long = true_long - 0.00569 - 0.00478 * math.sin(math.radians(omega))
    eps0 = 23 + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60) / 60
    eps = eps0 + 0.00256 * math.cos(math.radians(omega))
    decl = math.degrees(math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(app_long))))
    y = math.tan(math.radians(eps / 2)) ** 2
    L0r = math.radians(L0)
    eqt = 4 * math.degrees(y * math.sin(2 * L0r) - 2 * e * math.sin(Mr) + 4 * e * y * math.sin(Mr) * math.cos(2 * L0r)
                           - 0.5 * y * y * math.sin(4 * L0r) - 1.25 * e * e * math.sin(2 * Mr))
    cos_ha = (math.cos(math.radians(90.833)) / (math.cos(math.radians(lat)) * math.cos(math.radians(decl)))
              - math.tan(math.radians(lat)) * math.tan(math.radians(decl)))
    if cos_ha > 1: return None, None          # sun never rises
    if cos_ha < -1: return "up", "up"         # sun never sets
    ha = math.degrees(math.acos(cos_ha))
    noon_min = 720 - 4 * lon - eqt + off * 60
    midnight = noon_local.replace(hour=0)
    rise = midnight + dt.timedelta(minutes=noon_min - 4 * ha)
    sset = midnight + dt.timedelta(minutes=noon_min + 4 * ha)
    return rise, sset


def is_dark_now(now=None, tz=None):
    zone = location(tz)[0]; zi = _tzinfo(zone)
    now = now or (dt.datetime.now(zi) if zi else dt.datetime.now().astimezone())
    rise, sset = sun_times(now.date(), zone)
    if rise is None: return True
    if rise == "up": return False
    return not (rise <= now < sset)
