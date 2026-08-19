from sqlalchemy import select

from app.database import SessionLocal
from app.models import User, UserRole
from app.security import hash_password

db = SessionLocal()

admin = db.scalar(
    select(User).where(User.role == UserRole.ADMIN)
)

if admin:
    print("Admin already exists.")
else:
    admin = User(
        name="Admin",
        email="admin@example.com",
        phone="9999999999",
        password_hash=hash_password("ChangeMe123!"),
        role=UserRole.ADMIN,
        is_verified=True,
    )

    db.add(admin)
    db.commit()

    print("Admin created successfully.")

db.close()