import requests
import time
from datetime import datetime, timezone, timedelta

BOT_TOKEN = "8994464713:AAH0_nGdjSivfR6hRYmvyTy-8xMFOewnztQ"
CHAT_ID = "1845327552"

MIN_FUNDING = -0.5
CHECK_MINUTE = 50
REFRESH_SECONDS = 60

last_sent_hour = None

def send_telegram(text):

    requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        data={
            "chat_id": CHAT_ID,
            "text": text
        },
        timeout=15
    )

def get_negative_funding():

    url = "https://contract.mexc.com/api/v1/contract/funding_rate"

    data = requests.get(
        url,
        timeout=15
    ).json()["data"]

    results = []

    for x in data:

        symbol = x.get("symbol")

        funding = float(
            x.get("fundingRate", 0)
        ) * 100

        cycle = x.get("collectCycle")

        if funding <= MIN_FUNDING:

            results.append({
                "symbol": symbol,
                "funding": funding,
                "cycle": cycle
            })

    results = sorted(
        results,
        key=lambda z: z["funding"]
    )

    return results

send_telegram("✅ MEXC funding scanner started")

while True:

    try:

        now_utc = datetime.now(timezone.utc)

        now_tbilisi = now_utc + timedelta(hours=4)

        print(
            "Checked:",
            now_tbilisi.strftime("%Y-%m-%d %H:%M:%S")
        )

        current_hour_key = now_tbilisi.strftime("%Y-%m-%d %H")

        if (
            CHECK_MINUTE <= now_tbilisi.minute <= CHECK_MINUTE + 1
            and last_sent_hour != current_hour_key
        ):

            coins = get_negative_funding()

            if coins:

                msg = (
                    "🚨 MEXC FUNDING ALERT 🚨\n\n"
                    f"Time: {now_tbilisi.strftime('%Y-%m-%d %H:%M')} Tbilisi\n\n"
                    f"Funding <= {MIN_FUNDING}%\n\n"
                )

                for c in coins:

                    msg += (
                        f"{c['symbol']}\n"
                        f"Funding: {c['funding']:.4f}%\n"
                        f"Cycle: {c['cycle']}h\n\n"
                    )

                msg += "SHORTS PAY LONGS"

            else:

                msg = (
                    f"✅ Checked at "
                    f"{now_tbilisi.strftime('%H:%M')} Tbilisi\n\n"
                    f"Funding <= {MIN_FUNDING}% ვერ მოიძებნა."
                )

            send_telegram(msg)

            last_sent_hour = current_hour_key

    except Exception as e:

        send_telegram(
            f"❌ ERROR:\n{e}"
        )

    time.sleep(REFRESH_SECONDS)
