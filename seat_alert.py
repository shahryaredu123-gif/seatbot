import os, re, time, random, html, requests

TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
URL = "https://testcisia.it/calendario.php?tolc=cents&lingua=inglese"
INTERVAL = 120        # seconds (2 minute)
RUN_MINUTES = 345     # ek run lagbhag 5 ghante 45 minute chalta hai

# Sirf khaas city/university chahiye to likho, jaise ["ROMA", "MILANO"]
# Sab ka alert chahiye to khali rakho: FILTER = ["CENT@CASA"]
FILTER = ["CENT@CASA"]

def send(msg):
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            data={"chat_id": CHAT_ID, "text": msg}, timeout=20)
        print("Telegram jawab:", r.text[:150])
    except Exception as e:
        print("Telegram error:", e)

def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()

def get_available():
    r = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    found = {}
    for part in re.split(r"<tr", r.text, flags=re.I):
        row = part.split("</tr>")[0]
        text = clean(row)
        if "POSTI DISPONIBILI" in text.upper():
            if not FILTER or any(f.upper() in text.upper() for f in FILTER):
                found[text] = True
    return found

manual = os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
alerted = set()

if manual:
    send("Test: bot ab GitHub par chal raha hai. Har 2 minute baad CISIA check karunga.")
else:
    try:
        alerted = set(get_available())
    except Exception as e:
        print("Error:", e)

end = time.time() + RUN_MINUTES * 60
while time.time() < end:
    try:
        now = get_available()
        for row in now:
            if row not in alerted:
                send("SEAT ALERT! Posti disponibili:\n" + row + "\n\nJaldi book karo: " + URL)
        alerted = set(now)
        print(time.strftime("%H:%M:%S"), "check hua, seat wali rows:", len(now))
    except Exception as e:
        print("Error:", e)
    time.sleep(INTERVAL + random.randint(-15, 15))
