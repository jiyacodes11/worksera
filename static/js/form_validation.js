/**
 * Form Validation Module - Demonstrates Form Validation from Syllabus
 * 
 * Syllabus Concepts Covered:
 * - Form Validation: Required fields, email validation, form processing
 * - Event Handling: Form submit events, input validation events
 * - DOM Manipulation: getElementById, querySelector, innerHTML, style manipulation
 * - Regular Expressions: Email pattern validation
 */

class FormValidator {
    /**
     * Initialize form validator
     * 
     * @param {string} formId - Form element ID
     * 
     * Demonstrates:
     * - Constructor function
     * - DOM element selection with getElementById
     */
    constructor(formId) {
        this.form = document.getElementById(formId);
        if (!this.form) {
            console.error(`Form with ID '${formId}' not found`);
            return;
        }
        this.setupValidation();
    }

    /**
     * Setup form validation event listeners
     * 
     * Demonstrates:
     * - Event listeners: submit, input, blur
     * - Arrow functions
     * - preventDefault() to stop form submission
     */
    setupValidation() {
        // Submit event listener
        this.form.addEventListener('submit', (event) => {
            if (!this.validateForm()) {
                event.preventDefault(); // Stop form submission
                this.showError('Please fix all errors before submitting');
            }
        });

        // Real-time validation on input
        const inputs = this.form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('blur', () => {
                this.validateField(input);
            });
        });
    }

    /**
     * Validate entire form
     * 
     * @returns {boolean} True if valid, false otherwise
     * 
     * Demonstrates:
     * - querySelectorAll for multiple elements
     * - Array methods: forEach
     * - Boolean return type
     */
    validateForm() {
        let isValid = true;
        const inputs = this.form.querySelectorAll('input[required], select[required], textarea[required]');

        inputs.forEach(input => {
            if (!this.validateField(input)) {
                isValid = false;
            }
        });

        return isValid;
    }

    /**
     * Validate individual field
     * 
     * @param {HTMLElement} field - Input field element
     * @returns {boolean} True if valid, false otherwise
     * 
     * Demonstrates:
     * - Conditional execution (if-else)
     * - DOM property access (value, type, required)
     * - Method calls for specific validations
     */
    validateField(field) {
        // Clear previous errors
        this.clearFieldError(field);

        // Check if field is required and empty
        if (field.hasAttribute('required') && !field.value.trim()) {
            this.showFieldError(field, 'This field is required');
            return false;
        }

        // Email validation
        if (field.type === 'email' && field.value) {
            if (!this.validateEmail(field.value)) {
                this.showFieldError(field, 'Please enter a valid email address');
                return false;
            }
        }

        // Number validation
        if (field.type === 'number' && field.value) {
            const min = field.getAttribute('min');
            const max = field.getAttribute('max');

            if (min && parseFloat(field.value) < parseFloat(min)) {
                this.showFieldError(field, `Value must be at least ${min}`);
                return false;
            }

            if (max && parseFloat(field.value) > parseFloat(max)) {
                this.showFieldError(field, `Value must be at most ${max}`);
                return false;
            }
        }

        // Date validation
        if (field.type === 'date' && field.value) {
            const selectedDate = new Date(field.value);
            const today = new Date();
            today.setHours(0, 0, 0, 0);

            if (field.hasAttribute('data-min-today') && selectedDate < today) {
                this.showFieldError(field, 'Date cannot be in the past');
                return false;
            }
        }

        return true;
    }

    /**
     * Validate email format using regex
     * 
     * @param {string} email - Email address to validate
     * @returns {boolean} True if valid email format
     * 
     * Demonstrates:
     * - Regular expressions for pattern matching
     * - String methods: test()
     */
    validateEmail(email) {
        // Email regex pattern
        const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        return emailPattern.test(email);
    }

    /**
     * Show field-specific error message
     * 
     * @param {HTMLElement} field - Input field element
     * @param {string} message - Error message
     * 
     * Demonstrates:
     * - DOM manipulation: createElement, appendChild
     * - CSS class manipulation: classList.add
     * - Setting element properties: innerHTML, id
     */
    showFieldError(field, message) {
        // Add error class to field
        field.classList.add('is-invalid');

        // Create error message element
        const errorDiv = document.createElement('div');
        errorDiv.className = 'invalid-feedback';
        errorDiv.innerHTML = message;
        errorDiv.id = `${field.id}-error`;

        // Insert error message after field
        field.parentNode.insertBefore(errorDiv, field.nextSibling);
    }

    /**
     * Clear field error
     * 
     * @param {HTMLElement} field - Input field element
     * 
     * Demonstrates:
     * - DOM manipulation: querySelector, remove()
     * - CSS class manipulation: classList.remove
     */
    clearFieldError(field) {
        field.classList.remove('is-invalid');

        // Remove error message if exists
        const errorDiv = document.getElementById(`${field.id}-error`);
        if (errorDiv) {
            errorDiv.remove();
        }
    }

    /**
     * Show general form error
     * 
     * @param {string} message - Error message
     * 
     * Demonstrates:
     * - DOM manipulation: querySelector, innerHTML
     * - Template literals for HTML generation
     */
    showError(message) {
        const alertDiv = document.createElement('div');
        alertDiv.className = 'alert alert-danger alert-dismissible fade show';
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;

        // Insert at top of form
        this.form.insertBefore(alertDiv, this.form.firstChild);

        // Auto-hide after 5 seconds
        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }

    /**
     * Validate password strength
     * 
     * @param {string} password - Password to validate
     * @returns {Object} Validation result with strength and message
     * 
     * Demonstrates:
     * - Regular expressions for complex patterns
     * - Object return type
     * - Multiple conditions
     */
    static validatePassword(password) {
        const minLength = 8;
        const hasUpperCase = /[A-Z]/.test(password);
        const hasLowerCase = /[a-z]/.test(password);
        const hasNumbers = /\d/.test(password);
        const hasSpecialChar = /[!@#$%^&*(),.?":{}|<>]/.test(password);

        if (password.length < minLength) {
            return { valid: false, message: `Password must be at least ${minLength} characters` };
        }

        if (!hasUpperCase) {
            return { valid: false, message: 'Password must contain uppercase letters' };
        }

        if (!hasLowerCase) {
            return { valid: false, message: 'Password must contain lowercase letters' };
        }

        if (!hasNumbers) {
            return { valid: false, message: 'Password must contain numbers' };
        }

        if (!hasSpecialChar) {
            return { valid: false, message: 'Password must contain special characters' };
        }

        return { valid: true, message: 'Strong password' };
    }
}

/**
 * Utility function to validate phone number
 * 
 * @param {string} phone - Phone number to validate
 * @returns {boolean} True if valid phone format
 * 
 * Demonstrates:
 * - Standalone function
 * - Regular expression for phone validation
 */
function validatePhone(phone) {
    // Phone pattern: 10 digits
    const phonePattern = /^\d{10}$/;
    return phonePattern.test(phone.replace(/[\s-]/g, ''));
}

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { FormValidator, validatePhone };
}
