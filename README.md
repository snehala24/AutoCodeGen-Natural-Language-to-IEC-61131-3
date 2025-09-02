# AutoCodeGen: Natural Language to IEC 61131-3 Structured Text

A powerful RAG (Retrieval-Augmented Generation) pipeline that converts natural language descriptions into IEC 61131-3 compliant Structured Text (ST) code for PLC programming.

## Features

- **Natural Language Processing**: Convert plain English descriptions to Structured Text code
- **IEC 61131-3 Compliance**: Generate standards-compliant PLC code
- **Safety-First Logic**: Built-in safety checks and E-Stop interlock handling
- **Multiple LLM Support**: Integration with Groq and Grok APIs
- **Document Processing**: RAG pipeline for processing PLC documentation and examples
- **Validation**: IEC syntax and safety validation

## Quick Start

### Prerequisites

- Python 3.8+
- Virtual environment (recommended)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/snehala24/AutoCodeGen-Natural-Language-to-IEC-61131-3.git
cd AutoCodeGen-Natural-Language-to-IEC-61131-3
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_API_BASE=https://api.groq.com/openai/v1
```

### Run the Web App

1. Set environment (optional) and install deps as above.
2. Start the backend server:
```bash
python -m flask --app src run --host 0.0.0.0 --port 5000
```
3. Open `web/index.html` in your browser (double-click or via a local server).

Backend endpoints:
- `GET /health` → simple health check
- `POST /api/index` → builds the vector index from PDFs/YouTube/Web
- `POST /api/ask` with JSON `{ "query": "..." }` → returns retrieved chunks, validation summary, and generated code

### Usage

Generate Structured Text code from natural language:

```bash
python -m src.cli ask "Generate Structured Text code to turn on a motor if temperature > 100C, with E-Stop and fault interlocks."
```

Or use the web UI:
1) Call `POST /api/index` once to build the index.
2) Enter your prompt and submit; results will display retrieved chunks, validation, and code.

## Project Structure

```
src/
├── cli.py              # Command-line interface
├── config.py           # Configuration management
├── llm_integration.py  # LLM API integration
├── rag_pipeline.py     # RAG pipeline implementation
├── iec_validation.py   # IEC 61131-3 validation
└── __init__.py         # Flask app (backend)
```

## Configuration

The system supports multiple LLM providers:

- **Groq**: Fast, cost-effective LLM API

Configure your preferred provider in the `.env` file.

## Examples

### Input
"Generate Structured Text code to turn on a motor if temperature > 100C, with E-Stop and fault interlocks."

### Output
```st
PROGRAM MotorControl
VAR
    MotorRunning : BOOL     (* MotorRunning control signal *)
END_VAR

(* Main control logic - Safety First *)
    IF EStop OR Fault THEN
        MotorRunning := FALSE;
    ELSE
        IF Temperature > 100.0 THEN
            MotorRunning := TRUE;
        ELSE
            MotorRunning := FALSE;
        END_IF;
    END_IF;
END_PROGRAM
```




## Support

For questions and support, please open an issue on GitHub.

## Local Run (Windows quick steps)

1. Create venv and install:
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```
2. Start backend:
```powershell
$env:FLASK_APP = "src"
python -m flask run --host 127.0.0.1 --port 5000
```
3. Open the UI: double-click `web/index.html` and use the buttons. First click "Build Index", then "Generate ST Code".
