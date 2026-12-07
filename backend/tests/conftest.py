import os
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from app import models  # noqa: E402
from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.security import create_access_token, hash_password  # noqa: E402


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = Session()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture()
def client(db_session):
    def override():
        yield db_session

    app.dependency_overrides[get_db] = override
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def _make_user(db, name, email, role):
    user = models.User(
        name=name, email=email, password_hash=hash_password("secret123"), role=role
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture()
def make_user(db_session):
    def factory(name="User", email="user@example.com", role="student"):
        return _make_user(db_session, name, email, role)

    return factory


@pytest.fixture()
def auth_headers():
    def factory(user):
        return {"Authorization": f"Bearer {create_access_token(user.id, user.role)}"}

    return factory


@pytest.fixture()
def instructor(db_session):
    return _make_user(db_session, "Ida Instructor", "ida@example.com", "instructor")


@pytest.fixture()
def make_course(db_session, instructor):
    def factory(title="Course", description="", category="", status="published"):
        course = models.Course(
            title=title,
            description=description,
            category=category,
            status=status,
            instructor_id=instructor.id,
        )
        db_session.add(course)
        db_session.commit()
        db_session.refresh(course)
        return course

    return factory
