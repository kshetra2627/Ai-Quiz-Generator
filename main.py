"""AI-Powered Quiz Generator"""
import json,os,re,uuid
from pathlib import Path;from typing import List
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI,File,Form,HTTPException,Request,UploadFile
from fastapi.responses import HTMLResponse,JSONResponse
from fastapi.templating import Jinja2Templates
from openai import OpenAI;from pptx import Presentation
app=FastAPI(title="AI Quiz Generator")
BASE_DIR=Path(__file__).resolve().parent
TEMPLATES_DIR=BASE_DIR/"templates";UPLOAD_DIR=BASE_DIR/"uploads"
UPLOAD_DIR.mkdir(exist_ok=True);TEMPLATES_DIR.mkdir(exist_ok=True)
templates=Jinja2Templates(directory=str(TEMPLATES_DIR))
client=OpenAI(api_key=os.getenv("OPENAI_API_KEY",""),base_url="https://openrouter.ai/api/v1",default_headers={"HTTP-Referer":"https://github.com/quiz-generator","X-Title":"AI Quiz Generator"})
ALLOWED_EXTENSION=".pptx";MAX_FILE_SIZE_MB=50;MAX_FILE_SIZE=MAX_FILE_SIZE_MB*1024*1024

def extract_slide_text(pptx_path:Path)->List[str]:
 prs=Presentation(str(pptx_path));slides=[]
 for slide in prs.slides:
  parts=[]
  for shape in slide.shapes:
   if shape.has_text_frame:
    for para in shape.text_frame.paragraphs:
     t=para.text.strip()
     if t:parts.append(t)
  slides.append("\n".join(parts))
 return slides

def build_ai_prompt(slide_texts,num_questions,difficulty)->str:
 dg={"simple":"Basic understanding.","medium":"Deeper comprehension.","complex":"Advanced multi-step scenarios."}
 st="\n\n---SLIDE BREAK---\n\n".join(f"Slide {i+1}:\n{t}" for i,t in enumerate(slide_texts) if t.strip())
 g=dg.get(difficulty.lower(),dg["medium"])
 return f"""You are an expert quiz generator. Create a high-quality MC quiz from the slides below.

## SOURCE MATERIAL
{st}

## CONFIGURATION
- Questions: {num_questions}
- Difficulty: {difficulty.upper()}
- Difficulty guidance: {g}

## CRITICAL
### RULE 0 — IGNORE ALL EXAMPLE/SAMPLE DATA
Slides often contain illustrative examples, sample data, or placeholders. MUST IGNORE these. NEVER write questions about example values. Test actual CONCEPTS, THEORIES, FRAMEWORKS, and PRINCIPLES.

### RULES
1. Plausible distractors. 2. Scenario-based, never example data. 3. Syllabus coverage. 4. "Best among goods". 5. Subtle distinctions. 6. Balanced length. 7. Exactly 4 options (A-D). 8. Return ONLY valid JSON.

## OUTPUT JSON SCHEMA
{{"questions":[{{
 "question":"...","options":{{"A":"...","B":"...","C":"...","D":"..."}},"correct_answer":"A","hint":"A short helpful hint about the concept.","explanations":{{"A":"Why.","B":"Why wrong.","C":"Why wrong.","D":"Why wrong."}}
}}]}}
"""

def parse_quiz_response(raw):
 cleaned=re.sub(r"^```(?:json)?\s*","",raw.strip(),flags=re.MULTILINE)
 cleaned=re.sub(r"\s*```$","",cleaned.strip(),flags=re.MULTILINE)
 try:return json.loads(cleaned)
 except json.JSONDecodeError:
  m=re.search(r"\{.*\}",cleaned,re.DOTALL)
  if m:
   try:return json.loads(m.group(0))
   except:pass
  raise HTTPException(status_code=500,detail="AI returned malformed JSON.")

@app.get("/",response_class=HTMLResponse)
async def index(request:Request):return templates.TemplateResponse("index.html",{"request":request})

