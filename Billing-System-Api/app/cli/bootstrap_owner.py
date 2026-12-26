
from getpass import getpass

from app.db.session import SessionLocal
from app.services.owner_bootstrap_service import bootstrap_owner


def main() -> None:
    print("\n========== INITIAL OWNER SETUP ==========\n")

    username = input("Owner username: ")
    full_name = input("Owner full name: ")

    password = getpass("Owner password: ")
    confirm_password = getpass("Confirm password: ")

    if password != confirm_password:
        print("\nBootstrap failed: Passwords do not match.")
        return

    db = SessionLocal()

    try:
        owner_id = bootstrap_owner(
            db=db,
            username=username,
            full_name=full_name,
            password=password,
        )

        print("\nInitial Owner created successfully.")
        print(f"Owner database ID: {owner_id}")
        print(f"Username: {username.strip().lower()}")

    except (ValueError, RuntimeError) as exc:
        print(f"\nBootstrap failed: {exc}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
