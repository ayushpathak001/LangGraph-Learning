from typing import Annotated
from typing_extensions import TypedDict
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import os

from langgraph.graph import add_messages, StateGraph, START, END

load_dotenv()

class State(TypedDict):
    messages: Annotated[list, add_messages]

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from your .env file")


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


# add node 
graph_builder.add_node("chatbot_agent" , chatbot_agent)

# add Edges 
graph_builder.add_edge(START , "chatbot_agent")
graph_builder.add_edge("chatbot_agent" , END)


# compile the graph
graph = graph_builder.compile()

def main():
    user_query = input("Enter User Query Here : ")
    _state = {
        "messages": [
            {"role": "user", "content": user_query}
            ]
        }
    
    output = graph.stream(_state , stream_mode="values")
    for event in output:
        event["messages"][-1].pretty_print()

    # # Prints just the AI's reply instead of the raw dictionary
    # print(f"Output is: {output}")
    # print(f"Output is: {output['messages'][-1].content}")


# caling main function 
main()
