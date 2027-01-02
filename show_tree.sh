#!/bin/bash

# Function to display the project structure
function show_project_structure() {
    # Use 'find' to list files and directories excluding 'venv', '.git', and '__pycache__'
    find . -path ./venv -prune -o -path ./.git -prune -o -path ./__pycache__ -prune -o -name '__pycache__' -prune -o -print | sed -e 's;[^/]*/;|____;g;s;____|; |;g'
}

# Call the function
show_project_structure
