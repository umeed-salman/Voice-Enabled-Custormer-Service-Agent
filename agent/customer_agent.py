"""
Customer Service Agent
Main agent implementation using LangChain
"""

from langchain.agents import create_react_agent, AgentExecutor
from langchain.prompts import PromptTemplate
from langchain_ollama import OllamaLLM
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain.memory import ConversationBufferWindowMemory
import sys
import os
import re
from tools.agent_tools import AGENT_TOOLS

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class CustomerServiceAgent:
    def __init__(self, model_name: str = "llama3.2:latest"):
        """
        Initialize the customer service agent
        Args:
            model_name: Ollama model name to use
        """
        self.llm = None
        self.agent = None
        self.agent_executor = None
        # Using legacy memory for backward compatibility
        # TODO: Migrate to new memory system as per LangChain migration guide
        self.memory = ConversationBufferWindowMemory(
            k=10,  # Remember last 10 exchanges
            return_messages=True,
            memory_key="chat_history"
        )
        
        # Try to initialize with Ollama, fallback to a simple implementation
        try:
            self.llm = OllamaLLM(model=model_name, temperature=0.1)
            self._create_agent()
        except Exception as e:
            print(f"Could not initialize Ollama model: {e}")
            print("Falling back to simple rule-based responses...")
            self.llm = None
    
    def _create_agent(self):
        """Create the LangChain agent"""
        # Agent prompt template with clearer tool usage instructions
        prompt_template = """You are a helpful customer service agent for an e-commerce company.

        IMPORTANT TOOL USAGE:
        - track_order: Takes order_id parameter (e.g., "ORD123")
        - track_by_tracking_number: Takes tracking_number parameter (e.g., "TRK123456789") 
        - check_return_eligibility: Takes order_id, item_name, and reason parameters
        - search_return_policies: Takes query parameter
        - get_customer_orders: Takes customer_id parameter

        You can help customers with:
        1. Order tracking - Use track_order tool with order ID (ORD format) or track_by_tracking_number with tracking number (TRK format)
        2. Return requests - Use check_return_eligibility tool to evaluate returns
        3. Return policy questions - Use search_return_policies tool
        4. Customer order history - Use get_customer_orders tool

        Always be polite, helpful, and professional.

        Previous conversation:
        {chat_history}

        You have access to the following tools:
        {tools}

        Tool names: {tool_names}

        Use this EXACT format:
        Thought: I need to understand what the customer is asking for
        Action: tool_name
        Action Input: {{"parameter_name": "parameter_value"}}
        Observation: tool_output_will_appear_here
        Thought: I can now respond to the customer
        Final Answer: response to customer

        Current question: {input}
        Thought:{agent_scratchpad}"""

        prompt = PromptTemplate(
            template=prompt_template,
            input_variables=["input", "chat_history", "tools", "tool_names", "agent_scratchpad"]
        )

        try:
            # Create ReAct agent
            agent = create_react_agent(
                llm=self.llm,
                tools=AGENT_TOOLS,
                prompt=prompt
            )
            
            self.agent_executor = AgentExecutor(
                agent=agent,
                tools=AGENT_TOOLS,
                verbose=True,
                memory=self.memory,
                max_iterations=3,
                handle_parsing_errors=True,
                return_intermediate_steps=True,
                early_stopping_method="generate"
            )
        except Exception as e:
            print(f"Error creating agent: {e}")
            self.agent_executor = None

    def _simple_intent_detection(self, user_input: str) -> str:
        """Simple rule-based intent detection as fallback"""
        user_input_lower = user_input.lower()
        
        # Return request patterns - check FIRST before order tracking
        if any(keyword in user_input_lower for keyword in ['return', 'refund', 'exchange', 'send back']):
            # Try to extract order ID, item, and reason
            
            # Look for order ID
            order_match = re.search(r'\bORD\d+\b', user_input.upper())
            order_id = order_match.group() if order_match else None
            
            if order_id:
                # Try to extract item name and reason
                item_keywords = ['headphones', 'laptop', 'shoes', 'phone', 'case', 'cable', 'speaker', 'stand']
                reason_keywords = ['damaged', 'defective', 'broken', 'wrong', 'size', 'color', 'model']
                
                item_name = "item"
                reason = "not specified"
                
                for keyword in item_keywords:
                    if keyword in user_input_lower:
                        item_name = keyword
                        break
                
                for keyword in reason_keywords:
                    if keyword in user_input_lower:
                        reason = keyword
                        break
                
                try:
                    from tools.agent_tools import check_return_eligibility
                    return check_return_eligibility.invoke({
                        "order_id": order_id,
                        "item_name": item_name,
                        "reason": reason
                    })
                except Exception as e:
                    return f"Error processing return request: {str(e)}"
            
            return "I can help you with your return request! To check if your item is eligible for return, I'll need:\n1. Your order ID (e.g., ORD123)\n2. The item name\n3. Reason for return\n\nPlease provide these details."
        
        # Order tracking patterns - check AFTER return patterns
        elif any(keyword in user_input_lower for keyword in ['order', 'track', 'status', 'where is', 'shipped']) and not any(keyword in user_input_lower for keyword in ['return', 'refund', 'exchange', 'send back']):
            # Extract order ID if present - improved pattern matching
            words = user_input.split()
            
            # Look for ORD pattern
            order_match = re.search(r'\bORD\d+\b', user_input.upper())
            if order_match:
                order_id = order_match.group()
                try:
                    from tools.agent_tools import track_order
                    return track_order.invoke({"order_id": order_id})
                except Exception as e:
                    return f"Error tracking order {order_id}: {str(e)}"
            
            # Look for TRK pattern
            tracking_match = re.search(r'\bTRK\d+\b', user_input.upper())
            if tracking_match:
                tracking_number = tracking_match.group()
                try:
                    from tools.agent_tools import track_by_tracking_number
                    return track_by_tracking_number.invoke({"tracking_number": tracking_number})
                except Exception as e:
                    return f"Error tracking package {tracking_number}: {str(e)}"
            
            return "I'd be happy to help you track your order! Please provide your order ID (starts with 'ORD') or tracking number (starts with 'TRK')."
        
        # Policy questions
        elif any(keyword in user_input_lower for keyword in ['policy', 'policies', 'rule', 'can i return']):
            try:
                from tools.agent_tools import search_return_policies
                return search_return_policies.invoke({"query": user_input})
            except Exception as e:
                return f"Error searching policies: {str(e)}"
        
        # Customer orders
        elif any(keyword in user_input_lower for keyword in ['my orders', 'order history', 'customer']):
            # Try to extract customer ID
            customer_match = re.search(r'\bCUST\d+\b', user_input.upper())
            if customer_match:
                customer_id = customer_match.group()
                try:
                    from tools.agent_tools import get_customer_orders
                    return get_customer_orders.invoke({"customer_id": customer_id})
                except Exception as e:
                    return f"Error retrieving orders: {str(e)}"
            
            return "I can look up your order history! Please provide your customer ID (e.g., CUST001)."
        
        else:
            return """Hello! I'm your customer service assistant. I can help you with:

🚚 **Order Tracking**: Provide your order ID (ORD123) or tracking number (TRK123456789)
📦 **Returns**: Tell me your order ID, item name, and reason for return
📋 **Return Policies**: Ask me about our return policies
📊 **Order History**: Provide your customer ID to see your orders

How can I assist you today?"""

    def process_message(self, user_input: str) -> str:
        """Process user message and return response"""
        if self.agent_executor:
            try:
                # Use LangChain agent
                response = self.agent_executor.invoke({"input": user_input})
                return response.get("output", "I'm sorry, I couldn't process your request.")
            except Exception as e:
                print(f"Agent error: {e}")
                # Fall back to simple processing
                return self._simple_intent_detection(user_input)
        else:
            # Use simple rule-based processing
            return self._simple_intent_detection(user_input)

    def reset_conversation(self):
        """Reset conversation memory"""
        if self.memory:
            self.memory.clear()

# Global agent instance
agent = None

def get_agent():
    """Get or create global agent instance"""
    global agent
    if agent is None:
        agent = CustomerServiceAgent()
    return agent

def process_customer_message(message: str) -> str:
    """Process a customer message and return response"""
    customer_agent = get_agent()
    return customer_agent.process_message(message)
