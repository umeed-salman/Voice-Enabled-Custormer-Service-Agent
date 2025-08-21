"""
Mock Order Database
Implements a simple SQLite database for order tracking
"""

import sqlite3
import json
import os
from datetime import datetime, timedelta
from typing import Dict, Optional, List

class OrderDatabase:
    def __init__(self, db_path: str = None):
        if db_path is None:
            # Get the directory where this file is located
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.db_path = os.path.join(current_dir, "orders.db")
        else:
            self.db_path = db_path
        
        # Ensure the directory exists
        try:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        except:
            # If we can't create the directory, use in-memory database
            self.db_path = ":memory:"
        
        self.init_database()
        self.seed_data()
    
    def init_database(self):
        """Initialize the SQLite database with orders table"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    order_id TEXT PRIMARY KEY,
                    customer_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    tracking_info TEXT,
                    estimated_delivery DATE,
                    order_date DATE,
                    items TEXT,
                    total_amount REAL
                )
            ''')
            
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Database initialization failed, using in-memory database: {e}")
            # Fall back to in-memory database
            self.db_path = ":memory:"
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    order_id TEXT PRIMARY KEY,
                    customer_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    tracking_info TEXT,
                    estimated_delivery DATE,
                    order_date DATE,
                    items TEXT,
                    total_amount REAL
                )
            ''')
            
            conn.commit()
            conn.close()
    
    def seed_data(self):
        """Seed the database with sample orders"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if data already exists (skip for in-memory database)
            if self.db_path != ":memory:":
                cursor.execute("SELECT COUNT(*) FROM orders")
                if cursor.fetchone()[0] > 0:
                    conn.close()
                    return
            
            sample_orders = [
                {
                    "order_id": "ORD123",
                    "customer_id": "CUST001",
                    "status": "shipped",
                    "tracking_info": "TRK123456789",
                    "estimated_delivery": (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d"),
                    "order_date": (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d"),
                    "items": json.dumps([{"name": "Wireless Headphones", "quantity": 1, "price": 99.99}]),
                    "total_amount": 99.99
                },
                {
                    "order_id": "ORD124",
                    "customer_id": "CUST002",
                    "status": "delivered",
                    "tracking_info": "TRK987654321",
                    "estimated_delivery": (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"),
                    "order_date": (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d"),
                    "items": json.dumps([{"name": "Smartphone Case", "quantity": 2, "price": 19.99}]),
                    "total_amount": 39.98
                },
                {
                    "order_id": "ORD125",
                    "customer_id": "CUST003",
                    "status": "processing",
                    "tracking_info": None,
                    "estimated_delivery": (datetime.now() + timedelta(days=5)).strftime("%Y-%m-%d"),
                    "order_date": datetime.now().strftime("%Y-%m-%d"),
                    "items": json.dumps([{"name": "Laptop Stand", "quantity": 1, "price": 49.99}]),
                    "total_amount": 49.99
                },
                {
                    "order_id": "ORD126",
                    "customer_id": "CUST001",
                    "status": "shipped",
                    "tracking_info": "TRK555666777",
                    "estimated_delivery": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"),
                    "order_date": (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%d"),
                    "items": json.dumps([{"name": "USB Cable", "quantity": 3, "price": 12.99}]),
                    "total_amount": 38.97
                },
                {
                    "order_id": "ORD127",
                    "customer_id": "CUST004",
                    "status": "cancelled",
                    "tracking_info": None,
                    "estimated_delivery": None,
                    "order_date": (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d"),
                    "items": json.dumps([{"name": "Bluetooth Speaker", "quantity": 1, "price": 79.99}]),
                    "total_amount": 79.99
                }
            ]
            
            for order in sample_orders:
                cursor.execute('''
                    INSERT INTO orders 
                    (order_id, customer_id, status, tracking_info, estimated_delivery, order_date, items, total_amount)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    order["order_id"], order["customer_id"], order["status"], 
                    order["tracking_info"], order["estimated_delivery"], 
                    order["order_date"], order["items"], order["total_amount"]
                ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Error seeding data: {e}")
            # Continue with empty database if seeding fails
    
    def get_order(self, order_id: str) -> Optional[Dict]:
        """Get order by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT order_id, customer_id, status, tracking_info, 
                   estimated_delivery, order_date, items, total_amount
            FROM orders WHERE order_id = ?
        ''', (order_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "order_id": row[0],
                "customer_id": row[1],
                "status": row[2],
                "tracking_info": row[3],
                "estimated_delivery": row[4],
                "order_date": row[5],
                "items": json.loads(row[6]) if row[6] else [],
                "total_amount": row[7]
            }
        return None
    
    def get_customer_orders(self, customer_id: str) -> List[Dict]:
        """Get all orders for a customer"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT order_id, customer_id, status, tracking_info, 
                   estimated_delivery, order_date, items, total_amount
            FROM orders WHERE customer_id = ?
        ''', (customer_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        orders = []
        for row in rows:
            orders.append({
                "order_id": row[0],
                "customer_id": row[1],
                "status": row[2],
                "tracking_info": row[3],
                "estimated_delivery": row[4],
                "order_date": row[5],
                "items": json.loads(row[6]) if row[6] else [],
                "total_amount": row[7]
            })
        
        return orders
