# 🦜 LangGraph Learning

A hands-on learning repository for **LangGraph**, covering concepts from basics to advanced. This repository contains practical code implementations and experiments to understand AI agents, graph-based workflows, state management, conditional routing, tool calling, memory, and multi-agent systems.

Created for learning, practicing, and maintaining code examples for future revision.

## 🎯 Learning Objectives

- Understand LangGraph fundamentals and architecture.
- Learn graph-based workflows using nodes and edges.
- Explore state management and reducers.
- Build AI agents and implement conditional routing.
- Integrate LLMs and external tools.
- Understand memory and human-in-the-loop concepts.
- Develop multi-agent systems.
- Build practical AI-powered applications.

## 🛠️ Tech Stack

- **Language:** Python
- **Framework:** LangGraph
- **LLM Integration:** OpenAI-compatible APIs
- **Libraries:** LangChain, OpenAI, Python-dotenv
- **IDE:** Visual Studio Code


## Human-in-the-Loop (HITL) — Example 1: Email Generator & Approval

A simple LangGraph workflow that generates an email draft from user input and pauses for human review before proceeding to the send step.

### What I Learned Today
- **Human-in-the-Loop Flow:** How to insert a manual approval checkpoint (`yes`/`no`) between an LLM generation node and a final action node.
- **Groq with the OpenAI SDK:** How to route `openai.OpenAI` requests to Groq by setting `base_url="https://api.groq.com/openai/v1"` and loading `GROQ_API_KEY` from `.env`.
- **API Debugging Workflow:** Isolating authentication (`401`), model availability (`404`), and token budget (`finish_reason`) issues with a standalone test script before running the full graph.

### How It Works
1. Takes a natural-language prompt from the user describing the email to write.
2. Runs the `email_generator` node to draft the subject and body using Groq.
3. Displays the draft for human review and asks for approval (`yes`/`no`).
4. On `yes`, prompts for the recipient's email address and simulates sending the email.

### Setup & Run
```bash
# 1. Create a .env file with your Groq key
GROQ_API_KEY=gsk_your_api_key_here

# 2. Run the example
python Human_in_the_loop/example_1/main.py



## 📂 Repository Structure

```text
LangGraph-Learning/
│
├── .gitattributes
├── .gitignore
├── chatbot_graph.py
├── main.py
└── README.md
```

## ⚙️ Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/LangGraph-Learning.git
```

### 2. Navigate to the Project

```bash
cd LangGraph-Learning
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Environment (Windows)

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install langgraph langchain langchain-openai python-dotenv
```

### 6. Configure API Key

Create a `.env` file:

```env
OPENAI_API_KEY=your_api_key_here
```

### 7. Run the Application

```bash
python main.py
```

## 📚 Concepts & Implementations

This repository will gradually cover:

- LangGraph fundamentals
- Graph creation and execution
- Nodes and edges
- State management
- Conditional routing
- AI agents
- Query identification and classification
- Code generation and validation
- Tool calling
- Memory management
- Human-in-the-loop
- Multi-agent collaboration

## 🚀 Learning Progress

- [x] Initial LangGraph setup
- [x] Basic chatbot graph
- [x] Query identification agent
- [x] Query routing
- [x] General query agent
- [x] Code validation agent
- [x] Advanced state management
- [ ] Tool integration
- [ ] Memory implementation
- [x] Human-in-the-loop
- [ ] Multi-agent systems

## 🎯 Purpose

The main purpose of this repository is to learn LangGraph through hands-on implementation, experiment with AI agent architectures, and build a strong foundation for developing advanced Generative AI applications.

## 👨‍💻 Author

**Ayush Pathak**

Interested in Generative AI, AI Agents, RAG, LangChain, LangGraph, and Problem Solving.

---

⭐ If you find this repository useful, consider giving it a star!