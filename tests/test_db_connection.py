"""Database tests are local fixtures only; never connect or create tables on Supabase."""
from sqlalchemy import create_engine, text


def test_local_connection():
    engine = create_engine("sqlite:///:memory:")
    try:
        with engine.connect() as connection:
            assert connection.execute(text("SELECT 1")).scalar() == 1
    finally:
        engine.dispose()
