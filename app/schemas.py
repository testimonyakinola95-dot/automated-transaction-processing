from pydantic import BaseModel, Field, ConfigDict
from decimal import Decimal
from datetime import datetime


class TransactionCreate(BaseModel):
    reference: str = Field(min_length=1, max_length=100)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class TransactionResponse(BaseModel):
    id: int
    reference: str
    amount: Decimal
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