@app.post("/upload")
async def upload_pptx(files:list[UploadFile]=File(...)):
 all_slides=[];total_count=0;previews=[];filenames=[]
 for file in files:
  if not file.filename or not file.filename.lower().endswith(ALLOWED_EXTENSION):return JSONResponse(status_code=400,content={"error":f"Only .pptx accepted: {file.filename}"})
  content=await file.read()
  if len(content)==0:continue
  if len(content)>MAX_FILE_SIZE:return JSONResponse(status_code=400,content={"error":f"File too large: {file.filename}"})
  file_id=str(uuid.uuid4())
  save_path=UPLOAD_DIR/f"{file_id}_{file.filename}"
  save_path.write_bytes(content)
  try:
   slides=extract_slide_text(save_path)
   all_slides.extend(slides);total_count+=len(slides);filenames.append(file.filename)
   for i,text in enumerate(slides):
    if text.strip():
     snippet=text[:160].strip()
     previews.append(f"{file.filename} S{i+1}: {snippet}{"..." if len(text)>160 else ""}")
    else:previews.append(f"{file.filename} S{i+1}: (empty)")
  except Exception as exc:save_path.unlink(missing_ok=True);return JSONResponse(status_code=400,content={"error":f"Parse failed: {str(exc)}"})
 if not all_slides:return JSONResponse(status_code=400,content={"error":"No slides extracted."})
 return {"files":filenames,"slide_count":total_count,"preview":"\n".join(previews),"slides":all_slides}

@app.post("/generate")
async def generate_quiz(slides:str=Form(...),num_questions:int=Form(...),difficulty:str=Form(...)):
 if not slides:return JSONResponse(status_code=400,content={"error":"No slide content."})
 if num_questions<5 or num_questions>30:return JSONResponse(status_code=400,content={"error":"Must be 5-30."})
 if difficulty.lower() not in ("simple","medium","complex"):return JSONResponse(status_code=400,content={"error":"Invalid difficulty."})
 try:
  slide_texts=json.loads(slides)
  if not isinstance(slide_texts,list):raise ValueError
 except:return JSONResponse(status_code=400,content={"error":"Invalid slide data."})
 if not os.getenv("OPENAI_API_KEY",""):return JSONResponse(status_code=500,content={"error":"API key not configured."})
 prompt=build_ai_prompt(slide_texts,num_questions,difficulty)
 try:
  response=client.chat.completions.create(model="openai/gpt-4o-mini",messages=[{"role":"system","content":"Respond with valid JSON only."},{"role":"user","content":prompt}],temperature=0.7,max_tokens=4096)
 except Exception as exc:return JSONResponse(status_code=500,content={"error":f"OpenAI call failed: {str(exc)}"})
 raw=response.choices[0].message.content or ""
 try:quiz_data=parse_quiz_response(raw)
 except HTTPException:return JSONResponse(status_code=500,content={"error":"AI returned invalid JSON."})
 questions=quiz_data.get("questions",[])
 if not questions:return JSONResponse(status_code=500,content={"error":"AI returned no questions."})
 if len(questions)>num_questions:questions=questions[:num_questions]
 validated=[]
 for i,q in enumerate(questions):
  if not all(k in q for k in ("question","options","correct_answer")):continue
  opts=q["options"]
  if not all(k in opts for k in ("A","B","C","D")):continue
  if q["correct_answer"] not in ("A","B","C","D"):continue
  if "hint" not in q or not q["hint"]:q["hint"]=""
  if "explanations" not in q or not isinstance(q["explanations"],dict):q["explanations"]={o:"" for o in ("A","B","C","D")}
  for o in ("A","B","C","D"):
   if o not in q["explanations"] or not q["explanations"][o]:q["explanations"][o]="No explanation available."
  q["id"]=i+1
  validated.append(q)
 if not validated:return JSONResponse(status_code=500,content={"error":"Malformed questions."})
 return {"questions":validated}

if __name__=="__main__":
 import uvicorn;uvicorn.run("main:app",host="0.0.0.0",port=8000,reload=True)