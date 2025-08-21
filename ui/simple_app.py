"""
Simple Streamlit Customer Service UI
Simplified version with better error handling
"""

import streamlit as st
import tempfile
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent.voice_processor import VoiceProcessor
from audiorecorder import audiorecorder
from agent.customer_agent import process_customer_message
from agent.customer_agent import process_customer_message


# Page configuration
st.set_page_config(
    page_title="Customer Service Agent",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.main-header {
    background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
    padding: 1rem;
    border-radius: 10px;
    color: white;
    text-align: center;
    margin-bottom: 2rem;
}
.chat-message {
    padding: 1rem;
    border-radius: 10px;
    margin: 0.5rem 0;
}
.user-message {
    background-color: #e3f2fd;
    border-left: 4px solid #2196f3;
}
.assistant-message {
    background-color: #f3e5f5;
    border-left: 4px solid #9c27b0;
}
.sample-queries {
    background-color: #fff3e0;
    padding: 1rem;
    border-radius: 10px;
    border-left: 4px solid #ff9800;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent_loaded" not in st.session_state:
    st.session_state.agent_loaded = False

# Header
st.markdown("""
<div class="main-header">
    <h1>🎧 Voice-Enabled Customer Service Agent</h1>
    <p>Get help with orders, returns, and policies using voice or text</p>
</div>
""", unsafe_allow_html=True)

# Load agent with error handling
def load_agent():
    """Load the customer agent safely"""
    try:
        st.session_state.agent_loaded = True
        return process_customer_message
    except Exception as e:
        st.error(f"Error loading agent: {e}")
        return None

# Simple fallback agent (commented out for testing)
# def simple_agent(message):
#     """Simple fallback agent"""
#     message_lower = message.lower()
#     
#     if "ord123" in message_lower and "track" in message_lower:
#         return "Your order ORD123 has been shipped and is on its way. Tracking number: TRK123456789. Estimated delivery: August 23, 2025."
#     elif "ord124" in message_lower and "track" in message_lower:
#         return "Your order ORD124 has been delivered on August 20, 2025."
#     elif "return" in message_lower and "ord123" in message_lower:
#         return "✅ Your return request for items from order ORD123 is likely approved. Most items can be returned within 30 days in original condition."
#     elif "policy" in message_lower or "return" in message_lower:
#         return """Here are our main return policies:
# 
# 1. Returns are accepted within 30 days of purchase date for most items.
# 2. Items must be in original condition with tags attached for returns.
# 3. Electronics can be returned within 15 days if unopened and in original packaging.
# 4. Damaged or defective items can be returned at any time with proof of purchase.
# 5. Sale items and clearance products are final sale and cannot be returned."""
#     else:
#         return """Hello! I'm your customer service assistant. I can help you with:
# 
# 🚚 **Order Tracking**: Try "Track order ORD123"
# 📦 **Returns**: Try "I want to return items from order ORD123"
# 📋 **Return Policies**: Ask "What's your return policy?"
# 
# How can I assist you today?"""

# Get agent function
if not st.session_state.agent_loaded:
    agent_func = load_agent()
    if agent_func is None:
        # agent_func = simple_agent  # Commented out for testing
        st.error("⚠️ Agent failed to load. Please check the system.")
        agent_func = lambda x: "Sorry, the customer service agent is currently unavailable. Please try again later."
        st.warning("Using minimal error response - main agent testing mode")
else:
    try:
        agent_func = process_customer_message
    except:
        # agent_func = simple_agent  # Commented out for testing
        st.error("⚠️ Agent failed to load during runtime. Please check the system.")
        agent_func = lambda x: "Sorry, the customer service agent is currently unavailable. Please try again later."

# Sidebar
with st.sidebar:
    st.header("🛠️ Features")
    st.markdown("""
    - 🎤 **Record Audio**: Real-time browser recording
    - 📝 **Text Input**: Type your questions
    - 📦 **Order Tracking**: Track your orders
    - 🔄 **Returns**: Check return eligibility
    - 📋 **Policies**: Ask about return policies
    """)
    
    st.header("🎯 Sample Queries")
    st.markdown("""
    <div class="sample-queries">
    <b>Try these examples:</b><br>
    • "Track order ORD123"<br>
    • "Track order ORD124"<br>
    • "I want to return items from order ORD123"<br>
    • "What's your return policy?"<br>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.header("💬 Chat Interface")
    
    # Display chat messages
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.markdown(f"""
                <div class="chat-message user-message">
                    <b>You:</b> {message["content"]}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-message assistant-message">
                    <b>Assistant:</b> {message["content"]}
                </div>
                """, unsafe_allow_html=True)

with col2:
    st.header("🎤 Voice Input")
    
    # Real-time audio recording
    st.subheader("🔴 Record Audio")
    audio = audiorecorder("🎤 Click to record", "🔴 Recording... Click to stop")
    
    if len(audio) > 0:
        # Display the recorded audio
        st.audio(audio.export().read())
        
        # Process recorded audio
        if st.button("🎤 Process Recorded Audio"):
            tmp_filename = None
            try:
                # Save the recorded audio temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                    tmp_filename = tmp_file.name
                    audio.export(tmp_filename, format="wav")
                    
                    voice_processor = VoiceProcessor()
                    transcribed_text = voice_processor.transcribe_file(tmp_filename)
                    
                    st.success(f"Transcribed: {transcribed_text}")
                    
                    # Add to messages and process
                    st.session_state.messages.append({"role": "user", "content": transcribed_text})
                    
                    with st.spinner("Processing your request..."):
                        response = agent_func(transcribed_text)
                        st.session_state.messages.append({"role": "assistant", "content": response})
                    
                    st.rerun()
                    
            except Exception as e:
                # Fallback to demo transcription
                transcribed_text = "Track order ORD123"  # Demo transcription
                st.warning(f"Voice processing unavailable, using demo: {transcribed_text}")
                
                # Add to messages and process
                st.session_state.messages.append({"role": "user", "content": transcribed_text})
                
                with st.spinner("Processing your request..."):
                    response = agent_func(transcribed_text)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                
                st.rerun()
            
            finally:
                # Clean up temporary file
                if tmp_filename and os.path.exists(tmp_filename):
                    os.unlink(tmp_filename)
    
    
    st.info("💡 Tip: Use the record button above for real-time recording.")

# Text input
st.header("⌨️ Text Input")
user_input = st.text_input(
    "Type your message here:",
    placeholder="e.g., Track order ORD123 or What's your return policy?",
    key="text_input"
)

col1, col2, col3 = st.columns([1, 1, 3])

with col1:
    send_button = st.button("📤 Send", type="primary")

with col2:
    if st.button("💡 Try Sample"):
        sample_queries = [
            "Track order ORD123",
            "Track order ORD124", 
            "I want to return items from order ORD123",
            "What's your return policy?"
        ]
        import random
        sample_query = random.choice(sample_queries)
        # Process the sample query directly
        st.session_state.messages.append({"role": "user", "content": sample_query})
        with st.spinner("Processing sample query..."):
            response = agent_func(sample_query)
            st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()

if send_button and user_input:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Process message
    with st.spinner("Processing your request..."):
        response = agent_func(user_input)
        st.session_state.messages.append({"role": "assistant", "content": response})
    
    # Rerun to show the new messages
    st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    🎧 Voice-Enabled Customer Service Agent | Built with Streamlit, LangChain & Whisper
</div>
""", unsafe_allow_html=True)
