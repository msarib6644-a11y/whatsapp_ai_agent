from getpass import getpass

from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.models.user import User
from app.core.security import hash_password


def create_platform_admin():

    db: Session = SessionLocal()

    try:

        full_name = input("Enter admin name: ").strip()

        email = input("Enter admin email: ").strip().lower()

        password = getpass("Enter admin password: ")

        confirm_password = getpass(
            "Confirm admin password: "
        )

        if len(password) < 8:

            print("Password must contain at least 8 characters.")

            return

        if password != confirm_password:

            print("Passwords do not match.")

            return

        existing = db.query(User).filter(
            User.email == email
        ).first()

        if existing:

            print("This email is already registered.")

            return

        admin = User(
            tenant_id=None,
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password),
            role="platform_admin",
            is_active=True
        )

        db.add(admin)

        db.commit()

        print("Platform administrator created successfully!")

    except Exception as e:

        db.rollback()

        print("Error:", str(e))

    finally:

        db.close()


if __name__ == "__main__":

    create_platform_admin()
