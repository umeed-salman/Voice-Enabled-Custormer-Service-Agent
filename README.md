# 🎧 Voice-Enabled Customer Service Agent

A comprehensive AI-powered customer service solution that combines real-time voice processing, natural language understanding, and intelligent agent capabilities to handle order tracking, return requests, and policy inquiries.

## 🌟 Key Features

### ✨ Voice Capabilities
- **🎤 Real-time Recording**: Browser-based audio recording with instant processing
- **🗣️ Speech-to-Text**: OpenAI Whisper integration for accurate voice transcription
- **🎯 Voice Commands**: Natural voice commands for order tracking and returns

### 🤖 AI Agent System
- **🧠 LangChain Integration**: Advanced ReAct agent with conversation memory
- **🛠️ Specialized Tools**: 5 intelligent tools for different customer service tasks
- **📊 Smart Routing**: Automatic intent detection and appropriate tool selection
- **💬 Conversational**: Maintains context across interactions

### 📦 Customer Service Functions
- **Order Tracking**: Real-time status by order ID or tracking number
- **Return Processing**: AI-powered eligibility assessment with policy matching
- **Policy Search**: RAG-based intelligent policy question answering
- **Customer History**: Complete order history retrieval


## 📁 Project Structure

```
customer-service-agent/
├── agent/
│   ├── __init__.py
│   ├── customer_agent.py      # Main LangChain ReAct agent implementation
│   └── voice_processor.py     # OpenAI Whisper voice-to-text processing
├── api/
│   └── main.py               # FastAPI server for order tracking endpoints
├── data/
│   ├── __init__.py
│   ├── orders.py             # SQLite order database management
│   ├── return_policies.py    # Return policy knowledge base
│   └── orders.db             # SQLite database (auto-created)
├── rag/
│   ├── __init__.py
│   ├── policy_rag.py         # RAG system with FAISS vector search
│   ├── policy_index.faiss    # FAISS vector index (auto-created)
│   └── policy_embeddings.pkl # Cached embeddings (auto-created)
├── tools/
│   ├── __init__.py
│   └── agent_tools.py        # LangChain tool definitions with JSON parsing
├── ui/
│   └── simple_app.py         # Streamlit web interface with voice recording
├── requirements.txt          # Python dependencies with specific versions
└── README.md                # This documentation
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.12
- ollama
- ffmpeg
- Git

### Step 1: Clone and Setup Environment
```bash
git clone <repository-url>

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Setup Ollama (Recommended)
```bash
# Install Ollama from https://ollama.ai
# Pull the required model
ollama pull llama3.2:latest
```

## 🚀 Usage

### Method 1: Full Setup (Recommended)

#### 1. Start the FastAPI Server (Optional - for tracking number API)
```bash
cd api
uvicorn main:app --reload --port 8000
```

#### 2. Launch the Streamlit Interface
```bash
streamlit run ui/simple_app.py
```

#### 3. Access the Application
Open your browser to `http://localhost:8501`

### Method 2: Streamlit Only (Simplified)
```bash
# Just run the Streamlit app - works without API server
streamlit run ui/simple_app.py
```

## 🎯 How to Use

### 🎤 Voice Input (Real-time Recording)
1. **Click the microphone button** in the Voice Input section
2. **Record your message** (e.g., "Track order ORD123")
3. **Click stop** when finished recording
4. **Click "Process Recorded Audio"** to transcribe and process
5. **View the response** in the chat interface

### ⌨️ Text Input
1. **Type your question** in the text input box
2. **Click "Send"** or press Enter
3. **View the agent's response** in the chat

### 💡 Sample Queries
Try these voice or text commands:

#### Order Tracking
- "Track order ORD123"
- "Where is my package TRK123456789?"
- "What's the status of order ORD124?"

#### Returns & Exchanges  
- "I want to return my headphones from order ORD123 because they're damaged"
- "Check if I can return the laptop from order ORD124"
- "Return policy for electronics"

#### General Policies
- "What's your return policy?"
- "How long do I have to return items?"
- "Can I return opened electronics?"

#### Customer Service
- "Show me orders for customer CUST001"
- "Get my order history"

## 🔧 Components

### 1. Voice Processing Pipeline (`agent/voice_processor.py`)
- **Technology**: OpenAI Whisper
- **Models**: Supports tiny, base, small, medium, large
- **Input**: Audio files (WAV, MP3, M4A)
- **Output**: Transcribed text

### 2. Customer Service Agent (`agent/customer_agent.py`)
- **Framework**: LangChain ReAct Agent
- **LLM**: Ollama (with fallback to rule-based)
- **Memory**: Conversation buffer for context
- **Tools**: 5 specialized tools for different tasks

### 3. Agent Tools (`tools/agent_tools.py`)
- **track_order**: Get order status by order ID
- **track_by_tracking_number**: Track packages by tracking number
- **check_return_eligibility**: AI-powered return assessment
- **search_return_policies**: RAG-based policy search
- **get_customer_orders**: Retrieve customer order history

