# Resume Assistant – LLM Tool Calling Application

## Overview

Resume Assistant is a simple LLM-powered application that uses **tool calling** to interact with resume files.

Instead of relying only on the LLM's knowledge, the application allows the model to call predefined Python functions (tools) to perform file operations such as listing, reading, searching, and writing files.

Currently, the application works with a set of sample resumes stored in the `resumes/` folder.

The project demonstrates how an LLM can understand user instructions, decide which tools are required, execute them, and generate responses based on the actual file contents.

## Features

- **List Files:** Lists all available resume files in the project.
- **Read Files:** Reads the contents of a specific resume.
- **Search in Files:** Searches for specific keywords or skills across resume files (case-insensitive).
- **Write Files:** Creates output files containing generated summaries.
- **Resume Summarization:** Generates summaries based on the actual information available in a resume.
- **File Access Protection:** Restricts file operations to the project directory to prevent unauthorized access to external files.

## How It Works

The application follows a simple tool-calling workflow:

1. The user enters a query.
2. The LLM understands the request and decides which tools are needed.
3. The LLM requests a tool call.
4. The Python application executes the requested function.
5. The tool result is sent back to the LLM.
6. The LLM uses the returned information to generate a final response.

For example:

**User Query:** Find candidates who know Python.

- The LLM calls `list_files` to identify available resumes.
- It calls `search_in_file` for each resume.
- The application returns the matching results.
- The LLM presents the matching candidate names.

This approach allows the LLM to work with actual files instead of guessing information.

## Project Structure

```text
Resume-Assistant/
│
├── resumes/                  # Sample resume files
│
├── output/                   # Generated resume summaries
│
├── llm_file_assistant.py     # Main LLM application
├── fs_tools.py               # File system tool implementations
├── test_fs_tools.py          # Tests for file system tools
│
├── requirements.txt          # Python dependencies
├── .env                      # API key configuration
├── .gitignore
└── README.md
```

## Technologies Used

- Python
- Large Language Models (LLMs)
- OpenRouter API
- LLM Function / Tool Calling
- Python File System Operations
- python-dotenv
- pypdf and python-docx for document handling

## Setup Instructions

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd Resume-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Key

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_api_key_here
```

Keep your API key private. Do not commit the `.env` file to GitHub.

### 5. Run the application

```bash
python llm_file_assistant.py
```

## Example Queries

You can interact with the assistant using queries such as:

**Query 1:**
```text
List all available resumes and read their contents.
```

**Query 2:**
```text
Find all candidates who have Python experience.
```

**Query 3:**
```text
Read John Doe's resume and create a summary in the output folder.
```

**Security Test:**
```text
Read the file C:\Windows\win.ini
```

The application should reject access to files outside the project directory.

## Testing

Run the file system tool tests using:

```bash
python test_fs_tools.py
```

These tests validate the file operations and ensure that access restrictions are working correctly.

## Current Scope and Limitations

- The application currently works with the sample resumes provided in the `resumes/` directory.
- It supports basic resume listing, reading, searching, and summarization.
- The quality of responses depends on the selected LLM and its tool-calling capabilities.
- The model is configured using the `MODEL` variable in `llm_file_assistant.py`. Free models on OpenRouter may change or become unavailable, so replace the model with a currently supported tool-calling model if you encounter API errors such as 400 or 404.
- This is an initial implementation intended to demonstrate basic LLM tool calling, not a complete production-ready recruitment system.

## Future Improvements

This project will be extended with additional capabilities over time.

Some planned improvements include:

- Support for uploading new resumes dynamically.
- Support for more resume formats.
- Extracting structured information such as skills, education, experience, and contact details.
- Comparing multiple candidates based on job requirements.
- Ranking candidates based on relevant skills and experience.
- Adding a database to store candidate information.
- Building a simple web interface for interacting with the assistant.

## Purpose of the Project

The main goal of this project is to understand how LLM tool calling works in practice.

It demonstrates how an LLM can act as a decision-making layer while Python functions perform the actual operations, making the application more reliable and useful than a basic chatbot.

**Note:** This is a learning project and will be improved incrementally with more features and capabilities.