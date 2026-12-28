from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from graph import app as workflow_app

app = FastAPI(
    title="Shramii Voice AI Agent API",
    description="API for customer support and appliance repair workflows",
    version="1.0.0"
)


class FAQRequest(BaseModel):
    question: str


class CustomerDetailsRequest(BaseModel):
    customer_id: str
    message: str


@app.get("/")
def home():
    return {
        "status": "running",
        "message": "Shramii Voice AI Agent API is working"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/faq")
def ask_faq(request: FAQRequest):
    try:
        result = workflow_app.invoke({
            "question": request.question
        })
        return {
            "status": "success",
            "result": result
        }
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.post("/customer-details")
def collect_customer_details(request: CustomerDetailsRequest):
    try:
        result = workflow_app.invoke({
            "customer_id": request.customer_id,
            "message": request.message
        })
        return {
            "status": "success",
            "result": result
        }
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )