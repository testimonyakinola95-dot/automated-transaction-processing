import uuid

from fastapi.testclient import TestClient

from app.main import app
from app.database import SessionLocal
from app.models import Transaction

client = TestClient(app)


def test_create_and_reject_duplicate_transaction():
    reference = f"TEST-{uuid.uuid4().hex}"

    payload = {
        "reference": reference,
        "amount": 2500.00
    }

    try:
        # First request should succeed
        response = client.post("/transactions", json=payload)

        assert response.status_code == 201
        assert response.json()["reference"] == reference

        # Second request with same reference should fail
        duplicate = client.post("/transactions", json=payload)

        assert duplicate.status_code == 409
        assert duplicate.json()["detail"] == (
            "Transaction reference already exists"
        )

    finally:
        # Remove only this test's transaction
        db = SessionLocal()
        try:
            db.query(Transaction).filter(
                Transaction.reference == reference
            ).delete()
            db.commit()
        finally:
            db.close()
