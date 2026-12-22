# Barca Scoreboard - shows FC Barcelona's latest result on a page served by a Raspberry Pi Pico W.
# The onboard LED stays on after a win.
import network, socket, time, ntptime, requests, gc
from machine import Pin

try:
    from secrets import SSID, PASSWORD, API_KEY
except ImportError:
    raise SystemExit("Copy secrets.example.py to secrets.py and fill it in.")

TEAM_ID = 81                 # FC Barcelona on football-data.org
REFRESH_MS = 10 * 60 * 1000  # check for new results every 10 minutes
led = Pin("LED", Pin.OUT)


def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(SSID, PASSWORD)
    while not wlan.isconnected():
        print("Connecting to Wi-Fi...")
        time.sleep(1)
    return wlan


def set_clock():
    while True:
        try:
            ntptime.settime()
            return
        except Exception:
            print("Setting clock...")
            time.sleep(2)


def day(offset):
    t = time.localtime(time.time() + offset * 86400)
    return "{:04}-{:02}-{:02}".format(t[0], t[1], t[2])


def last_game():
    """Returns (headline, score line, competition and date) for the latest finished match."""
    gc.collect()
    url = ("https://api.football-data.org/v4/teams/{}/matches"
           "?status=FINISHED&dateFrom={}&dateTo={}").format(TEAM_ID, day(-45), day(1))
    r = requests.get(url, headers={"X-Auth-Token": API_KEY})
    try:
        if r.status_code != 200:
            raise RuntimeError("API error {}".format(r.status_code))
        games = r.json()["matches"]
    finally:
        r.close()

    if not games:
        led.off()
        return "No recent games", "", ""

    g = max(games, key=lambda m: m["utcDate"])
    home, away, s = g["homeTeam"], g["awayTeam"], g["score"]
    side = "HOME_TEAM" if home["id"] == TEAM_ID else "AWAY_TEAM"
    led.value(1 if s["winner"] == side else 0)

    if s["winner"] == "DRAW":
        result = "Draw"
    elif s["winner"] == side:
        result = "Barca won!"
    else:
        result = "Barca lost"
    score = "{} {} - {} {}".format(home["shortName"], s["fullTime"]["home"],
                                   s["fullTime"]["away"], away["shortName"])
    return result, score, g["competition"]["name"] + ", " + g["utcDate"][:10]


PAGE = """<!DOCTYPE html><meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<meta http-equiv="refresh" content="60">
<body style="background:#004d98;color:white;font-family:sans-serif;text-align:center;padding-top:20vh">
<h2 style="color:#edbb00">{}</h2><h1>{}</h1><p>{}</p>"""


def main():
    wlan = connect_wifi()
    set_clock()

    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", 80))
    server.listen(2)
    server.settimeout(1)
    print("Open http://" + wlan.ifconfig()[0])

    info, checked = ("Loading...", "", ""), None
    while True:
        if checked is None or time.ticks_diff(time.ticks_ms(), checked) > REFRESH_MS:
            try:
                info = last_game()
                print(info)
            except Exception as e:
                print("Update failed:", e)   # keep showing the last good score
                if checked is None:
                    info = ("Couldn't get the score", str(e), "")
            checked = time.ticks_ms()

        try:
            conn, _ = server.accept()
        except OSError:
            continue
        try:
            conn.settimeout(2)
            conn.recv(1024)
            conn.sendall(("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n"
                          "Connection: close\r\n\r\n" + PAGE.format(*info)).encode())
        except OSError:
            pass
        finally:
            conn.close()


main()
