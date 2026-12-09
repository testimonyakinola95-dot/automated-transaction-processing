
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import Base, engine, get_db
from app.models import Transaction
from app.schemas import TransactionCreate, TransactionResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Transaction Processing System",
    description="A containerised transaction processing application",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Transaction Processing API is running!",
        "status": "healthy"
    }


@app.get("/health")
def health_check():
    return {"status": "UP"}


@app.post("/transactions", response_model=TransactionResponse, status_code=201)
def create_transaction(
    transaction: TransactionCreate,
    db: Session = Depends(get_db)
):
    new_transaction = Transaction(
        reference=transaction.reference,
        amount=transaction.amount,
        status="successful"
    )

    db.add(new_transaction)

    try:
        db.commit()
        db.refresh(new_transaction)
        return new_transaction

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Transaction reference already exists"
        )


@app.get("/transactions", response_model=list[TransactionResponse])
def get_transactions(db: Session = Depends(get_db)):
    return db.query(Transaction).order_by(
        Transaction.created_at.desc()
    ).all()


@app.get("/transactions/{transaction_id}", response_model=TransactionResponse)
def get_transaction(transaction_id: int, db: Session = Depends(get_db)):
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id
    ).first()

    if transaction is None:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return transaction

