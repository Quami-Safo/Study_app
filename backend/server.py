from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import PyPDF2
from pptx import Presentation
import io
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# LLM Chat instance
def get_llm_chat(session_id: str):
    return LlmChat(
        api_key=os.environ['EMERGENT_LLM_KEY'],
        session_id=session_id,
        system_message="You are an expert educational assistant. Your task is to help students learn effectively by creating summaries and exam questions from lecture materials."
    ).with_model("openai", "gpt-4o-mini")

# Define Models
class LectureFile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    file_type: str
    content: str
    summary: Optional[str] = None
    exam_questions: Optional[List[str]] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class LectureFileResponse(BaseModel):
    id: str
    filename: str
    file_type: str
    summary: Optional[str] = None
    exam_questions: Optional[List[str]] = None
    timestamp: datetime

class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

def prepare_for_mongo(data):
    """Convert datetime objects to ISO strings for MongoDB storage"""
    if isinstance(data.get('timestamp'), datetime):
        data['timestamp'] = data['timestamp'].isoformat()
    return data

def parse_from_mongo(item):
    """Convert ISO strings back to datetime objects"""
    if isinstance(item.get('timestamp'), str):
        item['timestamp'] = datetime.fromisoformat(item['timestamp'])
    return item

def extract_text_from_pdf(file_content: bytes) -> str:
    """Extract text from PDF file"""
    try:
        pdf_file = io.BytesIO(file_content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing PDF: {str(e)}")

def extract_text_from_pptx(file_content: bytes) -> str:
    """Extract text from PowerPoint file"""
    try:
        ppt_file = io.BytesIO(file_content)
        presentation = Presentation(ppt_file)
        text = ""
        for slide in presentation.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + "\n"
        return text.strip()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing PowerPoint: {str(e)}")

async def generate_summary(content: str, session_id: str) -> str:
    """Generate summary using LLM"""
    try:
        chat = get_llm_chat(session_id)
        message = UserMessage(
            text=f"Please create a comprehensive summary of the following lecture material. Focus on key concepts, main topics, and important details that students should remember:\n\n{content}"
        )
        response = await chat.send_message(message)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")

async def generate_exam_questions(content: str, session_id: str) -> List[str]:
    """Generate exam questions using LLM"""
    try:
        chat = get_llm_chat(f"{session_id}_questions")
        message = UserMessage(
            text=f"Based on the following lecture material, generate 8-10 diverse exam questions. Include a mix of multiple choice, short answer, and essay questions. Format each question on a new line:\n\n{content}"
        )
        response = await chat.send_message(message)
        
        # Split response into individual questions and clean them up
        questions = [q.strip() for q in response.split('\n') if q.strip() and len(q.strip()) > 10]
        return questions[:10]  # Limit to 10 questions
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating exam questions: {str(e)}")

# Routes
@api_router.get("/")
async def root():
    return {"message": "Lecture Processing API is running!"}

@api_router.post("/upload-lecture", response_model=LectureFileResponse)
async def upload_lecture_file(file: UploadFile = File(...)):
    """Upload and process a lecture file (PDF or PPT)"""
    
    # Validate file type
    allowed_types = [
        "application/pdf",
        "application/vnd.ms-powerpoint",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    ]
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and PowerPoint files are supported"
        )
    
    try:
        # Read file content
        file_content = await file.read()
        
        # Extract text based on file type
        if file.content_type == "application/pdf":
            extracted_text = extract_text_from_pdf(file_content)
            file_type = "PDF"
        else:
            extracted_text = extract_text_from_pptx(file_content)
            file_type = "PowerPoint"
        
        if not extracted_text.strip():
            raise HTTPException(status_code=400, detail="No text could be extracted from the file")
        
        # Create session ID for LLM calls
        session_id = str(uuid.uuid4())
        
        # Generate summary and exam questions
        summary = await generate_summary(extracted_text, session_id)
        exam_questions = await generate_exam_questions(extracted_text, session_id)
        
        # Create lecture file object
        lecture_file = LectureFile(
            filename=file.filename,
            file_type=file_type,
            content=extracted_text,
            summary=summary,
            exam_questions=exam_questions
        )
        
        # Save to database
        file_dict = prepare_for_mongo(lecture_file.dict())
        await db.lecture_files.insert_one(file_dict)
        
        return LectureFileResponse(
            id=lecture_file.id,
            filename=lecture_file.filename,
            file_type=lecture_file.file_type,
            summary=lecture_file.summary,
            exam_questions=lecture_file.exam_questions,
            timestamp=lecture_file.timestamp
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@api_router.get("/lectures", response_model=List[LectureFileResponse])
async def get_all_lectures():
    """Get all processed lecture files"""
    try:
        lectures = await db.lecture_files.find().to_list(100)
        return [
            LectureFileResponse(**parse_from_mongo(lecture))
            for lecture in lectures
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving lectures: {str(e)}")

@api_router.get("/lectures/{lecture_id}", response_model=LectureFileResponse)
async def get_lecture(lecture_id: str):
    """Get a specific lecture file"""
    try:
        lecture = await db.lecture_files.find_one({"id": lecture_id})
        if not lecture:
            raise HTTPException(status_code=404, detail="Lecture not found")
        
        return LectureFileResponse(**parse_from_mongo(lecture))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving lecture: {str(e)}")

# Original status check routes for testing
@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    file_dict = prepare_for_mongo(status_obj.dict())
    _ = await db.status_checks.insert_one(file_dict)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**parse_from_mongo(status_check)) for status_check in status_checks]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()