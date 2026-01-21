"""
Database Provisioning Script
Provisions schema/tables and loads data from SQL files
Reads connection string from .env file
"""

import os
import pyodbc
from dotenv import load_dotenv
import re
from pathlib import Path


class DatabaseProvisioner:
    """Class to handle database provisioning and data loading"""
    
    def __init__(self):
        """Initialize the provisioner with connection string from .env"""
        load_dotenv()
        self.connection_string = os.getenv('SQL_CONNECTION_STRING')
        
        if not self.connection_string:
            raise ValueError("SQL_CONNECTION_STRING not found in .env file")
        
        # Read SQL file paths from .env
        self.cleanup_db_script = os.getenv('CLEANUP_DB_SCRIPT')
        self.initialize_db_script = os.getenv('INITIALIZE_DB_SCRIPT')
        self.load_db_script = os.getenv('LOAD_DB_SCRIPT')
        
        self.connection = None
        
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = pyodbc.connect(self.connection_string)
            print("✓ Successfully connected to database")
            return True
        except Exception as e:
            print(f"✗ Error connecting to database: {e}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            print("✓ Database connection closed")
    
    def execute_sql_file(self, sql_file_path, batch_separator='GO'):
        """
        Execute SQL statements from a file
        
        Args:
            sql_file_path: Path to the SQL file
            batch_separator: Separator for SQL batches (default: 'GO')
        """
        if not os.path.exists(sql_file_path):
            print(f"✗ File not found: {sql_file_path}")
            return False
        
        try:
            # Read the SQL file
            with open(sql_file_path, 'r', encoding='utf-8') as file:
                sql_content = file.read()
            
            print(f"\n📄 Processing file: {Path(sql_file_path).name}")
            
            # Split by batch separator (GO statements)
            batches = self._split_sql_batches(sql_content, batch_separator)
            
            cursor = self.connection.cursor()
            total_batches = len(batches)
            successful_batches = 0
            
            print(f"   Found {total_batches} SQL batches to execute")
            
            for i, batch in enumerate(batches, 1):
                batch = batch.strip()
                if not batch or batch.startswith('--'):
                    continue
                
                try:
                    # Execute the batch
                    cursor.execute(batch)
                    self.connection.commit()
                    successful_batches += 1
                    
                    # Show progress every 100 batches
                    if i % 100 == 0:
                        print(f"   Progress: {i}/{total_batches} batches executed")
                        
                except pyodbc.Error as e:
                    # Some errors might be expected depending on context
                    error_msg = str(e)
                    error_lower = error_msg.lower()
                    batch_upper = batch.upper()
                    
                    # For cleanup operations: objects not existing is OK
                    if ('cannot drop' in error_lower or 
                        'does not exist' in error_lower) and 'DROP' in batch_upper:
                        print(f"   ⚠ Batch {i}: Object already dropped or doesn't exist (skipping)")
                        successful_batches += 1
                    # For creation operations: schema/object already exists is OK
                    elif ('already exists' in error_lower or 
                          'there is already an object' in error_lower or
                          'already an object named' in error_lower) and 'CREATE' in batch_upper:
                        print(f"   ⚠ Batch {i}: Object already exists (skipping)")
                        successful_batches += 1
                    else:
                        # Real error - show full message
                        print(f"   ✗ Error in batch {i}: {error_msg[:200]}...")
                        # Show the batch content for debugging (first 100 chars)
                        print(f"      Batch content: {batch[:100]}...")
                        # Continue with next batch instead of stopping
                        continue
            
            cursor.close()
            print(f"✓ Completed: {successful_batches}/{total_batches} batches executed successfully")
            return True
            
        except Exception as e:
            print(f"✗ Error executing SQL file: {e}")
            return False
    
    def _split_sql_batches(self, sql_content, separator='GO'):
        """
        Split SQL content into batches
        
        Args:
            sql_content: SQL script content
            separator: Batch separator (default: 'GO')
        
        Returns:
            List of SQL batches
        """
        # Split by GO statements (case insensitive, must be on its own line)
        pattern = re.compile(r'^\s*' + re.escape(separator) + r'\s*$', re.IGNORECASE | re.MULTILINE)
        batches = pattern.split(sql_content)
        
        # If no GO separators found, try splitting by semicolons for individual statements
        if len(batches) == 1:
            # Check if it's a file with SET IDENTITY_INSERT and INSERT statements
            if 'INSERT INTO' in sql_content:
                # Split by INSERT INTO to preserve IDENTITY_INSERT blocks
                batches = self._split_insert_statements(sql_content)
            else:
                batches = [sql_content]
        
        return [b.strip() for b in batches if b.strip()]
    
    def _split_insert_statements(self, sql_content):
        """
        Split SQL content with INSERT statements intelligently
        Keeps SET IDENTITY_INSERT ON/OFF with their related inserts
        """
        batches = []
        lines = sql_content.split('\n')
        current_batch = []
        
        for line in lines:
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('--'):
                continue
            
            # Keep USE statements separate
            if line.upper().startswith('USE '):
                if current_batch:
                    batches.append('\n'.join(current_batch))
                    current_batch = []
                batches.append(line)
                continue
            
            # Add line to current batch
            current_batch.append(line)
            
            # When we hit IDENTITY_INSERT OFF, complete the batch
            if 'SET IDENTITY_INSERT' in line.upper() and 'OFF' in line.upper():
                batches.append('\n'.join(current_batch))
                current_batch = []
        
        # Add any remaining batch
        if current_batch:
            batches.append('\n'.join(current_batch))
        
        return batches
    
    def execute_multiple_files(self, sql_files):
        """
        Execute multiple SQL files in order
        
        Args:
            sql_files: List of SQL file paths
        """
        if not self.connection:
            print("✗ Not connected to database")
            return False
        
        print(f"\n{'='*60}")
        print(f"Starting database provisioning")
        print(f"{'='*60}")
        
        success_count = 0
        for sql_file in sql_files:
            if self.execute_sql_file(sql_file):
                success_count += 1
        
        print(f"\n{'='*60}")
        print(f"Provisioning complete: {success_count}/{len(sql_files)} files executed successfully")
        print(f"{'='*60}\n")
        
        return success_count == len(sql_files)
    
    def test_connection(self):
        """Test the database connection and show info"""
        if not self.connection:
            return False
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT @@VERSION as version")
            version = cursor.fetchone()[0]
            
            cursor.execute("SELECT DB_NAME() as database_name")
            db_name = cursor.fetchone()[0]
            
            print(f"\n{'='*60}")
            print("Database Connection Information")
            print(f"{'='*60}")
            print(f"Database: {db_name}")
            print(f"Version: {version[:80]}...")
            print(f"{'='*60}\n")
            
            cursor.close()
            return True
        except Exception as e:
            print(f"✗ Error testing connection: {e}")
            return False
    
    def verify_schemas_exist(self, expected_schemas=None):
        """
        Verify that expected schemas exist in the database
        
        Args:
            expected_schemas: List of schema names to check (default: ['production', 'sales'])
        
        Returns:
            True if all schemas exist, False otherwise
        """
        if expected_schemas is None:
            expected_schemas = ['production', 'sales']
        
        if not self.connection:
            print("✗ Not connected to database")
            return False
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT SCHEMA_NAME 
                FROM INFORMATION_SCHEMA.SCHEMATA 
                WHERE SCHEMA_NAME IN ({})
            """.format(','.join(['?' for _ in expected_schemas])), expected_schemas)
            
            existing_schemas = [row[0] for row in cursor.fetchall()]
            cursor.close()
            
            print(f"\n{'='*60}")
            print("Schema Verification")
            print(f"{'='*60}")
            
            all_exist = True
            for schema in expected_schemas:
                if schema in existing_schemas:
                    print(f"✓ Schema '{schema}' exists")
                else:
                    print(f"✗ Schema '{schema}' does NOT exist")
                    all_exist = False
            
            print(f"{'='*60}\n")
            return all_exist
            
        except Exception as e:
            print(f"✗ Error verifying schemas: {e}")
            return False
    
    def verify_tables_exist(self, expected_tables=None):
        """
        Verify that expected tables exist in the database
        
        Args:
            expected_tables: Dict of schema->list of table names (default: production and sales tables)
        
        Returns:
            True if all tables exist, False otherwise
        """
        if expected_tables is None:
            expected_tables = {
                'production': ['brands', 'categories', 'products', 'stocks'],
                'sales': ['customers', 'stores', 'staffs', 'orders', 'order_items']
            }
        
        if not self.connection:
            print("✗ Not connected to database")
            return False
        
        try:
            cursor = self.connection.cursor()
            
            print(f"\n{'='*60}")
            print("Table Verification")
            print(f"{'='*60}")
            
            all_exist = True
            total_tables = 0
            existing_count = 0
            
            for schema, tables in expected_tables.items():
                print(f"\nSchema: {schema}")
                for table in tables:
                    total_tables += 1
                    cursor.execute("""
                        SELECT COUNT(*) 
                        FROM INFORMATION_SCHEMA.TABLES 
                        WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
                    """, schema, table)
                    
                    exists = cursor.fetchone()[0] > 0
                    if exists:
                        print(f"  ✓ Table '{schema}.{table}' exists")
                        existing_count += 1
                    else:
                        print(f"  ✗ Table '{schema}.{table}' does NOT exist")
                        all_exist = False
            
            print(f"\n{'='*60}")
            print(f"Tables Found: {existing_count}/{total_tables}")
            print(f"{'='*60}\n")
            
            cursor.close()
            return all_exist
            
        except Exception as e:
            print(f"✗ Error verifying tables: {e}")
            return False
    
    def verify_data_loaded(self, tables_to_check=None):
        """
        Verify that data was loaded into tables by checking record counts
        
        Args:
            tables_to_check: Dict of schema->list of table names to check
        
        Returns:
            True if all tables have data, False otherwise
        """
        if tables_to_check is None:
            tables_to_check = {
                'production': ['brands', 'categories', 'products', 'stocks'],
                'sales': ['customers', 'stores', 'staffs', 'orders', 'order_items']
            }
        
        if not self.connection:
            print("✗ Not connected to database")
            return False
        
        try:
            cursor = self.connection.cursor()
            
            print(f"\n{'='*60}")
            print("Data Verification")
            print(f"{'='*60}")
            
            all_have_data = True
            total_records = 0
            
            for schema, tables in tables_to_check.items():
                print(f"\nSchema: {schema}")
                for table in tables:
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM [{schema}].[{table}]")
                        count = cursor.fetchone()[0]
                        total_records += count
                        
                        if count > 0:
                            print(f"  ✓ Table '{schema}.{table}' has {count:,} records")
                        else:
                            print(f"  ⚠ Table '{schema}.{table}' is EMPTY")
                            all_have_data = False
                    except Exception as e:
                        print(f"  ✗ Error checking '{schema}.{table}': {str(e)[:60]}...")
                        all_have_data = False
            
            print(f"\n{'='*60}")
            print(f"Total Records: {total_records:,}")
            print(f"{'='*60}\n")
            
            cursor.close()
            return all_have_data
            
        except Exception as e:
            print(f"✗ Error verifying data: {e}")
            return False


def display_menu():
    """Display the main menu"""
    print(f"\n{'='*60}")
    print("DATABASE PROVISIONING MENU")
    print(f"{'='*60}")
    print("1. Initialize Database (Create Schema/Tables)")
    print("2. Load Data")
    print("3. Cleanup Database")
    print("4. Run All (Cleanup → Initialize → Load)")
    print("5. Verify Database (Schemas, Tables, Data)")
    print("6. Exit")
    print(f"{'='*60}")


def get_sql_file_path(script_path):
    """
    Convert script path from .env to absolute path
    
    Args:
        script_path: Path from .env file
        
    Returns:
        Absolute path as string, or None if script_path is None
    """
    if not script_path:
        return None
    
    path = Path(script_path)
    if not path.is_absolute():
        path = Path(__file__).parent / path
    
    return str(path) if path.exists() else None


def main():
    """Main execution function"""
    
    # Initialize provisioner
    provisioner = DatabaseProvisioner()
    
    # Connect to database
    if not provisioner.connect():
        return
    
    # Test connection
    provisioner.test_connection()
    
    # Main menu loop
    while True:
        display_menu()
        
        try:
            choice = input("\nEnter your choice (1-5): ").strip()
            
            if choice == '1':
                # Initialize Database
                print("\n🔧 Initializing Database...")
                init_path = get_sql_file_path(provisioner.initialize_db_script)
                if init_path:
                    success = provisioner.execute_sql_file(init_path)
                    if success:
                        # Verify schemas and tables were created
                        provisioner.verify_schemas_exist()
                        provisioner.verify_tables_exist()
                else:
                    print("✗ Initialize DB script not found or not configured")
                    print(f"  Check INITIALIZE_DB_SCRIPT in .env: {provisioner.initialize_db_script}")
            
            elif choice == '2':
                # Load Data
                print("\n📊 Loading Data...")
                load_path = get_sql_file_path(provisioner.load_db_script)
                if load_path:
                    success = provisioner.execute_sql_file(load_path)
                    if success:
                        # Verify data was loaded
                        provisioner.verify_data_loaded()
                else:
                    print("✗ Load DB script not found or not configured")
                    print(f"  Check LOAD_DB_SCRIPT in .env: {provisioner.load_db_script}")
            
            elif choice == '3':
                # Cleanup Database
                print("\n🧹 Cleaning up Database...")
                cleanup_path = get_sql_file_path(provisioner.cleanup_db_script)
                if cleanup_path:
                    provisioner.execute_sql_file(cleanup_path)
                else:
                    print("✗ Cleanup DB script not found or not configured")
                    print(f"  Check CLEANUP_DB_SCRIPT in .env: {provisioner.cleanup_db_script}")
            
            elif choice == '4':
                # Run All
                print("\n🚀 Running All Operations...")
                sql_files = []
                
                # Build file list in order
                cleanup_path = get_sql_file_path(provisioner.cleanup_db_script)
                if cleanup_path:
                    sql_files.append(cleanup_path)
                
                init_path = get_sql_file_path(provisioner.initialize_db_script)
                if init_path:
                    sql_files.append(init_path)
                
                load_path = get_sql_file_path(provisioner.load_db_script)
                if load_path:
                    sql_files.append(load_path)
                
                if sql_files:
                    print(f"\n📋 SQL files to execute:")
                    for f in sql_files:
                        print(f"  - {Path(f).name}")
                    success = provisioner.execute_multiple_files(sql_files)
                    if success:
                        # Verify everything after running all
                        print("\n🔍 Running post-provisioning verification...")
                        provisioner.verify_schemas_exist()
                        provisioner.verify_tables_exist()
                        provisioner.verify_data_loaded()
                else:
                    print("✗ No SQL files found to execute")
                    print("  Check .env file configuration")
            
            elif choice == '5':
                # Verify Database
                print("\n🔍 Verifying Database...")
                provisioner.verify_schemas_exist()
                provisioner.verify_tables_exist()
                provisioner.verify_data_loaded()
            
            elif choice == '6':
                # Exit
                print("\n👋 Exiting...")
                break
            
            else:
                print("\n⚠ Invalid choice. Please enter a number between 1 and 6.")
        
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted by user. Exiting...")
            break
        except Exception as e:
            print(f"\n✗ Error: {e}")
    
    # Disconnect
    provisioner.disconnect()
    
    print("\n✓ Provisioning script completed")


if __name__ == "__main__":
    main()
