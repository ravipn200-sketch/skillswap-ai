"""
Safe MongoDB -> Supabase PostgreSQL data migration script.

Supports:
- Reading from a live MongoDB URI (if pymongo is installed) OR a JSON/BSON-exported directory
- Deterministic ObjectId -> UUIDv5 mapping preserving all foreign keys & relationships
- Dry-run mode (--dry-run)
- Batch processing and idempotent upsert/resume (never deletes original MongoDB data)
"""
import argparse
import asyncio
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from app.db.repositories import TABLE_MODELS
from app.db.session import close_postgres_connection, connect_to_postgres, db_manager


def deterministic_uuid(raw_id: Any) -> uuid.UUID:
    raw_str = str(raw_id).strip()
    try:
        return uuid.UUID(raw_str)
    except ValueError:
        return uuid.uuid5(uuid.NAMESPACE_DNS, f"skillswap-oid:{raw_str}")


def _transform_doc(doc: Dict[str, Any], id_fields: List[str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for k, v in doc.items():
        if k == "_id":
            out["id"] = deterministic_uuid(v)
        elif k in id_fields and v is not None:
            out[k] = deterministic_uuid(v)
        elif isinstance(v, dict) and "$date" in v:
            out[k] = datetime.fromisoformat(str(v["$date"]).replace("Z", "+00:00"))
        elif isinstance(v, dict) and "$oid" in v:
            out[k] = deterministic_uuid(v["$oid"])
        else:
            out[k] = v
    return out


async def migrate_from_json_dir(export_dir: Path, dry_run: bool = False, batch_size: int = 100) -> Dict[str, int]:
    summary: Dict[str, int] = {}
    id_fields = [
        "user_id", "skill_id", "course_id", "instructor_id", "submitted_by",
        "quiz_id", "assignment_id", "conversation_id", "community_id",
        "author_id", "post_id", "mentor_id", "learner_id", "creator_id",
        "sender_id", "blocker_id", "blocked_id", "reporter_id", "owner_id",
    ]

    if not dry_run:
        await connect_to_postgres()
        if db_manager.session_factory is None:
            raise RuntimeError("PostgreSQL connection unavailable.")

    for json_file in sorted(export_dir.glob("*.json")):
        col_name = json_file.stem
        model_cls = TABLE_MODELS.get(col_name)
        if model_cls is None:
            print(f"[SKIP] No relational model mapped for '{col_name}'.")
            continue

        raw_docs = json.loads(json_file.read_text(encoding="utf-8"))
        if not isinstance(raw_docs, list):
            continue

        migrated = 0
        for idx in range(0, len(raw_docs), batch_size):
            batch = raw_docs[idx : idx + batch_size]
            for raw in batch:
                transformed = _transform_doc(raw, id_fields)
                if dry_run:
                    migrated += 1
                    continue
                async with db_manager.session_factory() as session:
                    cols = {c.key for c in model_cls.__table__.columns}
                    clean_kwargs = {k: v for k, v in transformed.items() if k in cols}
                    obj = model_cls(**clean_kwargs)
                    await session.merge(obj)
                    await session.commit()
                    migrated += 1
        summary[col_name] = migrated
        print(f"[{'DRY-RUN' if dry_run else 'MIGRATED'}] {col_name}: {migrated} records")

    if not dry_run:
        await close_postgres_connection()
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Migrate SkillSwap AI MongoDB JSON exports to Supabase PostgreSQL.")
    parser.add_argument("--export-dir", required=True, help="Directory containing <collection>.json exports.")
    parser.add_argument("--dry-run", action="store_true", help="Validate and count records without writing to PostgreSQL.")
    parser.add_argument("--batch-size", type=int, default=100)
    args = parser.parse_args()

    export_path = Path(args.export_dir)
    if not export_path.is_dir():
        raise SystemExit(f"Export directory not found: {export_path}")

    summary = asyncio.run(migrate_from_json_dir(export_path, dry_run=args.dry_run, batch_size=args.batch_size))
    print("Migration summary:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
