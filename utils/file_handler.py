"""
File Handler Utility - Demonstrates File Handling from Syllabus

Syllabus Concepts Covered:
- Working with files (open, read, write, close)
- Reading data from files (read(), readline(), readlines())
- Writing/appending to files (write(), writelines())
- File modes: 'r', 'w', 'a', 'rb', 'wb'
- Context managers (with statement)
- Exception handling for file operations
"""

import os
import json
import csv
from datetime import datetime


class FileHandler:
    """
    Utility class for file operations with proper error handling.
    
    Demonstrates:
    - File handling with context managers (with open())
    - Different file modes
    - Exception handling for file operations
    - Functions with parameters and return values
    """
    
    @staticmethod
    def read_text_file(file_path):
        """
        Read entire text file content.
        
        Args:
            file_path (str): Path to the file
            
        Returns:
            str: File content or None if error
            
        Demonstrates:
        - File reading with 'r' mode
        - Context manager (with statement)
        - Exception handling
        """
        try:
            # Using context manager - file automatically closes
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            return content
        except FileNotFoundError:
            print(f"Error: File not found - {file_path}")
            return None
        except PermissionError:
            print(f"Error: Permission denied - {file_path}")
            return None
        except Exception as e:
            print(f"Error reading file: {e}")
            return None
    
    @staticmethod
    def read_text_file_lines(file_path):
        """
        Read text file line by line.
        
        Args:
            file_path (str): Path to the file
            
        Returns:
            list: List of lines or empty list if error
            
        Demonstrates:
        - readlines() method
        - List return type
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                lines = file.readlines()
            # Remove newline characters
            return [line.strip() for line in lines]
        except Exception as e:
            print(f"Error reading file lines: {e}")
            return []
    
    @staticmethod
    def write_text_file(file_path, content, mode='w'):
        """
        Write content to text file.
        
        Args:
            file_path (str): Path to the file
            content (str): Content to write
            mode (str): File mode - 'w' for write, 'a' for append
            
        Returns:
            bool: True if successful, False otherwise
            
        Demonstrates:
        - File writing with 'w' and 'a' modes
        - Default parameter values
        - Boolean return type
        """
        try:
            # Ensure directory exists
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            # Write to file
            with open(file_path, mode, encoding='utf-8') as file:
                file.write(content)
            return True
        except Exception as e:
            print(f"Error writing to file: {e}")
            return False
    
    @staticmethod
    def append_to_file(file_path, content):
        """
        Append content to existing file.
        
        Args:
            file_path (str): Path to the file
            content (str): Content to append
            
        Returns:
            bool: True if successful, False otherwise
            
        Demonstrates:
        - Append mode ('a')
        - Calling another method with specific parameters
        """
        # Add newline before appending
        if not content.endswith('\n'):
            content += '\n'
        return FileHandler.write_text_file(file_path, content, mode='a')
    
    @staticmethod
    def read_json_file(file_path):
        """
        Read and parse JSON file.
        
        Args:
            file_path (str): Path to JSON file
            
        Returns:
            dict or list: Parsed JSON data or None if error
            
        Demonstrates:
        - Reading JSON files
        - Dictionary/List return types
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
            return data
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON format - {e}")
            return None
        except Exception as e:
            print(f"Error reading JSON file: {e}")
            return None
    
    @staticmethod
    def write_json_file(file_path, data, indent=2):
        """
        Write data to JSON file.
        
        Args:
            file_path (str): Path to JSON file
            data (dict or list): Data to write
            indent (int): JSON indentation level
            
        Returns:
            bool: True if successful, False otherwise
            
        Demonstrates:
        - Writing JSON files
        - Default parameters
        """
        try:
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            with open(file_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=indent)
            return True
        except Exception as e:
            print(f"Error writing JSON file: {e}")
            return False
    
    @staticmethod
    def read_csv_file(file_path):
        """
        Read CSV file and return as list of dictionaries.
        
        Args:
            file_path (str): Path to CSV file
            
        Returns:
            list: List of dictionaries (each row as dict) or empty list
            
        Demonstrates:
        - Reading CSV files
        - List of dictionaries data structure
        """
        try:
            rows = []
            with open(file_path, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                for row in csv_reader:
                    rows.append(dict(row))
            return rows
        except Exception as e:
            print(f"Error reading CSV file: {e}")
            return []
    
    @staticmethod
    def write_csv_file(file_path, data, fieldnames):
        """
        Write data to CSV file.
        
        Args:
            file_path (str): Path to CSV file
            data (list): List of dictionaries to write
            fieldnames (list): List of field names for CSV header
            
        Returns:
            bool: True if successful, False otherwise
            
        Demonstrates:
        - Writing CSV files
        - List of dictionaries
        """
        try:
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            with open(file_path, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            return True
        except Exception as e:
            print(f"Error writing CSV file: {e}")
            return False
    
    @staticmethod
    def read_binary_file(file_path):
        """
        Read binary file (e.g., images, PDFs).
        
        Args:
            file_path (str): Path to binary file
            
        Returns:
            bytes: File content as bytes or None
            
        Demonstrates:
        - Binary file reading with 'rb' mode
        """
        try:
            with open(file_path, 'rb') as file:
                content = file.read()
            return content
        except Exception as e:
            print(f"Error reading binary file: {e}")
            return None
    
    @staticmethod
    def write_binary_file(file_path, data):
        """
        Write binary data to file.
        
        Args:
            file_path (str): Path to binary file
            data (bytes): Binary data to write
            
        Returns:
            bool: True if successful, False otherwise
            
        Demonstrates:
        - Binary file writing with 'wb' mode
        """
        try:
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            with open(file_path, 'wb') as file:
                file.write(data)
            return True
        except Exception as e:
            print(f"Error writing binary file: {e}")
            return False
    
    @staticmethod
    def file_exists(file_path):
        """
        Check if file exists.
        
        Args:
            file_path (str): Path to check
            
        Returns:
            bool: True if file exists, False otherwise
            
        Demonstrates:
        - Conditional execution
        - Boolean return
        """
        return os.path.exists(file_path) and os.path.isfile(file_path)
    
    @staticmethod
    def create_log_entry(log_file, message, level="INFO"):
        """
        Append log entry to log file with timestamp.
        
        Args:
            log_file (str): Path to log file
            message (str): Log message
            level (str): Log level (INFO, WARNING, ERROR)
            
        Returns:
            bool: True if successful, False otherwise
            
        Demonstrates:
        - Practical file append operation
        - String formatting
        - datetime usage
        """
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] [{level}] {message}\n"
        return FileHandler.append_to_file(log_file, log_entry)
