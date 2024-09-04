console.log("App started successfully.");

// Example of error handling
try {
    // Your code here
    console.log("Running the main logic.");
} catch (error) {
    console.error("An error occurred: ", error);
    // Optionally, report the error to a backend logging service
}

// Event listener for any unhandled promise rejections
window.addEventListener('unhandledrejection', function(event) {
    console.error("Unhandled rejection: ", event.reason);
    // Optionally, report the error to a backend logging service
});