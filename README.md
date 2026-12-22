# Barça Scoreboard

A Wi-Fi desk scoreboard that shows FC Barcelona's latest result. A Raspberry Pi Pico W gets match data from the [football-data.org](https://www.football-data.org) REST API and serves it as a web page you can open on your phone. The Pico's LED stays on after a win.

**Status:** work in progress.

## How it works
1. The Pico connects to Wi-Fi and sets its clock.
2. Every 10 minutes it asks the API for Barcelona's finished matches from the last 45 days.
3. It picks the most recent match, works out the result and turns the LED on for a win.
4. It runs a small web server, so any phone on the same network can see the score.
5. If the API or Wi-Fi fails, it keeps showing the last score it got.

## Setup
1. Install MicroPython for the Pico W using [Thonny](https://thonny.org).
2. Get a free API key from football-data.org.
3. Copy `secrets.example.py` to `secrets.py` and fill in your Wi-Fi details and key.
4. Save `main.py` and `secrets.py` to the Pico, then run it.
5. Open the address that Thonny prints, from a phone on the same 2.4 GHz network.

## Roadmap
- [ ] Show the score on a 1.8" colour LCD in team colours
- [ ] Move score fetching to a separate server, so the API key stays off the device
- [ ] Phone page for choosing any team
- [ ] Automated tests for postponed games and API outages

## Hardware
- Raspberry Pi Pico W or Pico 2 W
- Waveshare 1.8" LCD for Pico (planned)
