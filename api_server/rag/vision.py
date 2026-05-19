import os
import base64
import tempfile
import google.generativeai as genai
from fastapi import UploadFile
from dotenv import load_dotenv

load_dotenv()

GEMINI_KEY = os.getenv("GEMINI_API_KEY")
GROQ_KEY   = os.getenv("GROQ_API_KEY")

if GEMINI_KEY:
    genai.configure(api_key=GEMINI_KEY)

EXTRACT_PROMPT = """
Analyze this document. It is likely an Indian government certificate
(income certificate, caste certificate, marksheet, or Aadhaar card).

Extract any of the following details if present:
- Name
- Date of Birth / Age
- Gender
- State / Address
- Caste / Category (SC/ST/OBC/General/EWS)
- Annual Income
- Education Level / Percentage / Grades

Return a clean, readable summary of what you found.
If you cannot read the document clearly, say so.
"""

def _groq_vision(image_bytes: bytes, mime_type: str) -> str:
    """Use Groq's Llama 3.2 Vision for document OCR (free)."""
    from groq import Groq
    client = Groq(api_key=GROQ_KEY)

    b64 = base64.standard_b64encode(image_bytes).decode("utf-8")

    response = client.chat.completions.create(
        model="llama-3.2-11b-vision-preview",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:{mime_type};base64,{b64}"
                        }
                    },
                    {
                        "type": "text",
                        "text": EXTRACT_PROMPT
                    }
                ]
            }
        ],
        max_tokens=1024,
    )
    return response.choices[0].message.content


def _gemini_vision(file_bytes: bytes, filename: str, mime_type: str) -> str:
    """Use Gemini Vision for document OCR."""
    suffix = os.path.splitext(filename or "doc")[1] or ".jpg"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name

    gemini_file = genai.upload_file(tmp_path, mime_type=mime_type)
    model = genai.GenerativeModel(model_name='gemini-2.0-flash')
    response = model.generate_content([gemini_file, EXTRACT_PROMPT])
    os.remove(tmp_path)
    return response.text


def process_document(file: UploadFile) -> str:
    """
    Processes an uploaded document using vision AI.
    Tries Groq Vision first (free), falls back to Gemini.
    """
    try:
        file_bytes = file.file.read()
        mime_type = file.content_type or "image/jpeg"
        filename = file.filename or "document"

        if GROQ_KEY:
            try:
                return _groq_vision(file_bytes, mime_type)
            except Exception as e:
                # If Groq vision fails, try Gemini
                print(f"Groq vision failed: {e}. Falling back to Gemini...")
                if GEMINI_KEY:
                    return _gemini_vision(file_bytes, filename, mime_type)
                return f"Document processing error: {str(e)}"

        if GEMINI_KEY:
            return _gemini_vision(file_bytes, filename, mime_type)

        return "⚠️ No AI API key configured for document processing."

    except Exception as e:
        return f"Error reading document: {str(e)}"
