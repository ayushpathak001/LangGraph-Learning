from typing import Annotated
import requests
from typing_extensions import TypedDict
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import os
from langchain.tools import tool
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph import add_messages, StateGraph, START, END

load_dotenv()


@tool
def get_weather(city: str) -> str:
    """Get current temperature of a city."""

    url = f"https://wttr.in/{city}?format=3"

    response = requests.get(url)

    if response.status_code == 200:
        return response.text

    return "Unable to fetch weather information."

@tool
def multiply(a: int, b: int) -> int:
    """Multiply two integers and return their product."""

    return a * b

# list of tools (here we store all tool that we created for our chatbot or agent)
tool_list = [get_weather , multiply]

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
llm_with_tool = llm.bind_tools(tools=tool_list)

def chatbot_agent(state: State):
    result = llm_with_tool.invoke(state["messages"])
    return {"messages": [result]}  # Fixed key name

graph_builder = StateGraph(State)
tool_node = ToolNode(tools=tool_list)

# add node 
graph_builder.add_node("chatbot_agent" , chatbot_agent)
graph_builder.add_node("tools" , tool_node)




# add Edges 
graph_builder.add_edge(START , "chatbot_agent")
graph_builder.add_conditional_edges("chatbot_agent" , tools_condition)

graph_builder.add_edge("tools" , "chatbot_agent")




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


