"""
Semantic Kernel SQL Server Agent - Streamlit UI
A web-based user interface for the SQL Server Agent using Streamlit.

Requirements:
pip install streamlit semantic-kernel pyodbc python-dotenv
"""

import asyncio
import os
import streamlit as st
from agents.sql_server_agent import SQLServerAgent


def initialize_agent(use_azure=False):
    """Initialize the SQL Server Agent."""
    # Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your-api-key-here")
    SQL_CONNECTION_STRING = os.getenv("SQL_CONNECTION_STRING")

    if not SQL_CONNECTION_STRING:
        st.error("Error: SQL_CONNECTION_STRING environment variable is not set.")
        st.stop()

    # Create agent
    agent = SQLServerAgent(
        api_key=OPENAI_API_KEY,
        connection_string=SQL_CONNECTION_STRING,
        use_azure=use_azure
    )
    
    return agent


async def get_database_summary(agent):
    """Get a summary of the database structure."""
    try:
        # Get schema information
        schema_info = agent.sql_plugin.get_schema("all")
        return schema_info
    except Exception as e:
        return f"Error getting database summary: {str(e)}"


async def get_agent_response(agent, user_input):
    """Get response from the agent asynchronously."""
    return await agent.chat(user_input)


def main():
    """Main Streamlit application."""
    # Load environment variables
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    # Page configuration
    st.set_page_config(
        page_title="SQL Server Agent Chat",
        page_icon="🤖",
        layout="wide"
    )

    # Title and description
    st.title("🤖 SQL Server Agent Chat")
    st.markdown("""
    Ask questions about your database in natural language. The agent will help you query and analyze your data.
    
    **Examples:**
    - What tables are in the database?
    - Show me all customers from New York
    - What's the total revenue for last month?
    """)

    # Initialize session state for chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Initialize Azure OpenAI setting from environment variable
    if "use_azure" not in st.session_state:
        global_llm_service = os.getenv("GLOBAL_LLM_SERVICE", "OpenAI").strip('"')
        st.session_state.use_azure = global_llm_service.lower() == "azureopenai"
    
    # Initialize database summary cache
    if "db_summary" not in st.session_state:
        st.session_state.db_summary = None

    # Initialize agent in session state
    if "agent" not in st.session_state:
        with st.spinner("Initializing SQL Server Agent..."):
            st.session_state.agent = initialize_agent(st.session_state.use_azure)
        st.success("Agent initialized successfully!")

    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Ask a question about your database..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)

        # Get agent response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    # Run async function
                    response = asyncio.run(get_agent_response(st.session_state.agent, prompt))
                    st.markdown(response)
                    
                    # Add assistant response to chat history
                    st.session_state.messages.append({"role": "assistant", "content": response})
                except Exception as e:
                    error_message = f"Error: {str(e)}"
                    st.error(error_message)
                    st.session_state.messages.append({"role": "assistant", "content": error_message})

    # Sidebar with additional options
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Azure OpenAI toggle
        use_azure = st.checkbox(
            "Use Azure OpenAI",
            value=st.session_state.use_azure,
            help="Toggle between OpenAI and Azure OpenAI"
        )
        
        # If the Azure setting changed, reinitialize the agent
        if use_azure != st.session_state.use_azure:
            st.session_state.use_azure = use_azure
            with st.spinner("Reinitializing agent with new settings..."):
                st.session_state.agent = initialize_agent(use_azure)
                st.session_state.db_summary = None  # Clear cached summary
            st.success("Agent reinitialized!")
            st.rerun()
        
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.rerun()
        
        st.markdown("---")
        
        # Database Summary Section
        st.markdown("### 📊 Database Summary")
        
        if "agent" in st.session_state:
            if st.button("🔄 Refresh Database Info"):
                with st.spinner("Loading database information..."):
                    st.session_state.db_summary = asyncio.run(
                        get_database_summary(st.session_state.agent)
                    )
            
            # Load summary if not already loaded
            if st.session_state.db_summary is None and "agent" in st.session_state:
                with st.spinner("Loading database information..."):
                    st.session_state.db_summary = asyncio.run(
                        get_database_summary(st.session_state.agent)
                    )
            
            # Display database summary in an expander
            if st.session_state.db_summary:
                with st.expander("📋 View Database Schema", expanded=False):
                    st.text(st.session_state.db_summary)
        
        st.markdown("---")
        st.markdown("### ℹ️ About")
        st.markdown("""
        This application uses Semantic Kernel and AI to interact with your SQL Server database using natural language.
        
        **Powered by:**
        - Semantic Kernel
        - OpenAI / Azure OpenAI
        - Streamlit
        """)
        
        st.markdown("---")
        st.markdown("### 🔌 Connection Status")
        if "agent" in st.session_state:
            st.success("✅ Connected to database")
            ai_service = "Azure OpenAI" if st.session_state.use_azure else "OpenAI"
            st.info(f"🤖 Using: {ai_service}")
        else:
            st.warning("⚠️ Not connected")


if __name__ == "__main__":
    main()
