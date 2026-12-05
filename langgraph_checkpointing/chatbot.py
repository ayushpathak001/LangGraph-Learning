from typing_extensions import TypedDict
from typing import Annotated
from langgraph.graph import add_messages, StateGraph, START, END
from langgraph.checkpoint.mongodb import MongoDBSaver  
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import os

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from your .env file")

class State(TypedDict):
    messages: Annotated[list, add_messages]

llm = init_chat_model(
    model_provider="openai",
    model="openai/gpt-oss-20b",
    base_url="https://api.groq.com/openai/v1",
    api_key=GROQ_API_KEY
)

def chatbot_agent(state: State):
    result = llm.invoke(state["messages"])
    return {"messages": [result]}  # Fixed key name

graph_builder = StateGraph(State)
graph_builder.add_node("chatbot_agent", chatbot_agent)
graph_builder.add_edge(START, "chatbot_agent")
graph_builder.add_edge("chatbot_agent", END)


# compiling
# graph = graph_builder.compile()
def compile_for_checkpointing(checkpointing):
    return graph_builder.compile(checkpointer=checkpointing)

def main():
    MONGODB_URI= "mongodb://admin:admin@localhost:27017"
    config = {
        "configurable": {
            "thread_id": "12"
        }
    }
    with MongoDBSaver.from_conn_string(MONGODB_URI) as checkpointer:
        graph = compile_for_checkpointing(checkpointer)

        user_query = input("Enter User Query Here : ")
        _state = {
            "messages": [
                {"role": "user", "content": user_query}
            ]
        }
        output = graph.invoke(_state , config)
        # Prints just the AI's reply instead of the raw dictionary
        print(f"Output is: {output}")
        print(f"Output is: {output['messages'][-1].content}")

if __name__ == "__main__":
    main()
