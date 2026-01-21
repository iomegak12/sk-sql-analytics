"""
Semantic Kernel SQL Server Agent
A sample application demonstrating how to build an AI agent that can query SQL Server
using natural language with Semantic Kernel.

Requirements:
pip install semantic-kernel pyodbc python-dotenv
"""

import asyncio
import os
from agents.sql_server_agent import SQLServerAgent


async def main():
    """Main application entry point."""

    # Configuration
    # For OpenAI
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "your-api-key-here")

    # SQL Server connection string
    # Format: "Driver={ODBC Driver 17 for SQL Server};Server=localhost;Database=YourDB;UID=user;PWD=password"
    # Note: TrustServerCertificate=yes is needed for ODBC Driver 18 with self-signed certificates
    SQL_CONNECTION_STRING = os.getenv("SQL_CONNECTION_STRING")

    if not SQL_CONNECTION_STRING:
        print("Error: SQL_CONNECTION_STRING environment variable is not set.")
        return

    # Determine which LLM service to use from environment variable
    global_llm_service = os.getenv("GLOBAL_LLM_SERVICE", "OpenAI").strip('"')
    use_azure = global_llm_service.lower() == "azureopenai"
    
    # Create agent
    print(f"Initializing SQL Server Agent with {global_llm_service}...")
    agent = SQLServerAgent(
        api_key=OPENAI_API_KEY,
        connection_string=SQL_CONNECTION_STRING,
        use_azure=use_azure
    )

    print("\nSQL Server Agent Ready!")
    print("You can ask questions about your database in natural language.")
    print("Examples:")
    print("  - What tables are in the database?")
    print("  - Show me all customers from New York")
    print("  - What's the total revenue for last month?")
    print("\nType 'exit' to quit.\n")

    # Interactive chat loop
    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ['exit', 'quit', 'bye']:
            print("Goodbye!")
            break

        if not user_input:
            continue

        # Get agent response
        response = await agent.chat(user_input)
        print(f"\nAgent: {response}\n")


if __name__ == "__main__":
    # Load environment variables from .env file if available
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    # Run the agent
    asyncio.run(main())
