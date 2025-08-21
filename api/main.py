"""
FastAPI Order Tracking API
Provides REST endpoints for order tracking functionality
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sys
import os
import uvicorn
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.orders import OrderDatabase

app = FastAPI(title="Customer Service Order API", version="1.0.0")

# Initialize the database with correct path
db = OrderDatabase(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "orders.db"))

class OrderResponse(BaseModel):
    order_id: str
    customer_id: str
    status: str
    tracking_info: Optional[str]
    estimated_delivery: Optional[str]
    order_date: str
    items: List[dict]
    total_amount: float

class ErrorResponse(BaseModel):
    error: str
    message: str

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Customer Service Order Tracking API", "version": "1.0.0"}

@app.get("/order/status/{order_id}", response_model=OrderResponse)
async def get_order_status(order_id: str):
    """Get order status by order ID"""
    order = db.get_order(order_id)
    
    if not order:
        raise HTTPException(
            status_code=404, 
            detail=f"Order {order_id} not found"
        )
    
    return OrderResponse(**order)

@app.get("/customer/{customer_id}/orders", response_model=List[OrderResponse])
async def get_customer_orders(customer_id: str):
    """Get all orders for a customer"""
    orders = db.get_customer_orders(customer_id)
    
    if not orders:
        raise HTTPException(
            status_code=404, 
            detail=f"No orders found for customer {customer_id}"
        )
    
    return [OrderResponse(**order) for order in orders]

@app.get("/order/track/{tracking_number}")
async def track_order(tracking_number: str):
    """Track order by tracking number"""
    # This is a simple implementation - in reality, this would call external tracking APIs
    tracking_statuses = {
        "TRK123456789": {
            "status": "In Transit",
            "location": "Distribution Center - Chicago",
            "expected_delivery": "August 23, 2025",
            "tracking_history": [
                {"date": "2025-08-19", "status": "Package picked up", "location": "Warehouse - New York"},
                {"date": "2025-08-20", "status": "In transit", "location": "Sort Facility - Cleveland"},
                {"date": "2025-08-21", "status": "In transit", "location": "Distribution Center - Chicago"}
            ]
        },
        "TRK987654321": {
            "status": "Delivered",
            "location": "Front Door",
            "expected_delivery": "Delivered August 20, 2025",
            "tracking_history": [
                {"date": "2025-08-18", "status": "Package picked up", "location": "Warehouse - California"},
                {"date": "2025-08-19", "status": "In transit", "location": "Sort Facility - Denver"},
                {"date": "2025-08-20", "status": "Delivered", "location": "Front Door"}
            ]
        },
        "TRK555666777": {
            "status": "In Transit",
            "location": "Sort Facility - Dallas",
            "expected_delivery": "August 24, 2025",
            "tracking_history": [
                {"date": "2025-08-20", "status": "Package picked up", "location": "Warehouse - Texas"},
                {"date": "2025-08-21", "status": "In transit", "location": "Sort Facility - Dallas"}
            ]
        }
    }
    
    if tracking_number not in tracking_statuses:
        raise HTTPException(
            status_code=404, 
            detail=f"Tracking information not found for {tracking_number}"
        )
    
    return tracking_statuses[tracking_number]

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
