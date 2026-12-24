from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import create_engine, ForeignKey, String, Text, DateTime, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session, sessionmaker

ROOT = Path(__file__).resolve().parent.parent
engine = create_engine(f'sqlite:///{ROOT / "bugpilot.db"}', connect_args={'check_same_thread': False})
SessionLocal = sessionmaker(bind=engine)
class Base(DeclarativeBase): pass
class Bug(Base):
    __tablename__ = 'bugs'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(150))
    description: Mapped[str] = mapped_column(Text)
    steps: Mapped[str] = mapped_column(Text)
    expected: Mapped[str] = mapped_column(Text)
    actual: Mapped[str] = mapped_column(Text)
    environment: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), default='Open')
    category: Mapped[str] = mapped_column(String(30), default='Other')
    severity: Mapped[str] = mapped_column(String(30), default='Medium')
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda:datetime.now(timezone.utc))
    events: Mapped[list['Event']] = relationship(back_populates='bug', cascade='all, delete-orphan')
class Event(Base):
    __tablename__='events'
    id: Mapped[int] = mapped_column(primary_key=True)
    bug_id: Mapped[int] = mapped_column(ForeignKey('bugs.id'))
    text: Mapped[str] = mapped_column(Text)
    at: Mapped[datetime] = mapped_column(DateTime, default=lambda:datetime.now(timezone.utc))
    bug: Mapped[Bug] = relationship(back_populates='events')
Base.metadata.create_all(engine)
class BugIn(BaseModel):
    title: str = Field(min_length=5,max_length=150)
    description: str = Field(min_length=20,max_length=10000)
    steps: str = Field(min_length=1)
    expected: str = Field(min_length=1)
    actual: str = Field(min_length=1)
    environment: str = Field(min_length=1)
    category: str = 'Other'
    severity: Literal['Critical','High','Medium','Low'] = 'Medium'
class StatusIn(BaseModel):
    status: Literal['Open','In Progress','Resolved','Closed']
class AnalyzeIn(BaseModel):
    title: str = Field(min_length=5)
    description: str = Field(min_length=20)
app=FastAPI(title='BugPilot AI API',version='0.2.0',description='Local demo API; no authentication or real AI')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:8000','http://127.0.0.1:8000'],allow_methods=['GET','POST','PATCH'],allow_headers=['Content-Type'])
def db():
    with SessionLocal() as session: yield session
def output(b):
    return dict(id=f'BUG-{b.id:04d}',title=b.title,description=b.description,steps=b.steps,expected=b.expected,actual=b.actual,environment=b.environment,status=b.status,category=b.category,severity=b.severity,created_at=b.created_at.isoformat(),history=[dict(text=e.text,at=e.at.isoformat()) for e in sorted(b.events,key=lambda x:x.id)])
def get_bug(session,id):
    if not id.startswith('BUG-') or not id[4:].isdigit():raise HTTPException(404,'Bug not found')
    bug=session.get(Bug,int(id[4:]))
    if bug is None:raise HTTPException(404,'Bug not found')
    return bug
@app.get('/')
def home():return FileResponse(ROOT/'frontend.html')
@app.get('/api/health')
def health():return {'status':'ok'}
@app.get('/api/bugs')
def list_bugs(session:Session=Depends(db)):
    return [output(b) for b in session.scalars(select(Bug).order_by(Bug.id.desc())).all()]
@app.post('/api/bugs',status_code=201)
def create_bug(data:BugIn,session:Session=Depends(db)):
    bug=Bug(**data.model_dump());session.add(bug);session.flush();session.add(Event(bug_id=bug.id,text='Bug created'));session.commit();session.refresh(bug);return output(bug)
@app.get('/api/bugs/{bug_id}')
def read_bug(bug_id:str,session:Session=Depends(db)):return output(get_bug(session,bug_id))
@app.patch('/api/bugs/{bug_id}/status')
def update_status(bug_id:str,data:StatusIn,session:Session=Depends(db)):
    bug=get_bug(session,bug_id)
    if bug.status!=data.status:
        previous=bug.status;bug.status=data.status;session.add(Event(bug_id=bug.id,text=f'Status changed from {previous} to {data.status}'));session.commit();session.refresh(bug)
    return output(bug)
@app.post('/api/analyze')
def analyze(data:AnalyzeIn,session:Session=Depends(db)):
    text=(data.title+' '+data.description).lower()
    category='Payment' if any(k in text for k in ['upi','payment','checkout']) else 'UI' if any(k in text for k in ['button','layout','overlap']) else 'Functional'
    severity='High' if any(k in text for k in ['crash','blocked','fails']) else 'Medium'
    def tokens(s):return set(s.lower().split())
    current=tokens(data.title+' '+data.description)
    matches=[]
    for bug in session.scalars(select(Bug)).all():
        other=tokens(bug.title+' '+bug.description);score=len(current&other)/len(current|other) if current|other else 0
        if score>=0.12:matches.append({'id':f'BUG-{bug.id:04d}','title':bug.title,'token_overlap':round(score,3)})
    return {'category':category,'severity':severity,'duplicates':sorted(matches,key=lambda x:x['token_overlap'],reverse=True)[:5],'method':'keyword rules and token overlap; not AI'}
