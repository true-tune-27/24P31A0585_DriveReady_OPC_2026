"""Run all configured Care Hospitals bots (Patient, Hospital, Team) concurrently."""

import asyncio
import logging
import os

from dotenv import load_dotenv

from hospital_bot import build_hospital_app
from patient_bot import build_patient_app
from team_bot import build_team_app

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
    handlers=[logging.FileHandler("suite.log", encoding="utf-8"), logging.StreamHandler()],
)
log = logging.getLogger("suite_runner")


async def _start_app(name: str, app) -> None:
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    log.info("%s is live and polling Telegram!", name)


async def main() -> None:
    apps = []
    if os.getenv("PATIENT_BOT_TOKEN", "").strip():
        apps.append(("Patient Bot", build_patient_app()))
    if os.getenv("HOSPITAL_BOT_TOKEN", "").strip():
        apps.append(("Hospital Bot", build_hospital_app()))
    if os.getenv("TEAM_BOT_TOKEN", "").strip():
        apps.append(("Team Bot", build_team_app()))

    if not apps:
        raise RuntimeError("No bot tokens found in .env! Add PATIENT_BOT_TOKEN, HOSPITAL_BOT_TOKEN, or TEAM_BOT_TOKEN.")

    for name, app in apps:
        await _start_app(name, app)

    try:
        await asyncio.Event().wait()
    finally:
        for _, app in apps:
            await app.updater.stop()
            await app.stop()
            await app.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
