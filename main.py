from fastapi import FastAPI,BackgroundTasks 
import uuid
from textblob import TextBlob
import asyncio
from pydantic import BaseModel

app=FastAPI(title="Asynchronous ML Inference Gateway")

task_db={}

class Sentimentrequest(BaseModel):
    text:str

def simulate_ml_interface(task_id:str,data_payload:str):
    print(f"[worker] starting heavy ml project wait for 10 seconds{task_id}")
    analysis =TextBlob(data_payload)
    score = analysis.sentiment.polarity
    if(score>0):
        sentiment_label="positive"
    elif(score<0):
        sentiment_label="negative"
    else:
        sentiment_label="neutral"


    task_db[task_id]={
        "status":"completed",
        "result":{
            "original_text":data_payload,
            "sentiment":sentiment_label,
            "confidence_Score":round(score,2)
        }
}
    print(f"[WORKER] Task {task_id} completed successfully.")
@app.post("/predict")
async def triger_prediction(payload:Sentimentrequest,background_task:BackgroundTasks):
    task_id=str(uuid.uuid4())

    task_db[task_id]={"status":"processing","result":None}

    background_task.add_task(simulate_ml_interface,task_id,payload.text)
    return{
    "task_id":task_id,
    "status":"processing",
    "message":"ur request is being processed"

}
@app.get("/status/{task_id}")
async def get_task_staus(task_id:str):
    if task_id not in task_db:
        return{"error":"Invalid response .task not found"}
    
    return task_db[task_id]