### 4. RAG System (`rag/policy_rag.py`)
- **Embedding Model**: all-MiniLM-L6-v2 (sentence-transformers)
- **Vector Store**: FAISS with cosine similarity
- **Knowledge Base**: 20+ return policy statements
- **Retrieval**: Top-k relevant policy matching

### 5. Order Database (`data/orders.py`)
- **Database**: SQLite with sample data
- **Schema**: Orders with tracking, status, items
- **API**: FastAPI REST endpoints
- **Sample Data**: 5 pre-populated orders

### 6. User Interface (`ui/simple_app.py`)
- **Framework**: Streamlit with custom CSS styling
- **Features**: 
  - Real-time voice recording with streamlit-audiorecorder
  - Chat interface with conversation history
  - Text input with sample query generator
  - Responsive design for desktop and mobile
- **Voice Integration**: Browser-based recording, no file uploads needed
- **Error Handling**: Graceful fallbacks and user feedback

## 🧪 Testing

### Test Order Tracking
```python
# Test with sample order IDs
ORD123, ORD124, ORD125, ORD126, ORD127

# Test with sample tracking numbers  
TRK123456789, TRK987654321, TRK555666777
```

### Test Return Requests
```python
# Sample return scenarios
"Return headphones from ORD123 - damaged"
"Return laptop from ORD124 - wrong model"
"Return shoes from ORD125 - wrong size"
```

### Test Voice Processing
1. Record a voice message: "Track my order O-R-D-123"
2. Upload the audio file
3. Verify transcription accuracy and agent response

## 🔍 API Endpoints

### FastAPI Order API (`http://localhost:8000`)
- `GET /` - API health check and information
- `GET /order/status/{order_id}` - Get detailed order status
- `GET /customer/{customer_id}/orders` - Retrieve all customer orders  
- `GET /order/track/{tracking_number}` - Track package by tracking number

### Example API Usage
```bash
# Check API status
curl http://localhost:8000/

# Track specific order
curl http://localhost:8000/order/status/ORD123

# Track by tracking number  
curl http://localhost:8000/order/track/TRK123456789

# Get customer orders
curl http://localhost:8000/customer/CUST001/orders
```

### API Response Format
```json
{
  "order_id": "ORD123",
  "status": "shipped", 
  "tracking_info": "TRK123456789",
  "estimated_delivery": "2025-08-23",
  "items": [
    {"name": "Wireless Headphones", "quantity": 1}
  ]
}
```

## 🎨 Customization

### Adding New Return Policies
Edit `data/return_policies.py` and rebuild the RAG index:
```python
# Add new policies to RETURN_POLICIES list
# Delete rag/policy_index.faiss and rag/policy_embeddings.pkl
# Restart the application
```

### Adding New Tools
Create new tools in `tools/agent_tools.py`:
```python
@tool
def your_new_tool(param: str) -> str:
    """Tool description for the agent"""
    # Implementation
    return "Result"
```

### Customizing the UI
Modify `ui/streamlit_app.py` to change:
- Layout and styling
- Chat interface behavior  
- Quick action buttons
- Sample queries


## 🔧 Troubleshooting

### Common Issues

#### 1. Voice Processing Issues
**Problem**: "Voice processing unavailable" error
- **Solution**: Ensure OpenAI Whisper is properly installed
- **Check**: Run `pip list | grep whisper` to verify installation
- **Fix**: Reinstall with `pip install git+https://github.com/openai/whisper.git`

#### 2. Agent Not Responding  
**Problem**: Agent returns error messages instead of helpful responses
- **Check**: Verify Ollama is running: `ollama list`
- **Fix**: Install and start Ollama: `ollama pull llama3.2:latest`
- **Alternative**: The system will use rule-based fallbacks if LLM is unavailable

#### 3. Audio Recording Issues
**Problem**: Microphone not working in browser
- **Solution**: Grant microphone permissions in browser
- **Check**: Test with other sites to verify microphone works
- **Alternative**: Use text input instead

#### 4. API Connection Errors
**Problem**: "API connection failed" for tracking numbers
- **Solution**: Start the FastAPI server: `uvicorn api.main:app --reload`
- **Check**: Verify API is running at `http://localhost:8000`
- **Note**: Order ID tracking works without API, only tracking numbers need it

#### 5. Memory/Performance Issues
**Problem**: Slow responses or high memory usage
- **Solution**: Use smaller Whisper model: Set `model_size="tiny"` in voice_processor.py
- **Alternative**: Restart the Streamlit application
- **Check**: Monitor CPU/RAM usage during voice processing

### Environment Setup Issues

#### Python Version Compatibility
- **Requirement**: Python 3.12 (tested on 3.12)
- **Issue**: Some packages may not work on older Python versions
- **Solution**: Update to Python 3.12 for best compatibility

#### Virtual Environment Issues  
```bash
# If venv creation fails
python -m pip install --upgrade pip
python -m venv venv --clear
```

#### Package Installation Issues
```bash
# If specific packages fail to install
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt --no-cache-dir
```