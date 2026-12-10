from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from main import app

test_engine = create_engine("sqlite:///./test_leave_management.db", connect_args={"check_same_thread": False})
TestSession = sessionmaker(bind=test_engine, autoflush=False)


def get_test_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = get_test_db
client = TestClient(app)


def reset_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)


def sample_leave(days=3, status="Pending"):
    return {
        "employee_name": "Asha Rao",
        "department": "Finance",
        "leave_type": "Sick Leave",
        "number_of_days": days,
        "approval_status": status,
    }


def test_home():
    response = client.get("/")
    assert response.status_code == 200


def test_apply_for_leave():
    reset_database()
    response = client.post("/leaves", json=sample_leave())
    assert response.status_code == 201
    data = response.json()
    assert data["leave_id"] == 1
    assert data["employee_name"] == "Asha Rao"
    assert data["approval_status"] == "Pending"


def test_status_defaults_to_pending():
    reset_database()
    leave = sample_leave()
    del leave["approval_status"]
    response = client.post("/leaves", json=leave)
    assert response.status_code == 201
    assert response.json()["approval_status"] == "Pending"


def test_get_all_leaves():
    reset_database()
    assert client.get("/leaves").json() == []
    client.post("/leaves", json=sample_leave())
    client.post("/leaves", json=sample_leave(days=5))
    response = client.get("/leaves")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_leave_by_id():
    reset_database()
    client.post("/leaves", json=sample_leave())
    response = client.get("/leaves/1")
    assert response.status_code == 200
    assert response.json()["department"] == "Finance"


def test_get_leave_invalid_id_returns_404():
    reset_database()
    response = client.get("/leaves/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Leave request with ID 999 not found"


def test_update_leave_status():
    reset_database()
    client.post("/leaves", json=sample_leave())
    response = client.put("/leaves/1", json={"approval_status": "Approved"})
    assert response.status_code == 200
    assert response.json()["approval_status"] == "Approved"
    assert client.get("/leaves/1").json()["approval_status"] == "Approved"


def test_update_with_invalid_status_is_rejected():
    reset_database()
    client.post("/leaves", json=sample_leave())
    response = client.put("/leaves/1", json={"approval_status": "Maybe"})
    assert response.status_code == 422
    assert client.get("/leaves/1").json()["approval_status"] == "Pending"


def test_update_invalid_id_returns_404():
    reset_database()
    response = client.put("/leaves/999", json={"approval_status": "Approved"})
    assert response.status_code == 404


def test_delete_leave():
    reset_database()
    client.post("/leaves", json=sample_leave())
    response = client.delete("/leaves/1")
    assert response.status_code == 200
    assert client.get("/leaves/1").status_code == 404


def test_delete_invalid_id_returns_404():
    reset_database()
    response = client.delete("/leaves/999")
    assert response.status_code == 404


def test_leave_days_boundaries_are_allowed():
    reset_database()
    assert client.post("/leaves", json=sample_leave(days=1)).status_code == 201
    assert client.post("/leaves", json=sample_leave(days=30)).status_code == 201


def test_leave_days_outside_range_are_rejected():
    reset_database()
    assert client.post("/leaves", json=sample_leave(days=0)).status_code == 422
    assert client.post("/leaves", json=sample_leave(days=31)).status_code == 422
    assert client.post("/leaves", json=sample_leave(days=-5)).status_code == 422
    assert client.get("/leaves").json() == []


def test_invalid_status_on_create_is_rejected():
    reset_database()
    response = client.post("/leaves", json=sample_leave(status="approved"))
    assert response.status_code == 422


def test_missing_or_blank_fields_are_rejected():
    reset_database()
    leave = sample_leave()
    del leave["employee_name"]
    assert client.post("/leaves", json=leave).status_code == 422
    leave = sample_leave()
    leave["department"] = "   "
    assert client.post("/leaves", json=leave).status_code == 422


def test_non_number_id_is_rejected():
    response = client.get("/leaves/abc")
    assert response.status_code == 422


def test_get_pending_leaves():
    reset_database()
    client.post("/leaves", json=sample_leave(status="Pending"))
    client.post("/leaves", json=sample_leave(status="Approved"))
    client.post("/leaves", json=sample_leave(status="Rejected"))
    client.post("/leaves", json=sample_leave(status="Pending"))
    response = client.get("/leaves/pending")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    for leave in data:
        assert leave["approval_status"] == "Pending"
