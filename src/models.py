"""
Pydantic models for data validation in AI Finance Manager
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum

class TransactionCategory(str, Enum):
    """Standard transaction categories"""
    FOOD = "Food"
    GROCERIES = "Groceries"
    RENT = "Rent"
    UTILITIES = "Utilities"
    SHOPPING = "Shopping"
    ENTERTAINMENT = "Entertainment"
    TRANSPORT = "Transport"
    HEALTH = "Health"
    INVESTMENTS = "Investments"
    INCOME = "Income"
    BILLS = "Bills"
    OTHER = "Other"

class Transaction(BaseModel):
    """Single transaction model"""
    date: datetime
    description: str = Field(..., min_length=1)
    amount: float
    category: Optional[TransactionCategory] = None
    
    @validator('amount')
    def amount_must_be_nonzero(cls, v):
        if v == 0:
            raise ValueError('Amount cannot be zero')
        return v
    
    class Config:
        use_enum_values = True

class BudgetItem(BaseModel):
    """Budget category item"""
    category: str
    current_spend: float = Field(..., ge=0)
    recommended_limit: float = Field(..., ge=0)
    notes: Optional[str] = None

class FinancialData(BaseModel):
    """Complete financial data model"""
    monthly_income: float = Field(..., gt=0)
    transactions: List[Transaction]
    dependants: int = Field(default=0, ge=0)
    
    @validator('monthly_income')
    def income_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('Monthly income must be positive')
        return v

class BudgetAnalysis(BaseModel):
    """Budget analysis result"""
    category_totals: Dict[str, float]
    total_expenses: float
    total_income: float
    savings_rate: float
    budget_items: List[BudgetItem]

class SavingsGoal(BaseModel):
    """Savings goal model"""
    name: str = Field(..., min_length=1)
    target_amount: float = Field(..., gt=0)
    current_amount: float = Field(default=0.0, ge=0)
    deadline: Optional[datetime] = None
    monthly_contribution: Optional[float] = None

class ChatMessage(BaseModel):
    """Chat message model"""
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str = Field(..., min_length=1)
    timestamp: datetime = Field(default_factory=datetime.now)

class SessionState(BaseModel):
    """Session state model"""
    session_id: str
    user_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime = Field(default_factory=datetime.now)
    chat_history: List[ChatMessage] = Field(default_factory=list)
    financial_data: Optional[FinancialData] = None
    
    class Config:
        arbitrary_types_allowed = True
