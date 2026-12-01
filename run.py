"""Application entry point."""
from tkinter import Tk, messagebox

from backend.database import initialize_database


def main():
    try:
        initialize_database()
    except RuntimeError as exc:
        error_root = Tk()
        error_root.withdraw()
        messagebox.showerror("Database connection error", str(exc))
        error_root.destroy()
        raise SystemExit(1)

    # Import the UI only after the database and tables have been initialized.
    from frontend.main import root
    root.mainloop()


if __name__ == "__main__":
    main()
