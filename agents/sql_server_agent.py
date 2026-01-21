"""
SQL Server Agent implementation
AI Agent that can interact with SQL Server using natural language.
"""

import os
import semantic_kernel as sk
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion, OpenAIChatCompletion
from semantic_kernel.connectors.ai.function_choice_behavior import FunctionChoiceBehavior
from semantic_kernel.contents.chat_history import ChatHistory
from plugins.sql_server_plugin import SQLServerPlugin


class SQLServerAgent:
    """AI Agent that can interact with SQL Server using natural language."""

    def __init__(self, api_key: str, connection_string: str, use_azure: bool = False):
        # Initialize Semantic Kernel
        self.kernel = sk.Kernel()

        # Add AI service (OpenAI or Azure OpenAI)
        if use_azure:
            self.kernel.add_service(
                AzureChatCompletion(
                    deployment_name=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),
                    endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
                    api_key=api_key
                )
            )
        else:
            self.kernel.add_service(
                OpenAIChatCompletion(
                    ai_model_id=os.getenv("MODEL_NAME", "gpt-4o"),
                    api_key=api_key
                )
            )

        # Add SQL Server plugin
        self.sql_plugin = SQLServerPlugin(connection_string)
        self.kernel.add_plugin(self.sql_plugin, "SQLServerPlugin")

        # Initialize chat history
        self.chat_history = ChatHistory()
        self.chat_history.add_system_message(
            "You are a helpful SQL Server database assistant. You can help users query and understand their database. "
            "When asked questions about data, use the available functions to get schema information and execute queries. "
            "Always verify the schema before writing queries to ensure accuracy. "
            "IMPORTANT: Always use square brackets around schema and table names in SQL queries (e.g., [sales].[customers], [production].[products]). "
            "This is required because some schema names like 'production' are reserved keywords in SQL Server. "
            "Format: SELECT * FROM [SchemaName].[TableName] WHERE [ColumnName] = value "
            "When you execute a query, explain the SQL query you're using to the user. "
            "Provide clear, helpful responses and explain what you're doing."
        )

    async def chat(self, user_message: str) -> str:
        """Process a user message and return the agent's response."""
        # Add user message to history
        self.chat_history.add_user_message(user_message)

        # Configure function calling
        execution_settings = sk.connectors.ai.open_ai.OpenAIChatPromptExecutionSettings(
            function_choice_behavior=FunctionChoiceBehavior.Auto()
        )

        # Get response from the agent
        response = await self.kernel.get_service().get_chat_message_contents(
            chat_history=self.chat_history,
            settings=execution_settings,
            kernel=self.kernel
        )

        # Add assistant response to history
        self.chat_history.add_assistant_message(str(response[0]))

        return str(response[0])
