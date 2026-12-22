/**
 * Main JavaScript File - Demonstrates Core JavaScript Concepts from Syllabus
 * 
 * Syllabus Concepts Covered:
 * - DOM Manipulation: getElementById, querySelector, querySelectorAll
 * - Event Handling: addEventListener, click, submit, input events
 * - Local Storage: setItem, getItem for data persistence
 * - Session Storage: Session-based data storage
 * - Arrow Functions: ES6 syntax
 * - Template Literals: String interpolation
 */

// DOM Content Loaded Event
// Demonstrates: Event listener for DOMContentLoaded
document.addEventListener("DOMContentLoaded", function () {
    // Initialize features
    initAlertAutoDismiss();
    initIntroAnimation();
    initThemeToggle();
    initFormEnhancements();
});

/**
 * Auto-hide alerts after 5 seconds
 * 
 * Demonstrates:
 * - querySelectorAll for selecting multiple elements
 * - forEach loop for iteration
 * - setTimeout for delayed execution
 */
function initAlertAutoDismiss() {
    setTimeout(function () {
        let alerts = document.querySelectorAll('.alert');
        alerts.forEach(function (alert) {
            let bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
}

/**
 * Intro Animation Sequence
 * 
 * Demonstrates:
 * - getElementById for element selection
 * - Session Storage for state persistence
 * - Conditional execution (if-else)
 * - DOM style manipulation
 */
function initIntroAnimation() {
    const introOverlay = document.getElementById('intro-overlay');
    if (!introOverlay) return;

    const container = document.getElementById('intro-container');

    // CHECK: Has the user seen the full intro in this session?
    // Demonstrates: Session Storage getItem
    const hasSeenIntro = sessionStorage.getItem('worksEraIntroSeen');

    if (!hasSeenIntro) {
        // --- SCENARIO A: FIRST VISIT (Full Animation) ---

        // 1. Let it pulse for 2 seconds in center
        setTimeout(() => {
            // 2. Stop pulse, Move Left, Reveal Text
            container.classList.add('reveal-text');

            // 3. Wait for reading time, then fade out
            setTimeout(() => {
                introOverlay.classList.add('fade-out');

                // 4. Remove from DOM
                setTimeout(() => {
                    introOverlay.style.display = 'none';
                }, 1000);

                // MARK AS SEEN - Demonstrates: Session Storage setItem
                sessionStorage.setItem('worksEraIntroSeen', 'true');

            }, 2500); // Time to read "WorksEra"

        }, 2000); // Time for initial Center Pulse

    } else {
        // --- SCENARIO B: REFRESH (Pulse Only, Center) ---

        // Explicitly hide text to prevent layout shift
        const textElement = container.querySelector('.intro-text');
        if (textElement) textElement.style.display = 'none';

        // 1. Let it pulse for just 1.5 seconds (shorter)
        setTimeout(() => {
            // 2. Fade out IMMEDIATELY (No move, no text)
            introOverlay.classList.add('fade-out');

            // 3. Remove
            setTimeout(() => {
                introOverlay.style.display = 'none';
            }, 1000);
        }, 1500);
    }
}

/**
 * Theme Toggle Feature (Dark/Light Mode)
 * 
 * Demonstrates:
 * - Local Storage for persistent user preferences
 * - Event listeners for click events
 * - DOM manipulation: classList toggle
 */
function initThemeToggle() {
    // Check for saved theme preference
    // Demonstrates: Local Storage getItem
    const savedTheme = localStorage.getItem('theme') || 'light';
    document.body.classList.add(`theme-${savedTheme}`);

    // Create theme toggle button if it doesn't exist
    const themeToggle = document.getElementById('theme-toggle');
    if (themeToggle) {
        // Event listener for theme toggle
        themeToggle.addEventListener('click', function () {
            const currentTheme = localStorage.getItem('theme') || 'light';
            const newTheme = currentTheme === 'light' ? 'dark' : 'light';

            // Update DOM
            document.body.classList.remove(`theme-${currentTheme}`);
            document.body.classList.add(`theme-${newTheme}`);

            // Save to Local Storage
            // Demonstrates: Local Storage setItem
            localStorage.setItem('theme', newTheme);
        });
    }
}

/**
 * Form Enhancement Features
 * 
 * Demonstrates:
 * - querySelector for element selection
 * - Event listeners for input and change events
 * - DOM manipulation: innerHTML, value
 */
function initFormEnhancements() {
    // Auto-populate fields based on selection
    const departmentSelect = document.querySelector('select[name="department"]');
    if (departmentSelect) {
        departmentSelect.addEventListener('change', async function () {
            const department = this.value;

            // Fetch employees for selected department using API Service
            if (typeof APIService !== 'undefined') {
                try {
                    const employees = await APIService.getEmployeesByDepartment(department);
                    updateEmployeeDropdown(employees);
                } catch (error) {
                    console.error('Error loading employees:', error);
                }
            }
        });
    }

    // Task complexity change - suggest employee
    const complexitySelect = document.querySelector('select[name="complexity"]');
    if (complexitySelect && departmentSelect) {
        complexitySelect.addEventListener('change', async function () {
            const complexity = this.value;
            const department = departmentSelect.value;

            if (department && complexity && typeof APIService !== 'undefined') {
                try {
                    const suggestion = await APIService.suggestEmployee(department, complexity);
                    showEmployeeSuggestion(suggestion);
                } catch (error) {
                    console.log('No suggestion available');
                }
            }
        });
    }
}

/**
 * Update employee dropdown with fetched data
 * 
 * @param {Array} employees - Array of employee objects
 * 
 * Demonstrates:
 * - DOM manipulation: innerHTML
 * - Array methods: map, join
 * - Template literals for HTML generation
 */
function updateEmployeeDropdown(employees) {
    const employeeSelect = document.querySelector('select[name="assigned_to_id"]');
    if (!employeeSelect) return;

    // Clear existing options except first
    employeeSelect.innerHTML = '<option value="">Select Employee</option>';

    // Add new options
    employees.forEach(emp => {
        const option = document.createElement('option');
        option.value = emp.id;
        option.textContent = `${emp.full_name} - ${emp.designation}`;
        employeeSelect.appendChild(option);
    });
}

/**
 * Show employee suggestion
 * 
 * @param {Object} suggestion - Suggested employee data
 * 
 * Demonstrates:
 * - DOM manipulation: createElement, appendChild
 * - Template literals
 * - Object property access
 */
function showEmployeeSuggestion(suggestion) {
    const suggestionDiv = document.getElementById('employee-suggestion');
    if (!suggestionDiv) return;

    suggestionDiv.innerHTML = `
        <div class="alert alert-info">
            <strong>Suggested:</strong> ${suggestion.full_name} 
            (Score: ${suggestion.score}, Load: ${suggestion.load})
        </div>
    `;
}
