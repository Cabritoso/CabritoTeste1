from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional, List, Literal
from datetime import datetime
from uuid import uuid4


# User Models
class UserBase(BaseModel):
    email: EmailStr
    name: str


class UserCreate(UserBase):
    password: str


class User(UserBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    preferences: dict = Field(default_factory=dict)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: User


# Chat Models
class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid4()))
    user_id: str
    assistant: Literal["juliana", "mariana", "fred"]
    role: Literal["user", "assistant"]
    content: str
    metadata: Optional[dict] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    assistant: Literal["juliana", "mariana", "fred"]
    message: str
    mode: Literal["conciso", "detalhado", "passo-a-passo"] = "conciso"


class AssistantResponse(BaseModel):
    assistente: str
    resumo: str
    detalhe: str
    acao_sugerida: Optional[str] = None
    confianca: float
    data_referencia: Optional[str] = None
    fontes: List[str] = Field(default_factory=list)
    conversational_text: str


# Preference Models
class PreferenceUpdate(BaseModel):
    assistant: Optional[Literal["juliana", "mariana", "fred"]] = None
    key: str
    value: str


class Preference(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid4()))
    user_id: str
    assistant: Literal["juliana", "mariana", "fred"]
    settings: dict = Field(default_factory=dict)


# Notification Models
class NotificationCreate(BaseModel):
    type: Literal["stock_alert", "fashion_trend", "general"]
    assistant: Literal["juliana", "mariana", "fred"]
    message: str
    metadata: Optional[dict] = None


class Notification(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid4()))
    user_id: str
    type: Literal["stock_alert", "fashion_trend", "general"]
    assistant: Literal["juliana", "mariana", "fred"]
    message: str
    metadata: Optional[dict] = None
    read: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Market Data Models (for Fred)
class StockQuote(BaseModel):
    symbol: str
    price: float
    change_pct: float
    volume: int
    last_updated: str


class StockAnalysis(BaseModel):
    symbol: str
    recommendation: str
    risk_level: Literal["baixa", "média", "alta"]
    confidence_score: float
    reasoning: str
    technical_data: dict
    sources: List[str]


# Fashion Data Models (for Mariana)
class FashionItem(BaseModel):
    name: str
    category: str
    trend_status: Literal["em_alta", "estavel", "saindo"]
    description: str


class FashionLookbook(BaseModel):
    occasion: str
    season: str
    pieces: List[str]
    style_notes: str
    color_palette: List[str]
    budget_level: Literal["economica", "intermediaria", "premium"]
