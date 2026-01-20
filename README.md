# SKSQLAnalytics

A Python-based SQL Server database provisioning and analytics tool with OpenAI integration for intelligent data analysis.

## Features

- **Interactive Database Provisioning**: Menu-driven interface for database operations
- **Automated SQL Execution**: Execute SQL scripts for cleanup, initialization, and data loading
- **Environment-Based Configuration**: All credentials and settings managed via `.env` file
- **Azure SQL Server Support**: Built for Azure SQL Database with proper connection handling
- **Batch Processing**: Smart SQL batch execution with progress tracking

## Prerequisites

- Python 3.12 or higher
- Azure SQL Database instance
- ODBC Driver 18 for SQL Server
- OpenAI API key (for analytics features)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd SKSQLAnalytics
```

2. Create and activate virtual environment:
```bash
python -m venv env
.\env\Scripts\activate  # Windows
# source env/bin/activate  # Linux/Mac
```

3. Install dependencies:
```bash
pip install pyodbc python-dotenv azure-ai-agents azure-ai-projects
```

4. Create `.env` file with your configuration:
```env
OPENAI_API_KEY=your-openai-api-key
MODEL_NAME=gpt-4o
SQL_CONNECTION_STRING=Driver={ODBC Driver 18 for SQL Server};Server=tcp:your-server.database.windows.net,1433;Database=your-db;Uid=your-user;Pwd=your-password;Encrypt=yes;TrustServerCertificate=no;Connection Timeout=30;
CLEANUP_DB_SCRIPT=./sql-files/cleanup-db.sql
INITIALIZE_DB_SCRIPT=./sql-files/initialize-db.sql
LOAD_DB_SCRIPT=./sql-files/load-data.sql
```

## Usage

### Database Provisioning

Run the interactive provisioning script:

```bash
python provision_database.py
```

Menu options:
1. **Initialize Database** - Create schema and tables
2. **Load Data** - Load data from SQL files
3. **Cleanup Database** - Clean up existing database objects
4. **Run All** - Execute all operations in sequence
5. **Exit** - Close connection and exit

### Test Connection

Test your database connection:

```bash
python test_connection.py
```

### Automated Provisioning

For automated/scripted provisioning:

```bash
python provision_auto.py
```

## Project Structure

```
SKSQLAnalytics/
├── provision_database.py    # Interactive database provisioning
├── provision_auto.py         # Automated provisioning script
├── test_connection.py        # Connection testing utility
├── server.py                 # Server/analytics functionality
├── .env                      # Environment configuration (not in git)
├── sql-files/               # SQL scripts directory
│   ├── cleanup-db.sql
│   ├── initialize-db.sql
│   └── load-data.sql
└── env/                     # Virtual environment (not in git)
```

## SQL Files

Place your SQL scripts in the `sql-files/` directory:

- **cleanup-db.sql**: DROP statements to clean up existing objects
- **initialize-db.sql**: CREATE statements for schema and tables
- **load-data.sql**: INSERT statements for data loading

Scripts support:
- `GO` batch separators
- Comments (`--`)
- Multi-statement batches
- `SET IDENTITY_INSERT` blocks

## Configuration

All configuration is managed through the `.env` file:

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | Your OpenAI API key |
| `MODEL_NAME` | OpenAI model to use (e.g., gpt-4o) |
| `SQL_CONNECTION_STRING` | Azure SQL connection string |
| `CLEANUP_DB_SCRIPT` | Path to cleanup SQL script |
| `INITIALIZE_DB_SCRIPT` | Path to initialization SQL script |
| `LOAD_DB_SCRIPT` | Path to data loading SQL script |

## Error Handling

The provisioning script includes robust error handling:
- Continues execution on non-critical errors
- Skips "already exists" errors gracefully
- Shows progress for large batch operations
- Provides detailed error messages with context

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Troubleshooting

### Connection Issues
- Verify ODBC Driver 18 is installed
- Check firewall rules for Azure SQL Server
- Ensure connection string is properly formatted
- Verify credentials in `.env` file

### SQL Execution Errors
- Check SQL syntax in script files
- Verify file paths in `.env` are correct
- Ensure files use UTF-8 encoding
- Review batch separators (`GO` statements)

## Support

For issues and questions, please open an issue in the repository.
