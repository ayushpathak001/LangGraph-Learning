import os
from typing import Annotated, TypedDict
from openai import OpenAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from dotenv import load_dotenv


load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=GROQ_API_KEY,
    timeout=60.0
)


class State(TypedDict):
    user_query : set
    result : str | None


def chat_agent(state : State) -> State:
    user_query = state["user_query"]

    # calling LLM 
    response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role" : "user" , 
                    "content" : user_query
                }
            ],
            temperature=0.3,
            max_tokens=300
        )


   
    state["result"] = response.choices[0].message.content

    return state



graph_builder = StateGraph(State) #this is a graph builder 

# add node 
graph_builder.add_node("chat_agent" , chat_agent)


# add edges 
graph_builder.add_edge(START , "chat_agent")

# compile
graph = graph_builder.compile()


# a main function that give us user query (it will as input )

def main():
    user_query = input("User Input : ")

    _state = {
        "user_query" : user_query ,
        "result" : None
    }

    # call Graph or invoke Graph 
    output = graph.invoke(_state)

    # printing output here 
    print(output["result"])
    print(output)


main()