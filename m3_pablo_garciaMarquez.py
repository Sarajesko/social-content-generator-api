import os
import pathlib
import json
from datetime import datetime
from typing import List, Optional

import openai
from dotenv import load_dotenv
from fastapi import Body, Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, HttpUrl, constr
from sqlalchemy import Column, DateTime, Integer, String, create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

current_dir = pathlib.Path(__file__).parent
load_dotenv(dotenv_path=current_dir / ".env")

DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL is None:
    raise ValueError("La variable de entorno DATABASE_URL no está definida")

engine = create_engine(DATABASE_URL, echo=True, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")

if not all([AZURE_OPENAI_ENDPOINT, OPENAI_API_KEY, AZURE_OPENAI_API_VERSION, AZURE_OPENAI_DEPLOYMENT]):
    raise ValueError("Variables de entorno para Azure OpenAI no están definidas correctamente")

openai.api_type = "azure"
openai.api_key = OPENAI_API_KEY
openai.api_base = AZURE_OPENAI_ENDPOINT
openai.api_version = AZURE_OPENAI_API_VERSION

app = FastAPI(title="Generador de Contenidos para Redes Sociales - API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SocialMediaPost(Base):
    __tablename__ = "social_media_posts"
    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String(50), nullable=False)
    title = Column(String(255), nullable=False)
    tone = Column(String(50), nullable=False)
    content = Column(String(1000), nullable=False)
    hashtags = Column(String(255), nullable=True)
    link = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


Base.metadata.create_all(bind=engine)


class SocialMediaPostSchema(BaseModel):
    id: Optional[int] = None
    platform: constr(min_length=1, max_length=50)
    title: constr(min_length=1, max_length=255)
    tone: constr(min_length=1, max_length=50)
    content: constr(min_length=1, max_length=1000)
    hashtags: Optional[str] = None
    link: Optional[HttpUrl] = None
    created_at: Optional[datetime] = None

    class Config:
        orm_mode = True


class SocialMediaPostCreateSchema(BaseModel):
    platform: constr(min_length=1, max_length=50)
    title: constr(min_length=1, max_length=255)
    tone: constr(min_length=1, max_length=50)
    content: constr(min_length=1, max_length=1000)
    hashtags: Optional[str] = None
    link: Optional[HttpUrl] = None

    class Config:
        orm_mode = True


class SocialMediaPostSchemas(BaseModel):
    contents: List[SocialMediaPostSchema] = Field(default_factory=list)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/")
def read_root():
    return {"message": "API para generación de contenidos con IA está en funcionamiento."}


@app.get("/api/contents", response_model=SocialMediaPostSchemas)
def get_contents(db: Session = Depends(get_db)):
    posts = db.query(SocialMediaPost).all()
    return {"contents": posts}


@app.get("/api/contents/{content_id}", response_model=SocialMediaPostSchema)
def get_content(content_id: int, db: Session = Depends(get_db)):
    post = db.query(SocialMediaPost).filter(SocialMediaPost.id == content_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Content not found")
    return post


@app.post("/api/contents", response_model=SocialMediaPostSchema, status_code=201)
def create_content(payload: SocialMediaPostCreateSchema, db: Session = Depends(get_db)):
    new_post = SocialMediaPost(**payload.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


@app.put("/api/contents/{content_id}", response_model=SocialMediaPostSchema)
def update_content(content_id: int, payload: SocialMediaPostCreateSchema, db: Session = Depends(get_db)):
    post = db.query(SocialMediaPost).filter(SocialMediaPost.id == content_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Content not found")
    for key, value in payload.dict().items():
        setattr(post, key, value)
    db.commit()
    db.refresh(post)
    return post


@app.delete("/api/contents/{content_id}", status_code=204)
def delete_content(content_id: int, db: Session = Depends(get_db)):
    post = db.query(SocialMediaPost).filter(SocialMediaPost.id == content_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Content not found")
    db.delete(post)
    db.commit()
    return None


class GenerateContentRequest(BaseModel):
    prompt: str


def generate_social_media_content(prompt: str) -> dict:
    system_prompt = (
        "Eres un experto en marketing digital. Genera contenido para redes sociales "
        "y responde ÚNICAMENTE con un JSON válido con estos campos: "
        "platform (string), title (string), tone (string), content (string), "
        "hashtags (string), link (string con URL o null)."
    )
    try:
        response = openai.ChatCompletion.create(
            engine=AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            max_tokens=500,
            temperature=0.7,
        )
        text = response.choices[0].message.content.strip()
        if text.startswith("```"):
            text = text.strip("`").removeprefix("json").strip()
        return json.loads(text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/contents/generate", response_model=SocialMediaPostSchema, status_code=201)
def create_content_with_ai(
    request: GenerateContentRequest = Body(
        ...,
        example={
            "prompt": (
                "Crea un post divertido para Instagram sobre un perro golden retriever "
                "que se cree influencer y posa con gafas de sol en la playa"
            )
        },
    ),
    db: Session = Depends(get_db),
):
    data = generate_social_media_content(request.prompt)
    try:
        content_obj = SocialMediaPostCreateSchema(**data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid generated content format: {e}")
    new_post = SocialMediaPost(**content_obj.dict())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
