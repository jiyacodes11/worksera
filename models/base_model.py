"""
Base Model Class - Demonstrates OOP Concepts from Syllabus

Syllabus Concepts Covered:
- Classes and Objects
- Inheritance (child models will inherit from this base)
- Encapsulation (protected methods with _prefix)
- Exception Handling (try-except blocks)
- Functions with docstrings
"""

from database.db_connection import get_db_connection
import sqlite3


class BaseModel:
    """
    Base class for all database models.
    Provides common CRUD operations and database connection management.
    
    Demonstrates:
    - OOP: Base class for inheritance
    - Encapsulation: Protected methods (_execute_query)
    - Exception Handling: Try-except blocks for database operations
    """
    
    # Class variable (shared across all instances)
    _table_name = None
    
    def __init__(self):
        """Initialize the base model."""
        pass
    
    @staticmethod
    def _get_connection():
        """
        Protected method to get database connection.
        
        Returns:
            sqlite3.Connection: Database connection object or None
            
        Demonstrates:
        - Static method decorator
        - Exception handling
        """
        try:
            conn = get_db_connection()
            if not conn:
                raise ConnectionError("Failed to establish database connection")
            return conn
        except Exception as e:
            print(f"Database connection error: {e}")
            return None
    
    @staticmethod
    def _execute_query(query, params=None, fetch_one=False, fetch_all=False, commit=False):
        """
        Protected method to execute database queries with proper error handling.
        
        Args:
            query (str): SQL query to execute
            params (tuple, optional): Query parameters. Defaults to None.
            fetch_one (bool, optional): Fetch single row. Defaults to False.
            fetch_all (bool, optional): Fetch all rows. Defaults to False.
            commit (bool, optional): Commit transaction. Defaults to False.
            
        Returns:
            dict, list, int, or None: Query results based on parameters
            
        Demonstrates:
        - Function with multiple parameters
        - Default parameter values
        - Exception handling with specific exception types
        - Conditional execution (if-elif-else)
        """
        conn = None
        cursor = None
        result = None
        
        try:
            # Get database connection
            conn = BaseModel._get_connection()
            if not conn:
                return None
            
            cursor = conn.cursor()
            
            # Execute query with or without parameters
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Handle different return types
            if fetch_one:
                result = cursor.fetchone()
            elif fetch_all:
                result = cursor.fetchall()
            elif commit:
                conn.commit()
                result = cursor.lastrowid
            else:
                result = True
                
            return result
            
        except sqlite3.IntegrityError as e:
            print(f"Integrity Error: {e}")
            return None
        except sqlite3.OperationalError as e:
            print(f"Operational Error: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error in query execution: {e}")
            return None
        finally:
            # Cleanup: Close cursor and connection
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    @classmethod
    def get_by_id(cls, record_id):
        """
        Retrieve a record by ID.
        
        Args:
            record_id (int): Record ID to fetch
            
        Returns:
            dict: Record data or None
            
        Demonstrates:
        - Class method decorator
        - String formatting
        """
        if not cls._table_name:
            raise NotImplementedError("Table name not set for this model")
        
        query = f"SELECT * FROM {cls._table_name} WHERE id = ?"
        return cls._execute_query(query, (record_id,), fetch_one=True)
    
    @classmethod
    def get_all(cls):
        """
        Retrieve all records from the table.
        
        Returns:
            list: List of all records
            
        Demonstrates:
        - Class method
        - List return type
        """
        if not cls._table_name:
            raise NotImplementedError("Table name not set for this model")
        
        query = f"SELECT * FROM {cls._table_name}"
        result = cls._execute_query(query, fetch_all=True)
        return result if result else []
    
    @classmethod
    def delete_by_id(cls, record_id):
        """
        Delete a record by ID.
        
        Args:
            record_id (int): Record ID to delete
            
        Returns:
            bool: True if successful, False otherwise
            
        Demonstrates:
        - Boolean return type
        - Commit operation
        """
        if not cls._table_name:
            raise NotImplementedError("Table name not set for this model")
        
        query = f"DELETE FROM {cls._table_name} WHERE id = ?"
        result = cls._execute_query(query, (record_id,), commit=True)
        return result is not None
    
    @staticmethod
    def validate_required_fields(data, required_fields):
        """
        Validate that required fields are present in data dictionary.
        
        Args:
            data (dict): Data dictionary to validate
            required_fields (tuple): Tuple of required field names
            
        Returns:
            tuple: (is_valid: bool, missing_fields: set)
            
        Demonstrates:
        - Data structures: dictionary, tuple, set
        - Set operations for finding missing fields
        - Tuple return for multiple values
        """
        # Convert required_fields to set for efficient lookup
        required_set = set(required_fields)
        data_keys = set(data.keys())
        
        # Find missing fields using set difference
        missing = required_set - data_keys
        
        is_valid = len(missing) == 0
        return (is_valid, missing)
