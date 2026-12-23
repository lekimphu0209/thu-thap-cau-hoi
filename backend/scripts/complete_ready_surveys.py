import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.services.catalog_service import CatalogService
from app.services.survey_service import SurveyService


async def main(apply: bool) -> None:
    async with SessionLocal() as db:
        service = SurveyService(db, CatalogService(db))
        drafts = await service.ready_drafts()
        for draft in drafts:
            print(f"- {draft.doctor.full_name} ({draft.doctor.email}), điền lần cuối: {draft.updated_at}")
            if apply:
                await service.complete(draft, completed_at=draft.updated_at)
        if apply:
            await db.commit()
    state = "Đã ghi nhận hoàn thành" if apply else "Đã điền đủ nhưng chưa được ghi nhận"
    print(f"{state}: {len(drafts)} bác sĩ.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    asyncio.run(main(parser.parse_args().apply))
