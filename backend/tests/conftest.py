import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Course, User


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
