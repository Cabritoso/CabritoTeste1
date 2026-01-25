from fastapi import FastAPI, APIRouter, Depends, HTTPException, status
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from datetime import datetime, timezone
from typing import List

from models import (
    User, UserCreate, UserLogin, Token,
    ChatMessage, ChatRequest, AssistantResponse,
    Preference, PreferenceUpdate,
    Notification, NotificationCreate,
    StockQuote, FashionLookbook
)
from auth import (
    get_password_hash, verify_password,
    create_access_token, get_current_user_id
)
from ai_service import get_ai_response
from market_service import (
    get_stock_quote, get_stock_fundamentals,
    get_intraday_data, search_stocks
)
from fashion_service import (
    get_fashion_trends, get_lookbook,
    generate_outfit_recommendation, get_trending_items
)


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI(title="TriadAI - Multi-Persona Assistant API")

# Create API router
api_router = APIRouter(prefix="/api")


# ==================== AUTH ENDPOINTS ====================

@api_router.post("/auth/register", response_model=Token)
async def register(user_data: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email}, {"_id": 0})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email já cadastrado")
    
    # Create user
    user_dict = user_data.model_dump()
    hashed_password = get_password_hash(user_dict.pop("password"))
    
    user = User(**user_dict)
    doc = user.model_dump()
    doc["hashed_password"] = hashed_password
    doc["created_at"] = doc["created_at"].isoformat()
    
    await db.users.insert_one(doc)
    
    # Create token
    access_token = create_access_token(data={"sub": user.id})
    
    return Token(access_token=access_token, user=user)


@api_router.post("/auth/login", response_model=Token)
async def login(credentials: UserLogin):
    # Find user
    user_doc = await db.users.find_one({"email": credentials.email}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=401, detail="Email ou senha incorretos")
    
    # Verify password
    if not verify_password(credentials.password, user_doc["hashed_password"]):
        raise HTTPException(status_code=401, detail="Email ou senha incorretos")
    
    # Create user object (remove sensitive data)
    user_doc.pop("hashed_password")
    if isinstance(user_doc.get("created_at"), str):
        user_doc["created_at"] = datetime.fromisoformat(user_doc["created_at"])
    user = User(**user_doc)
    
    # Create token
    access_token = create_access_token(data={"sub": user.id})
    
    return Token(access_token=access_token, user=user)


@api_router.get("/auth/me", response_model=User)
async def get_current_user(user_id: str = Depends(get_current_user_id)):
    user_doc = await db.users.find_one({"id": user_id}, {"_id": 0, "hashed_password": 0})
    if not user_doc:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    
    if isinstance(user_doc.get("created_at"), str):
        user_doc["created_at"] = datetime.fromisoformat(user_doc["created_at"])
    
    return User(**user_doc)


# ==================== CHAT ENDPOINTS ====================

@api_router.post("/chat", response_model=AssistantResponse)
async def chat_with_assistant(
    request: ChatRequest,
    user_id: str = Depends(get_current_user_id)
):
    # Get user preferences for context
    user_doc = await db.users.find_one({"id": user_id}, {"_id": 0})
    user_context = user_doc.get("preferences", {}) if user_doc else {}
    
    # Save user message
    user_message = ChatMessage(
        user_id=user_id,
        assistant=request.assistant,
        role="user",
        content=request.message
    )
    user_msg_doc = user_message.model_dump()
    user_msg_doc["timestamp"] = user_msg_doc["timestamp"].isoformat()
    await db.chat_messages.insert_one(user_msg_doc)
    
    # Get AI response
    try:
        ai_response = await get_ai_response(
            request.assistant,
            request.message,
            request.mode,
            user_context
        )
        
        # Save assistant message
        assistant_message = ChatMessage(
            user_id=user_id,
            assistant=request.assistant,
            role="assistant",
            content=ai_response.get("conversational_text", ""),
            metadata=ai_response
        )
        asst_msg_doc = assistant_message.model_dump()
        asst_msg_doc["timestamp"] = asst_msg_doc["timestamp"].isoformat()
        await db.chat_messages.insert_one(asst_msg_doc)
        
        return AssistantResponse(**ai_response)
    
    except Exception as e:
        logging.error(f"Error in chat: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Erro ao processar mensagem: {str(e)}")


@api_router.get("/chat/history/{assistant}", response_model=List[ChatMessage])
async def get_chat_history(
    assistant: str,
    user_id: str = Depends(get_current_user_id),
    limit: int = 50
):
    messages = await db.chat_messages.find(
        {"user_id": user_id, "assistant": assistant},
        {"_id": 0}
    ).sort("timestamp", -1).limit(limit).to_list(limit)
    
    # Convert timestamps
    for msg in messages:
        if isinstance(msg.get("timestamp"), str):
            msg["timestamp"] = datetime.fromisoformat(msg["timestamp"])
    
    return [ChatMessage(**msg) for msg in reversed(messages)]


