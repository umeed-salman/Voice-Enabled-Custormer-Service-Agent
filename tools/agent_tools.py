"""
Agent Tools for Customer Service
Implements LangChain tools for order tracking and return requests
"""

from langchain.tools import tool
import requests
from typing import Dict, Any
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data.orders import OrderDatabase
from rag.policy_rag import ReturnPolicyRAG

# Initialize components with proper error handling
try:
    order_db = OrderDatabase()
except Exception as e:
    print(f"Warning: Could not initialize file-based database, using in-memory: {e}")
    order_db = OrderDatabase(":memory:")

try:
    rag_system = ReturnPolicyRAG()
except Exception as e:
    print(f"Warning: Could not initialize RAG system: {e}")
    rag_system = None

@tool
def track_order(order_id: str) -> str:
    """
    Track an order by order ID. 
    Args:
        order_id: The order ID to track (e.g., 'ORD123')
    Returns:
        Human-readable order status information
    """
    # Handle case where agent passes JSON string instead of just the order_id
    import json
    actual_order_id = order_id
    
    # If the order_id looks like JSON, parse it
    if order_id.startswith('{') and order_id.endswith('}'):
        try:
            parsed = json.loads(order_id)
            if 'order_id' in parsed:
                actual_order_id = parsed['order_id']
        except json.JSONDecodeError:
            pass  # If parsing fails, use original order_id
    
    try:
        # Try to call the API endpoint first
        response = requests.get(f"http://localhost:8000/order/status/{actual_order_id}")
        
        if response.status_code == 200:
            order = response.json()
            
            status_messages = {
                "processing": "is currently being prepared",
                "shipped": "has been shipped and is on its way",
                "delivered": "has been delivered",
                "cancelled": "has been cancelled"
            }
            
            status_msg = status_messages.get(order["status"], f"has status: {order['status']}")
            
            result = f"Your order {actual_order_id} {status_msg}."
            
            if order.get("tracking_info"):
                result += f" Tracking number: {order['tracking_info']}."
            
            if order.get("estimated_delivery"):
                result += f" Estimated delivery: {order['estimated_delivery']}."
            
            # Add item details
            if order.get("items"):
                items = ", ".join([f"{item['name']} (x{item['quantity']})" for item in order["items"]])
                result += f" Items: {items}."
            
            return result
        else:
            return f"Order {actual_order_id} not found in API. Please check your order ID and try again."
            
    except requests.exceptions.ConnectionError:
        # Return actual connection error for testing (fallback commented out)
        # try:
        #     order = order_db.get_order(actual_order_id)
        #     
        #     if not order:
        #         return f"Order {actual_order_id} not found. Please check your order ID and try again."
        #     
        #     status_messages = {
        #         "processing": "is currently being prepared",
        #         "shipped": "has been shipped and is on its way",
        #         "delivered": "has been delivered",
        #         "cancelled": "has been cancelled"
        #     }
        #     
        #     status_msg = status_messages.get(order["status"], f"has status: {order['status']}")
        #     
        #     response = f"Your order {actual_order_id} {status_msg} (from local database)."
        #     
        #     if order["tracking_info"]:
        #         response += f" Tracking number: {order['tracking_info']}."
        #     
        #     if order["estimated_delivery"]:
        #         response += f" Estimated delivery: {order['estimated_delivery']}."
        #     
        #     # Add item details
        #     if order["items"]:
        #         items = ", ".join([f"{item['name']} (x{item['quantity']})" for item in order["items"]])
        #         response += f" Items: {items}."
        #     
        #     return response
        #     
        # except Exception as db_error:
        #     return f"Error tracking order from database: {str(db_error)}"
        
        # Return actual connection error for testing
        return f"API connection failed for order {actual_order_id}. Please check if the order service API is running on http://localhost:8000"
        
    except Exception as e:
        return f"Error tracking order: {str(e)}"

