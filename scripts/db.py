import os
from sqlalchemy import create_engine


def engine():
    return create_engine(os.environ["DB_URL"], future=True)
