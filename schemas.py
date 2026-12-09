import enum
from datetime import date
from pydantic import BaseModel, model_validator, Field, EmailStr
from typing import Annotated
from models import TypeTransaction

class UserSchema(BaseModel):
    name: Annotated[str, Field(min_length=2)]
    email: EmailStr
    password: Annotated[str, Field(min_length=6)]

    class Config:
        from_attributes = True

class LoginSchema(BaseModel):
    email: EmailStr
    password: Annotated[str, Field(min_length=6)]

    class Config:
        from_attributes = True

class AccountSchema(BaseModel):
    name_financial_institution: Annotated[str, Field(min_length=2)]
    balance: float
    user: Annotated[int, Field(ge=0)]

    class Config: 
        from_attributes = True

class TransactionSchema(BaseModel):
    amount: float
    date: date
    type_transaction: TypeTransaction
    account: Annotated[int, Field(ge=0)]

    class Config:
        from_attributes = True

class TagSchema(BaseModel):
    name: Annotated[str, Field(min_length=2)]

    class Config:
        from_attributes = True

class TransactionTagSchema(BaseModel):
    tag: Annotated[int, Field(ge=0)]
    transaction: Annotated[int, Field(ge=0)]

    class Config:
        from_attributes = True

class LimitSchema(BaseModel):
    start: date
    finish: date
    value: Annotated[float, Field(gt=0)]
    alert: Annotated[float, Field(ge=0)]
    user: Annotated[int, Field(ge=0)]

    @model_validator(mode="after")
    def check_alert(self):
        if self.value < self.alert:
            raise ValueError("The value of the limit have to be greater than the threshold alert")
        return self

    @model_validator(mode="after")
    def check_dates(self):
        if self.start > self.finish:
            raise ValueError("The date of the start period of the limit has to be before the finish period")
        return self

    class Config:
        from_attributes = True