@tool
def track_by_tracking_number(tracking_number: str) -> str:
    """
    Track a package using tracking number.
    Args:
        tracking_number: The tracking number (e.g., 'TRK123456789')
    Returns:
        Detailed tracking information
    """
    # Handle case where agent passes JSON string instead of just the tracking_number
    import json
    actual_tracking_number = tracking_number
    
    # If the tracking_number looks like JSON, parse it
    if tracking_number.startswith('{') and tracking_number.endswith('}'):
        try:
            parsed = json.loads(tracking_number)
            if 'tracking_number' in parsed:
                actual_tracking_number = parsed['tracking_number']
        except json.JSONDecodeError:
            pass  # If parsing fails, use original tracking_number
    
    try:
        # Try to call the API endpoint
        response = requests.get(f"http://localhost:8000/order/track/{actual_tracking_number}")
        
        if response.status_code == 200:
            data = response.json()
            
            result = f"Package {actual_tracking_number} status: {data['status']}"
            
            if data.get('location'):
                result += f" at {data['location']}"
            
            if data.get('expected_delivery'):
                result += f". Expected delivery: {data['expected_delivery']}"
            
            if data.get('tracking_history'):
                result += "\n\nTracking History:"
                for event in data['tracking_history']:
                    result += f"\n- {event['date']}: {event['status']} at {event['location']}"
            
            return result
        else:
            return f"Tracking information not found for {actual_tracking_number}"
            
    except requests.exceptions.ConnectionError:
        # Fallback to direct tracking data if API is not running (commented out for testing)
        # tracking_data = {
        #     "TRK123456789": "In Transit - Chicago Distribution Center, arriving August 23, 2025",
        #     "TRK987654321": "Delivered - August 20, 2025 to Front Door",
        #     "TRK555666777": "In Transit - Dallas Sort Facility, arriving August 24, 2025"
        # }
        # 
        # if actual_tracking_number in tracking_data:
        #     return f"Package {actual_tracking_number}: {tracking_data[actual_tracking_number]}"
        # else:
        #     return f"Tracking information not found for {actual_tracking_number}"
        
        # Return actual connection error for testing
        return f"API connection failed for tracking number {actual_tracking_number}. Please check if the tracking service is running on http://localhost:8000"
    
    except Exception as e:
        return f"Error retrieving tracking information: {str(e)}"

@tool
def check_return_eligibility(order_id: str, item_name: str = "", reason: str = "") -> str:
    """
    Check if an item is eligible for return.
    Args:
        order_id: The order ID containing the item
        item_name: Name of the item to return
        reason: Reason for return (e.g., 'damaged', 'wrong size', 'defective')
    Returns:
        Return eligibility assessment
    """
    # Handle case where agent passes complete JSON string as first parameter
    import json
    actual_order_id = order_id
    actual_item_name = item_name
    actual_reason = reason
    
    # Check if order_id contains JSON data
    if order_id.startswith('{') and order_id.endswith('}'):
        try:
            parsed = json.loads(order_id)
            actual_order_id = parsed.get('order_id', order_id)
            actual_item_name = parsed.get('item_name', item_name)
            actual_reason = parsed.get('reason', reason)
        except json.JSONDecodeError:
            pass
    
    # Also check if any parameter looks like JSON
    for param_name, param_value in [('item_name', item_name), ('reason', reason)]:
        if isinstance(param_value, str) and param_value.startswith('{') and param_value.endswith('}'):
            try:
                parsed = json.loads(param_value)
                actual_order_id = parsed.get('order_id', actual_order_id)
                actual_item_name = parsed.get('item_name', actual_item_name)
                actual_reason = parsed.get('reason', actual_reason)
                break
            except json.JSONDecodeError:
                continue
    
    try:
        # Get order details
        order = order_db.get_order(actual_order_id)
        
        if not order:
            return f"Order {actual_order_id} not found. Please verify your order ID."
        
        # Check if item exists in order
        item_found = False
        for item in order["items"]:
            if actual_item_name.lower() in item["name"].lower():
                item_found = True
                break
        
        if not item_found:
            return f"Item '{actual_item_name}' not found in order {actual_order_id}. Please check the item name."
        
        # Use RAG system to check eligibility if available
        if rag_system:
            eligibility = rag_system.get_return_eligibility(
                item_type=actual_item_name,
                purchase_date=order["order_date"],
                condition="used",  # Default assumption
                reason=actual_reason
            )
            
            if eligibility["eligible"]:
                response = f"✅ Your return request for '{actual_item_name}' from order {actual_order_id} is APPROVED.\n"
                response += f"Reason: {actual_reason}\n\n"
                response += "Relevant policies:\n"
                for policy in eligibility["relevant_policies"][:2]:
                    response += f"• {policy}\n"
                response += "\nPlease package the item in its original condition and contact customer service to initiate the return process."
            else:
                response = f"❌ Your return request for '{actual_item_name}' from order {actual_order_id} is DENIED.\n"
                response += f"Reason provided: {actual_reason}\n\n"
                response += "Relevant policies:\n"
                for policy in eligibility["relevant_policies"][:2]:
                    response += f"• {policy}\n"
                response += "\nIf you believe this is an error or have additional information, please contact customer service."
        else:
            # Simple fallback logic if RAG system not available
            if actual_reason.lower() in ['damaged', 'defective', 'broken']:
                response = f"✅ Your return request for '{actual_item_name}' from order {actual_order_id} is APPROVED.\n"
                response += f"Reason: {actual_reason} (defective items are eligible for return)\n"
                response += "Please contact customer service to initiate the return process."
            else:
                response = f"✅ Your return request for '{actual_item_name}' from order {actual_order_id} is likely APPROVED.\n"
                response += f"Reason: {actual_reason}\n"
                response += "Most items can be returned within 30 days. Please contact customer service for confirmation."
        
        return response
        
    except Exception as e:
        return f"Error checking return eligibility: {str(e)}"

