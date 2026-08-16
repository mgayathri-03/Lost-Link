"""
One-off script to create the first admin user.
Usage:  python create_admin.py admin@campus.edu "Admin Name" supersecret
"""
import sys
from app.database import SessionLocal
from app import models, auth

def main():
    if len(sys.argv) != 4:
        print("Usage: python create_admin.py <email> <name> <password>")
        sys.exit(1)

    email, name, password = sys.argv[1], sys.argv[2], sys.argv[3]
    db = SessionLocal()
    try:
        existing = db.query(models.User).filter(models.User.email == email).first()
        if existing:
            existing.role = models.RoleEnum.admin
            db.commit()
            print(f"Existing user {email} promoted to admin.")
            return

        user = models.User(
            name=name,
            email=email,
            hashed_password=auth.hash_password(password),
            role=models.RoleEnum.admin,
        )
        db.add(user)
        db.commit()
        print(f"Admin user created: {email}")
    finally:
        db.close()

if __name__ == "__main__":
    main()
