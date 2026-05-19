# Architecture Documentation

## System Overview

The Advanced Agent System is a minimal, production-ready WebSocket server designed for mobile deployment (Termux) with zero external cloud dependencies.

## Core Components

**AgentMemory**: Manages SQLite persistence using WAL mode for concurrent access. Logs every interaction with timestamp, request body, response body, action type, and execution latency in milliseconds.

**AdvancedAgentCore**: Central message processor that parses incoming JSON, routes to appropriate action handlers via action_map, measures latency, and persists interaction records.

**websocket_handler**: Manages individual client connections with lifecycle logging and disconnection event handling.

## Data Schema

The interactions table stores:
- id: Autoincrement primary key
- timestamp: Unix timestamp (seconds since epoch)
- user_input: Raw JSON request string
- agent_response: JSON response serialized to text
- action_type: String identifier of executed action
- duration_ms: Milliseconds elapsed during processing

## Extensibility

Adding new actions requires only modifying the action_map dictionary:

```python
action_map = {
    "your_action": lambda: {"status": "success", "data": result}
}

mkdir -p ~/advanced_agent_repo/.github/workflows
cat > ~/advanced_agent_repo/.github/workflows/python-test.yml << 'EOF'
name: Python Validation

on:
  push:
    branches: [ master, main ]
  pull_request:
    branches: [ master, main ]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ['3.10', '3.11', '3.12', '3.13']
    
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    - name: Validate Python syntax
      run: |
        python -m py_compile main.py test_client.py config.py
