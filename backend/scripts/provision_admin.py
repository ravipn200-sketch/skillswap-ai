"""Trusted server-side CLI script to provision a super_admin account in PostgreSQL."""
import asyncio
import sys
from datetime import datetime, timezone

from app.core.database import close_postgres_connection, connect_to_postgres, get_database
from app.core.security import hash_password
from app.models.user import build_user_document


async def provision_super_admin(email: str, full_name: str, password: str) -> None:
    await connect_to_postgres()
    db = get_database()
    if db is None:
        print("Failed to connect to PostgreSQL.")
        sys.exit(1)

    norm_email = email.strip().lower()
    existing = await db.users.find_one({"email": norm_email})
    now = datetime.now(timezone.utc)
    if existing:
        await db.users.update_one(
            {"_id": existing["_id"]},
            {"$set": {"role": "super_admin", "account_status": "active", "updated_at": now}},
        )
        print(f"Promoted existing user '{norm_email}' to super_admin.")
    else:
        doc = build_user_document(
            full_name=full_name,
            email=norm_email,
            password_hash=hash_password(password),
            role="super_admin",
        )
        await db.users.insert_one(doc)
        print(f"Created new super_admin account '{norm_email}'.")

    await close_postgres_connection()


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python -m scripts.provision_admin <email> <full_name> <password>")
        sys.exit(1)
    asyncio.run(provision_super_admin(sys.argv[1], sys.argv[2], sys.argv[3]))
