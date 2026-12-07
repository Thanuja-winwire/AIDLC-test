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
from app.models import Course, User  # noqa: E402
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
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def instructor(db_session):
    user = User(name="Ida Instructor", email="ida@example.com", password_hash="x", role="instructor")
    db_session.add(user)
    db_session.commit()
    return user


@pytest.fixture()
def make_course(db_session, instructor):
    def _make(title, description="", category="General", status="published"):
        course = Course(
            title=title,
            description=description,
            category=category,
            status=status,
            instructor_id=instructor.id,
        )
        db_session.add(course)
        db_session.commit()
        return course

    return _make


@pytest.fixture()
def make_user(db_session):
    def factory(name="User", email="user@example.com", role="student"):
        user = models.User(
            name=name, email=email, password_hash=hash_password("secret123"), role=role
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user

    return factory


@pytest.fixture()
def auth_headers():
    def factory(user):
        return {"Authorization": f"Bearer {create_access_token(user.id, user.role)}"}

    return factory