@api_router.delete("/chat/history/{assistant}")
async def clear_chat_history(
    assistant: str,
    user_id: str = Depends(get_current_user_id)
):
    result = await db.chat_messages.delete_many({
        "user_id": user_id,
        "assistant": assistant
    })
    return {"deleted_count": result.deleted_count}


# ==================== PREFERENCES ENDPOINTS ====================

@api_router.get("/preferences")
async def get_preferences(user_id: str = Depends(get_current_user_id)):
    user_doc = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")
    return user_doc.get("preferences", {})


@api_router.put("/preferences")
async def update_preferences(
    update: PreferenceUpdate,
    user_id: str = Depends(get_current_user_id)
):
    # Build update path
    update_path = f"preferences.{update.key}"
    if update.assistant:
        update_path = f"preferences.{update.assistant}.{update.key}"
    
    await db.users.update_one(
        {"id": user_id},
        {"$set": {update_path: update.value}}
    )
    
    # Return updated preferences
    user_doc = await db.users.find_one({"id": user_id}, {"_id": 0})
    return user_doc.get("preferences", {})


# ==================== NOTIFICATIONS ENDPOINTS ====================

@api_router.get("/notifications", response_model=List[Notification])
async def get_notifications(
    user_id: str = Depends(get_current_user_id),
    unread_only: bool = False
):
    query = {"user_id": user_id}
    if unread_only:
        query["read"] = False
    
    notifications = await db.notifications.find(query, {"_id": 0}).sort("created_at", -1).to_list(100)
    
    for notif in notifications:
        if isinstance(notif.get("created_at"), str):
            notif["created_at"] = datetime.fromisoformat(notif["created_at"])
    
    return [Notification(**n) for n in notifications]


@api_router.post("/notifications", response_model=Notification)
async def create_notification(
    notif_data: NotificationCreate,
    user_id: str = Depends(get_current_user_id)
):
    notification = Notification(
        user_id=user_id,
        **notif_data.model_dump()
    )
    
    doc = notification.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    await db.notifications.insert_one(doc)
    
    return notification


@api_router.patch("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    user_id: str = Depends(get_current_user_id)
):
    result = await db.notifications.update_one(
        {"id": notification_id, "user_id": user_id},
        {"$set": {"read": True}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Notificação não encontrada")
    
    return {"status": "marked_as_read"}


@api_router.delete("/notifications/{notification_id}")
async def delete_notification(
    notification_id: str,
    user_id: str = Depends(get_current_user_id)
):
    result = await db.notifications.delete_one({
        "id": notification_id,
        "user_id": user_id
    })
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Notificação não encontrada")
    
    return {"status": "deleted"}


# ==================== MARKET ENDPOINTS (Fred) ====================

@api_router.get("/market/quote/{symbol}")
async def get_quote(symbol: str, user_id: str = Depends(get_current_user_id)):
    return await get_stock_quote(symbol.upper())


@api_router.get("/market/fundamentals/{symbol}")
async def get_fundamentals(symbol: str, user_id: str = Depends(get_current_user_id)):
    return await get_stock_fundamentals(symbol.upper())


@api_router.get("/market/intraday/{symbol}")
async def get_intraday(
    symbol: str,
    interval: str = "5min",
    user_id: str = Depends(get_current_user_id)
):
    return await get_intraday_data(symbol.upper(), interval)


@api_router.get("/market/search")
async def search_symbol(
    q: str,
    user_id: str = Depends(get_current_user_id)
):
    return await search_stocks(q)


# ==================== FASHION ENDPOINTS (Mariana) ====================

@api_router.get("/fashion/trends")
async def get_trends(
    category: str = "all",
    user_id: str = Depends(get_current_user_id)
):
    return await get_fashion_trends(category)


@api_router.get("/fashion/trending-items")
async def get_trending(user_id: str = Depends(get_current_user_id)):
    return await get_trending_items()


@api_router.get("/fashion/lookbook")
async def get_fashion_lookbook(
    occasion: str = None,
    season: str = None,
    budget: str = None,
    user_id: str = Depends(get_current_user_id)
):
    return await get_lookbook(occasion, season, budget)


@api_router.post("/fashion/recommend")
async def recommend_outfit(
    occasion: str,
    body_type: str,
    budget: str,
    style_preference: str = "casual",
    user_id: str = Depends(get_current_user_id)
):
    return await generate_outfit_recommendation(
        occasion, body_type, budget, style_preference
    )


# ==================== HEALTH CHECK ====================

@api_router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# Include router
app.include_router(api_router)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
