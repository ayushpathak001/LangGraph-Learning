import json
from typing import TypedDict
from langgraph.types import Command
from langchain_protocol import Annotated
from langgraph.graph import StateGraph , START , END, add_messages
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
import os
from langgraph.checkpoint.mongodb import MongoDBSaver
from langgraph.types import interrupt
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode , tools_condition
from langchain_core.messages import HumanMessage

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("GROQ_API_KEY is missing from your .env file")

class State(TypedDict):
    messages : Annotated[list, add_messages]

@tool
def human_assistant(query : str) -> str:
    """
    Receives a query from the LLM and prompts the human user for input. The human user's response is then returned to the LLM.
    """
    # interrupt the flow of the graph and ask for human input
    human_response = interrupt({"query" : query})

    return human_response["data"]
tool_list = [human_assistant]

# Initialize your LLM here
llm = init_chat_model( 
    model_provider="openai",
    model="openai/gpt-oss-20b",
    base_url="https://api.groq.com/openai/v1",
    api_key=api_key
) 

# bind the LLM to a function that takes in the state and returns the state
lll_with_tools = llm.bind_tools(tool_list)

def amazon_chatbot(state : State) -> State:
    # Call LLM to generate a response based on the user's query
    response = lll_with_tools.invoke(state["messages"])

    return {"messages": [response]}  # Fixed key name


graph_builder = StateGraph(State)
tool_node = ToolNode(tools=tool_list)

# add nodes and edges to the graph
# nodes
graph_builder.add_node("amazon_chatbot", amazon_chatbot)
graph_builder.add_node("tools", tool_node)

# Edges 
graph_builder.add_edge(START, "amazon_chatbot")
graph_builder.add_conditional_edges("amazon_chatbot", tools_condition)
graph_builder.add_edge("tools", "amazon_chatbot")   

# checkpointing
def compile_for_checkpointing(checkpointing):
    return graph_builder.compile(checkpointer=checkpointing)

SYSTEM_PROMPT =  """
    You are an AI Support Assistant working at Amazon. Your primary job is to help customers with their queries related to orders, deliveries, returns, transactions, and account issues.
    - If the user’s query is straightforward and can be answered from your knowledge base (e.g., delivery dates, order status, refund timelines), you should respond directly. You can share some rendom data
    - If the user’s query is complex, unresolved, or requires human validation (e.g., delivery delays, payment disputes, special cases), you must escalate the query to "human_assistance" where a human support executive will take over.

    Always be polite, concise, and professional.

    **Examples**
    Example 1: Simple Query
    User: Where is my product?
    Assistant: Your order is in transit and will be delivered by Tuesday, Sept 17th within the defined delivery window.

    Example 2: Escalation Needed
    User: I have not received my product yet. It has already exceeded the delivery date.
    Assistant: I’m sorry to hear that. Let me connect you to our human support executive for further assistance.

    Example 3: Refund Timeline
    User: When will I get my refund?
    Assistant: Your refund has been processed. It should reflect in your bank account within 3–5 business days.

    Example 4: Complex Issue → Escalation
    User: I was charged twice for the same product, can you fix this?
    Assistant: That sounds unusual. I’m escalating this to a human support executive who can check your transaction details and resolve it.

    Example 5: Account Query
    User: I want to update my email address linked with my account.
    Assistant: Sure! You can update your email address by going to Your Account → Login & Security → Edit Email. If you face issues, I’ll connect you with a support executive.
"""
# main function to run the graph
def main():
    MONGODB_URI = "mongodb://admin:admin@localhost:27017"
    config = {
            "configurable": {
                "thread_id": "1"
            }
        }

    with MongoDBSaver.from_conn_string(MONGODB_URI) as checkpointer:
        graph = compile_for_checkpointing(checkpointer)
        while True: 
            user_query = input("Enter User Query Here : ")

            if user_query.lower() == "exit":
                print("Exiting the chatbot...")
                break

            _state = {
                "messages" : [
                    {"role" : "system" , "content" : SYSTEM_PROMPT},
                    {"role" : "user" , "content" : user_query}
                ]
            }

            graph_output = graph.stream(_state , config , stream_mode="values")
            for event in graph_output:
                event["messages"][-1].pretty_print()
            # print(f"Output is: {graph_output}")


main()


def human_support():
    MONGODB_URI = "mongodb://admin:admin@localhost:27017"
    config = {
            "configurable": {
                "thread_id": "1"
            }
        }
    
    with MongoDBSaver.from_conn_string(MONGODB_URI) as checkpointer:
        graph = compile_for_checkpointing(checkpointer)

        graph_state = graph.get_state(config)
        

        graph_state = graph.get_state(config)
        messages = graph_state.values.get("messages", [])

        last_user_msg = next(
            (m.content for m in reversed(messages) if isinstance(m, HumanMessage)),
            None,
        )
        print(f"user last message is: {last_user_msg}")

        answer = input("Human support answer : ")
        human_command = Command(resume={'data': answer})
        events = graph.stream(human_command, config , stream_mode="values")
        for event in events:
            event["messages"][-1].pretty_print()
        



# human_support()