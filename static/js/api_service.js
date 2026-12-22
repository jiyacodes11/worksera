/**
 * API Service Module - Demonstrates Async JavaScript from Syllabus
 * 
 * Syllabus Concepts Covered:
 * - Asynchronous JavaScript: Promises, async/await, .then(), .catch()
 * - Fetch API: Making HTTP requests to external APIs
 * - Error Handling: Try-catch blocks for async operations
 * - Arrow Functions: ES6 arrow function syntax
 * - Template Literals: String interpolation with backticks
 */

class APIService {
    /**
     * Base URL for API endpoints
     * Demonstrates: Class properties
     */
    static baseURL = '/admin/api';

    /**
     * Fetch employees by department using async/await
     * 
     * @param {string} department - Department name
     * @returns {Promise<Array>} Array of employee objects
     * 
     * Demonstrates:
     * - Async/await syntax
     * - Fetch API for HTTP requests
     * - Try-catch for error handling
     * - Template literals for URL construction
     */
    static async getEmployeesByDepartment(department) {
        try {
            // Fetch API call with async/await
            const response = await fetch(`${this.baseURL}/employees/${department}`);

            // Check if response is successful
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            // Parse JSON response
            const data = await response.json();
            return data;

        } catch (error) {
            console.error('Error fetching employees:', error);
            return [];
        }
    }

    /**
     * Fetch task templates by department using Promises (.then/.catch)
     * 
     * @param {string} department - Department name
     * @returns {Promise<Array>} Array of template objects
     * 
     * Demonstrates:
     * - Promise chaining with .then() and .catch()
     * - Alternative to async/await
     */
    static getTemplatesByDepartment(department) {
        return fetch(`${this.baseURL}/templates/${department}`)
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                return response.json();
            })
            .then(data => {
                console.log('Templates loaded:', data);
                return data;
            })
            .catch(error => {
                console.error('Error fetching templates:', error);
                return [];
            });
    }

    /**
     * Get employee suggestion based on workload algorithm
     * 
     * @param {string} department - Department name
     * @param {string} complexity - Task complexity (High/Medium/Low)
     * @returns {Promise<Object>} Suggested employee object
     * 
     * Demonstrates:
     * - Async/await with multiple parameters
     * - Error handling with specific error types
     */
    static async suggestEmployee(department, complexity) {
        try {
            const url = `${this.baseURL}/suggest-employee/${department}/${complexity}`;
            const response = await fetch(url);

            if (!response.ok) {
                if (response.status === 404) {
                    throw new Error('No suitable candidate found (All overloaded)');
                }
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const candidate = await response.json();
            return candidate;

        } catch (error) {
            console.error('Error suggesting employee:', error);
            throw error; // Re-throw to handle in calling function
        }
    }

    /**
     * Generic POST request helper
     * 
     * @param {string} endpoint - API endpoint
     * @param {Object} data - Data to send
     * @returns {Promise<Object>} Response data
     * 
     * Demonstrates:
     * - POST requests with Fetch API
     * - Sending JSON data
     * - Request headers configuration
     */
    static async post(endpoint, data) {
        try {
            const response = await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            return await response.json();

        } catch (error) {
            console.error('POST request error:', error);
            throw error;
        }
    }

    /**
     * Generic GET request helper
     * 
     * @param {string} endpoint - API endpoint
     * @returns {Promise<any>} Response data
     * 
     * Demonstrates:
     * - Reusable async function
     * - Generic error handling
     */
    static async get(endpoint) {
        try {
            const response = await fetch(endpoint);

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            return await response.json();

        } catch (error) {
            console.error('GET request error:', error);
            throw error;
        }
    }
}

// Export for use in other modules
// Demonstrates: ES6 module exports (if using modules)
if (typeof module !== 'undefined' && module.exports) {
    module.exports = APIService;
}
