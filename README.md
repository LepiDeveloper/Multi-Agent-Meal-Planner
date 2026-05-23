# AI Recipes Project

This project uses a set of AI agents powered by the `recipes_with_prices.json` dataset. The agents collaborate to perform tasks, with their logic centralized in the `agents` folder, coordinated via the `core` scripts.  

## Overview

A multi-agent system that creates personalized meal plans by balancing nutrition, preferences, budget, and cooking time. Four specialized agents collaborate:

- **Nutritionist Agent** – Ensures balanced macros/micros and dietary requirements  
- **Budget Agent** – Optimizes for cost and ingredient overlap  
- **Recipe Curator Agent** – Selects or adapts recipes based on constraints  
- **Scheduler Agent** – Organizes meal prep timelines and shopping lists

## Requirements

Before running the project, ensure you have the following installed:

- Python 3.12+  
- Python dependencies from `requirements.txt`  
- [Ollama 3.1:8b](https://ollama.com/)  

Install dependencies with:

```bash
  pip install -r requirements.txt
  Make sure Ollama 3.1:8b is installed and configured correctly.
```
```
 Project Structure
graphql
Copy code
.
├── data/
│   ├── recipes_with_prices.json   # Primary dataset powering the agents
│   └── ...                        # Other related dataset files
├── agents/
│   ├── agent1.py                  # Individual agent logic
│   ├── agent2.py
│   ├── agent3.py
│   └── agent4.py
├── core/
│   ├── tasks.py                   # Defines workflow and agent collaboration
│   ├── run.py                     # Executes the workflow and generates output
│   └── llm.py                     # Ollama configuration
└── requirements.txt
```
data/ – All dataset files live here. The most important file is recipes_with_prices.json, which powers the agents.

agents/ – Contains all four agents and their logic.

core/ – Central scripts controlling the workflow:

tasks.py: Defines how agents interact and collaborate.

run.py: Main script to execute the project and generate output.

llm.py: Configures Ollama settings for the agents.

### Usage
Install requirements and Ollama 3.1:8b.

Ensure data/ contains the necessary dataset files.

Run the project:
python core/run.py
The agents will process the dataset and produce output according to the defined workflow.