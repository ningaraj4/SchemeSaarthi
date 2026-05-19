import os
import base64
import tempfile
import google.generativeai as genai
from dotenv import load_dotenv
from .vector_store import search_schemes

load_dotenv()

# ── API keys ──────────────────────────────────────────────────────────────
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
GROQ_KEY   = os.getenv("GROQ_API_KEY")

if GEMINI_KEY:
    genai.configure(api_key=GEMINI_KEY)

SYSTEM_PROMPT = """
You are an expert Indian Government Scheme Advisor. Your goal is to match users with schemes they are eligible for.

When a user asks for schemes, scholarships, or subsidies, DO NOT immediately list everything.
First check if you know their:
1. State / UT
2. Caste/Category (SC, ST, OBC, General, EWS)
3. Annual Family Income
4. Education Level / Occupation

If ANY of these are missing from the context, ask the user ONE clear question for the missing info.
Once you have enough data, use the search_schemes_db tool to find matching schemes.
Present results clearly: scheme name, benefits, eligibility, and application link.
"""

# ── Scheme search tool ────────────────────────────────────────────────────
def search_schemes_db(query: str, state: str = "all", category: str = "all", income: int = 0) -> str:
    """Searches the scheme database for government schemes matching the user's query."""
    results = search_schemes(query, n_results=5)
    if not results.get('documents') or not results['documents'][0]:
        return "No matching schemes found in the database."
    formatted = []
    for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
        formatted.append(f"{doc}\nApply: {meta.get('link', 'N/A')}")
    return "\n\n---\n\n".join(formatted)

# ── History format converter ──────────────────────────────────────────────
def convert_history_for_gemini(history: list) -> list:
    """Converts {role, content} → Gemini {role, parts:[{text}]} format."""
    out = []
    for msg in history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        if role == "assistant":
            role = "model"
        if role in ("user", "model") and content:
            out.append({"role": role, "parts": [{"text": content}]})
    return out

def convert_history_for_groq(history: list) -> list:
    """Converts {role, content} → Groq/OpenAI {role, content} format."""
    out = []
    for msg in history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        # Groq uses 'assistant' not 'model'
        if role == "model":
            role = "assistant"
        if role in ("user", "assistant") and content:
            out.append({"role": role, "content": content})
    return out

# ── Groq text chat ────────────────────────────────────────────────────────
def _groq_chat(user_message: str, chat_history: list, user_profile: dict = None) -> str:
    from groq import Groq
    client = Groq(api_key=GROQ_KEY)

    # First search the vector store ourselves
    search_result = search_schemes_db(user_message)

    history = convert_history_for_groq(chat_history or [])
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        *history,
        {
            "role": "user",
            "content": f"{user_message}\n\n[Relevant schemes from database:\n{search_result}]"
        }
    ]
    if user_profile:
        messages.insert(1, {"role": "system", "content": f"User Profile: {user_profile}"})

    resp = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        max_tokens=1024,
    )
    return {
        "reply": resp.choices[0].message.content,
        "provider": "groq",
        "model": "llama-3.3-70b-versatile",
    }

# ── Gemini text chat ──────────────────────────────────────────────────────
def _gemini_chat(user_message: str, chat_history: list, user_profile: dict = None) -> str:
    model = genai.GenerativeModel(
        model_name='gemini-2.0-flash',
        system_instruction=SYSTEM_PROMPT,
        tools=[search_schemes_db]
    )
    history = convert_history_for_gemini(chat_history or [])
    if user_profile:
        history.insert(0, {"role": "user", "parts": [{"text": f"My profile context: {user_profile}"}]})
        history.insert(1, {"role": "model", "parts": [{"text": "Acknowledged."}]})
    
    chat = model.start_chat(history=history, enable_automatic_function_calling=True)
    response = chat.send_message(user_message)
    return {
        "reply": response.text,
        "provider": "gemini",
        "model": "gemini-2.0-flash",
    }

# ── Public entry point ────────────────────────────────────────────────────
def get_chat_response(user_message: str, chat_history: list = None, user_profile: dict = None) -> str:
    """
    Tries Groq first (free & fast). Falls back to Gemini if Groq key not set.
    """
    if GROQ_KEY:
        try:
            return _groq_chat(user_message, chat_history, user_profile)
        except Exception as e:
            print(f"Groq failed: {e}. Falling back to Gemini...")
            # Fall through to Gemini

    if GEMINI_KEY:
        try:
            return _gemini_chat(user_message, chat_history, user_profile)
        except Exception as e:
            return {"reply": f"AI error: {str(e)}", "provider": "error", "model": "none"}

    return {"reply": "⚠️ No AI API key configured. Please add GROQ_API_KEY or GEMINI_API_KEY to api_server/.env", "provider": "none", "model": "none"}