@tool
def search_return_policies(query: str) -> str:
    """
    Search return policies based on a query.
    Args:
        query: Search query about return policies
    Returns:
        Relevant return policy information
    """
    # Handle case where agent passes JSON string instead of just the query
    import json
    actual_query = query
    
    # If the query looks like JSON, parse it
    if query.startswith('{') and query.endswith('}'):
        try:
            parsed = json.loads(query)
            if 'query' in parsed:
                actual_query = parsed['query']
        except json.JSONDecodeError:
            pass  # If parsing fails, use original query
    
    try:
        if rag_system:
            return rag_system.search_policies(actual_query)
        else:
            # Simple fallback policies if RAG system not available
            policies = [
                "Returns are accepted within 30 days of purchase date for most items.",
                "Items must be in original condition with tags attached for returns.",
                "Electronics can be returned within 15 days if unopened and in original packaging.",
                "Sale items and clearance products are final sale and cannot be returned.",
                "Damaged or defective items can be returned at any time with proof of purchase."
            ]
            
            response = "Here are our main return policies:\n\n"
            for i, policy in enumerate(policies, 1):
                response += f"{i}. {policy}\n"
            
            return response
            
    except Exception as e:
        return f"Error searching policies: {str(e)}"

@tool
def get_customer_orders(customer_id: str) -> str:
    """
    Get all orders for a customer.
    Args:
        customer_id: Customer ID (e.g., 'CUST001')
    Returns:
        List of customer orders
    """
    # Handle case where agent passes JSON string instead of just the customer_id
    import json
    actual_customer_id = customer_id
    
    # If the customer_id looks like JSON, parse it
    if customer_id.startswith('{') and customer_id.endswith('}'):
        try:
            parsed = json.loads(customer_id)
            if 'customer_id' in parsed:
                actual_customer_id = parsed['customer_id']
        except json.JSONDecodeError:
            pass  # If parsing fails, use original customer_id
    
    try:
        # Try to call the API endpoint first
        response = requests.get(f"http://localhost:8000/customer/{actual_customer_id}/orders")
        
        if response.status_code == 200:
            data = response.json()
            
            if not data:
                return f"No orders found for customer {actual_customer_id}."
            
            result = f"Orders for customer {actual_customer_id}:\n\n"
            for order in data:
                result += f"Order {order['order_id']}: {order['status']}"
                if order.get('total_amount'):
                    result += f" - ${order['total_amount']:.2f}"
                if order.get('estimated_delivery'):
                    result += f" (Expected: {order['estimated_delivery']})"
                result += "\n"
            
            return result
        else:
            return f"Customer {actual_customer_id} not found in API."
            
    except requests.exceptions.ConnectionError:
        # Fallback to direct database access if API is not running (commented out for testing)
        # try:
        #     orders = order_db.get_customer_orders(actual_customer_id)
        #     
        #     if not orders:
        #         return f"No orders found for customer {actual_customer_id}."
        #     
        #     response = f"Orders for customer {actual_customer_id} (from local database):\n\n"
        #     for order in orders:
        #         response += f"Order {order['order_id']}: {order['status']} - ${order['total_amount']:.2f}"
        #         if order['estimated_delivery']:
        #             response += f" (Expected: {order['estimated_delivery']})"
        #         response += "\n"
        #     
        #     return response
        #     
        # except Exception as db_error:
        #     return f"Error retrieving customer orders from database: {str(db_error)}"
        
        # Return actual connection error for testing
        return f"API connection failed for customer {actual_customer_id}. Please check if the customer service API is running on http://localhost:8000"
    
    except Exception as e:
        return f"Error retrieving customer orders: {str(e)}"

# List of all available tools
AGENT_TOOLS = [
    track_order,
    track_by_tracking_number,
    check_return_eligibility,
    search_return_policies,
    get_customer_orders
]
