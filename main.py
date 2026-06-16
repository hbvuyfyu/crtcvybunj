import sys
import os
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def run_migrations():
    """Auto-create database tables if they don't exist."""
    from src.database.connection import execute
    schema_path = os.path.join(os.path.dirname(__file__), "sql", "schema.sql")
    if not os.path.exists(schema_path):
        logger.warning("Schema file not found, skipping migrations")
        return
    try:
        with open(schema_path, "r") as f:
            schema_sql = f.read()
        # Split by semicolons and execute each statement
        for stmt in schema_sql.split(";"):
            stmt = stmt.strip()
            if stmt and not stmt.startswith("--"):
                execute(stmt)
        logger.info("Database migrations applied successfully")
    except Exception as e:
        logger.error(f"Migration error: {e}")


def main():
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt
    from src.ui.theme import DARK_STYLE
    from src.ui.main_window import MainWindow
    from src.config import DATABASE_URL

    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLE)

    # Set application info
    app.setApplicationName("AK Jumper")
    app.setOrganizationName("AK Jumper")

    window = MainWindow()
    window.setObjectName("MainWindow")
    window.show()

    # Auto-connect if database URL is configured
    if DATABASE_URL:
        try:
            from src.database.connection import init_pool
            init_pool(DATABASE_URL)
            window.set_connected(True)
            run_migrations()
            logger.info("Auto-connected to database")
        except Exception as e:
            logger.error(f"Auto-connect failed: {e}")
            window.set_connected(False)
    else:
        window.set_connected(False)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
