
from getpass import getpass

from sqlalchemy import func, select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import User, UserRole, Role
from app.services.auth_service import revoke_all_refresh_tokens

from datetime import datetime, timezone


def main() -> None:
    db = SessionLocal()

    try:
        # Display existing accounts.
        accounts = db.execute(
            select(User.username, User.full_name, Role.name)
            .join(UserRole, UserRole.user_id == User.id)
            .join(Role, Role.id == UserRole.role_id)
            .order_by(User.id)
        ).all()

        print("\n========== EXISTING ACCOUNTS ==========\n")

        for username, full_name, role in accounts:
            print(
                f"Username: {username} | "
                f"Name: {full_name} | "
                f"Role: {role}"
            )

        print("\n=======================================\n")

        username = input("Enter the exact username: ").strip().lower()

        if not username:
            print("Username cannot be empty.")
            return

        new_password = getpass("Enter new password: ")
        confirm_password = getpass("Confirm new password: ")

        if len(new_password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if new_password != confirm_password:
            print("Passwords do not match.")
            return

        # IMPORTANT:
        # The account-list query above automatically starts a transaction.
        # Roll it back before explicitly beginning the password-reset transaction.
        db.rollback()

        with db.begin():
            user = db.scalar(
                select(User)
                .where(func.lower(User.username) == username)
                .with_for_update()
            )

            if user is None:
                raise ValueError(
                    f"Account '{username}' does not exist."
                )

            user.password_hash = hash_password(new_password)
            user.token_version += 1
            user.password_changed_at = datetime.now(timezone.utc)

            user.failed_login_attempts = 0
            user.locked_until = None

            revoke_all_refresh_tokens(db, user.id)

        print("\nPassword reset successfully.")
        print(f"Username: {username}")
        print("Existing refresh tokens have been revoked.")

    except ValueError as exc:
        print(f"\nPassword reset failed: {exc}")

    except Exception:
        print("\nPassword reset failed. Database transaction rolled back.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
