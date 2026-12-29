from typing import Literal, TypedDict
from langgraph.graph import StateGraph , START, END
from openai import OpenAI
from dotenv import load_dotenv
import os
load_dotenv()



api_key = os.getenv("GROQ_API_KEY") 

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from your .env file") 

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=api_key
)

class State(TypedDict):
    user_query : str
    email_content : str | None
    is_approved : bool 
    result : str | None


system_prompt = """You are an email generator. You will be given a user query and you need to generate an email content based on the user query. The email content should be concise and to the point. The email content should be in the form of a professional email. The email content should be in the form of a professional email. The email content should be in the form of a professional email. The email content should be in the form of a professional email. The email content should be in the form of a professional email. The email content should be in the form of a professional email. The email content should be in the form of a professional email. The email content should be in the form of a professional email. The email content should be in the form of a professional email."""

def email_generator(state : State) -> State :
    # get user query from state
    # call LLM to generate email content based on user query
    # update email content in state
    # return state
    user_query = state["user_query"]
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role" : "system" , 
                "content" : system_prompt
            }, 
            {
                "role" : "user" , 
                "content" : user_query}
        ],
        temperature=0.3,
        max_tokens=300
    )

    return {**state, "email_content": response.choices[0].message.content}


def human_approval(state : State) -> State:
    # print email content to user and ask for approval
    print(f"Please review the generated email content below: \n\n{state['email_content']} \n\nDo you approve this email content? (yes/no)")


    user_choice = input("Your choice...: ").strip().lower()
    if user_choice == "yes":
        state["is_approved"] = True
    else:
        state["result"] = "Email not sent. User did not approve the email content."
        state["is_approved"] = False

    return state

def route_tool(state : State) -> Literal["send_email", "email_generator"]:
    is_approved = state["is_approved"]
    if is_approved:
        return "send_email"

    return "__END__"  # End the graph if not approved


def send_email(state : State) -> State:
    to_mail = input("Enter the recipient's email address: ")

    state["result"] = f"Email sent to {to_mail} with content: {state['email_content']}"
    return state


graph_builder = StateGraph(State) #this is a graph builder


# add Nodes
graph_builder.add_node("email_generator" , email_generator) 
graph_builder.add_node("human_approval" , human_approval)
graph_builder.add_node("route_tool" , route_tool)
graph_builder.add_node("send_email" , send_email)


# add Edges
graph_builder.add_edge(START , "email_generator")
graph_builder.add_edge("email_generator" , "human_approval")



graph_builder.add_conditional_edges("human_approval" , route_tool , {
    "send_email" : "send_email", "__END__" : END})
graph_builder.add_edge("send_email" , END)


graph = graph_builder.compile()

def main():
    user_query = input("User Input : ")

    _state = {
        "user_query" : user_query ,
        "email_content" : None,
        "is_approved" : False,
        "result" : None
    }

    # call Graph or invoke Graph 
    output = graph.invoke(_state)

    # printing output here 
    print(output["result"])


main()

