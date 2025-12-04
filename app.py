# FILE 9: app.py (Streamlit)
# ============================================================================
"""
Streamlit Application for AI Agent
Interactive web interface for the intelligent agent system
"""
import streamlit as st
import requests
import json
from typing import Dict, Any
from datetime import datetime


# Page configuration
st.set_page_config(
    page_title="AI Agent - GlobalMart Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS styling
st.markdown("""
<style>
    .main {
        padding: 0rem 1rem;
    }
    .stChatMessage {
        background-color: #f0f2f6;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
    .header-title {
        color: #1f77b4;
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        color: #555;
        font-size: 1.1rem;
        margin-bottom: 1.5rem;
    }
    .tool-box {
        background-color: #e8f4f8;
        border-left: 4px solid #1f77b4;
        padding: 1rem;
        border-radius: 5px;
        margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# API configuration
API_URL = "http://localhost:8000"


def check_api_health() -> bool:
    """Check if the API is available"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False


def get_available_tools() -> list:
    """Get list of available tools from API"""
    try:
        response = requests.get(f"{API_URL}/tools", timeout=5)
        if response.status_code == 200:
            return response.json()
        return []
    except:
        return []


def send_query(query: str, include_routing: bool = False) -> Dict[str, Any]:
    """Send query to the AI Agent API"""
    try:
        payload = {
            "query": query,
            "include_routing": include_routing
        }
        response = requests.post(
            f"{API_URL}/query",
            json=payload,
            timeout=30
        )
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"API error: {response.status_code}"}
    except requests.exceptions.Timeout:
        return {"error": "Request timeout. The API took too long to respond."}
    except Exception as e:
        return {"error": str(e)}


def display_tool_info():
    """Display available tools information"""
    st.subheader("📚 Available Tools")
    
    tools_info = {
        "🏪 GlobalMart RAG": "Questions about GlobalMart policies, services, shipping, returns, customer service, payment methods, store hours, and warranties.",
        "🧮 Calculator": "Mathematical calculations, arithmetic operations, percentages, and numerical computations.",
        "📖 Wikipedia Search": "General knowledge questions, facts about people, places, concepts, and historical events."
    }
    
    cols = st.columns(len(tools_info))
    for idx, (tool_name, tool_desc) in enumerate(tools_info.items()):
        with cols[idx]:
            st.markdown(f"""
            <div class="tool-box">
                <strong>{tool_name}</strong><br>
                {tool_desc}
            </div>
            """, unsafe_allow_html=True)


def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<div class="header-title">🤖 AI Agent - GlobalMart Assistant</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Your intelligent multi-tool assistant for all queries</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings & Info")
        
        # API Health Check
        st.subheader("API Status")
        if check_api_health():
            st.success("✓ API is online", icon="✅")
        else:
            st.error("✗ API is offline", icon="❌")
            st.warning("Make sure the API server is running on http://localhost:8000")
        
        st.divider()
        
        # Settings
        st.subheader("Query Options")
        show_routing = st.checkbox(
            "Show Tool Routing Info",
            value=False,
            help="Display which tool was used and the reasoning"
        )
        
        st.divider()
        
        # About
        st.subheader("About")
        st.info("""
        This is an AI Agent that intelligently routes your queries to the most appropriate tool:
        - **GlobalMart RAG** for company-specific questions
        - **Calculator** for mathematical operations
        - **Wikipedia** for general knowledge
        """)
    
    # Main content area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Display available tools
        display_tool_info()
        
        st.divider()
        
        # Query input section
        st.subheader("💬 Ask Me Anything")
        
        # Create chat history in session state
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
        
        # Query input
        user_query = st.text_area(
            "Enter your question:",
            placeholder="Example: What's the shipping cost to USA? Or: Calculate 15% of 200",
            height=100,
            label_visibility="collapsed"
        )
        
        # Submit button
        col_submit, col_clear = st.columns(2)
        with col_submit:
            submit_button = st.button(
                "🚀 Send Query",
                use_container_width=True,
                type="primary"
            )
        with col_clear:
            clear_button = st.button(
                "🗑️ Clear History",
                use_container_width=True
            )
        
        if clear_button:
            st.session_state.chat_history = []
            st.rerun()
        
        # Process query
        if submit_button and user_query.strip():
            with st.spinner("🔄 Processing your query..."):
                result = send_query(user_query, show_routing)
            
            if "error" in result:
                st.error(f"❌ Error: {result['error']}")
            else:
                # Add to chat history
                st.session_state.chat_history.append({
                    "query": user_query,
                    "response": result,
                    "timestamp": datetime.now().strftime("%H:%M:%S")
                })
                
                # Display result
                st.success("✓ Query processed successfully!")
                
                # Display final answer
                st.subheader("📌 Answer")
                st.info(result.get("final_answer", "No answer generated"))
                
                # Display tool results if available
                if "tool_results" in result and result["tool_results"]:
                    st.subheader("🔧 Tool Details")
                    for tool_result in result["tool_results"]:
                        with st.expander(f"📊 {tool_result.get('tool', 'Unknown Tool')}"):
                            st.write(f"**Reasoning:** {tool_result.get('reasoning', 'N/A')}")
                            st.write(f"**Result:** {tool_result.get('result', 'N/A')}")
                
                # Display routing info if requested
                if show_routing and "routing" in result and result["routing"]:
                    st.subheader("🛣️ Routing Information")
                    st.json(result["routing"])
    
    with col2:
        # Chat history sidebar
        st.subheader("📋 History")
        
        if st.session_state.chat_history:
            for idx, chat in enumerate(reversed(st.session_state.chat_history)):
                with st.expander(f"Q{len(st.session_state.chat_history) - idx}: {chat['query'][:30]}..."):
                    st.write(f"**Time:** {chat['timestamp']}")
                    st.write(f"**Answer:** {chat['response'].get('final_answer', 'N/A')[:100]}...")
        else:
            st.write("No query history yet.")
    
    # Footer
    st.divider()
    st.markdown(
        """
        <div style='text-align: center; color: #999; font-size: 0.9rem; padding: 1rem;'>
            <p>🚀 AI Agent v1.0 | GlobalMart Intelligent Assistant</p>
            <p>Powered by Google Generative AI</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()