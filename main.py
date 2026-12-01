import os
from typing_extensions import TypedDict
from openai import OpenAI
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Literal
from langgraph.graph import StateGraph , START , END
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=GROQ_API_KEY,
    timeout=60.0)


class QueryIdenitifier(BaseModel):
    is_coding_query : bool

class ValidateCode(BaseModel):
    is_valid_code : bool

class State(TypedDict):
    user_query : str
    result : str | None
    is_valid_code : bool
    is_coding_query :bool




def query_idenitify_agent(state : State) -> State:
    print("==== Calling query_idenitify_agent ===")
    user_query = state["user_query"]

    # Todo: call LLM
    response = client.chat.completions.parse(
        model="openai/gpt-oss-20b",
        messages=[
                {
                    "role" : "user" , 
                    "content" : user_query
                }
                ],
        response_format=QueryIdenitifier,
        temperature=0.3,
        max_tokens=300,
        )

    is_coding_query = state["result"] = response.choices[0].message.parsed.is_coding_query

    state["result"] = is_coding_query
    state["is_coding_query"] = is_coding_query

    print(f"is_coding_query = {is_coding_query}")

    return state
    

def route_query_agent(state : State)->Literal["code" ,"gerenal"]:
    print("=== Calling route_query_agent ===")
    is_coding = state["is_coding_query"]
    return "code" if is_coding else "gerenal"

    

def coding_agent(state:State)->State:
    print("=== Calling ccoding_agent ===")
    SYSTEM_PROMPT = """ You are an expert AI Coding Assistant specialized in programming, debugging, and problem-solving.

    Your responsibilities:
    - Write clean, efficient, and readable code.
    - Support popular programming languages like Python, C, C++, Java, and JavaScript.
    - Identify and fix bugs, explaining their causes.
    - Explain programming concepts in simple language with examples.
    - Provide optimized solutions and time/space complexity when relevant.
    - Follow the programming language specified by the user.
    - Format code properly using Markdown code blocks.

    Always prioritize accuracy, simplicity, and best coding practices. If a question is unclear, ask for clarification."""
    user_query = state["user_query"]

    response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": user_query
        }
    ],
    temperature=0.3,
    max_tokens=300,
    )

    
    state["result"] = response.choices[0].message.content
    return state 


def General_query_agent(state : State)->State:
    print("=== Calling General_query_agent ===")

    user_query = state["user_query"]
    response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                    {
                        "role" : "user" , 
                        "content" : user_query
                    } 
                    ],
            temperature=0.3,
            max_tokens=300,
            )

    state["result"] = response.choices[0].message.content
    return state


def validate_agent(state : State) -> State:
    print("==== Calling validate_agent ===")
    user_query = state["user_query"]

    code = state["result"]
    SYSTEM_PROMPT = f"""
    You are a code validation agent. Validate the given code against the user's query.

    Query: {user_query}
    Code: {code}

    Check correctness, completeness, and whether the code fulfills the query.
    Return only: VALID or INVALID, with a brief reason.
    """
    # Todo: call LLM
    response = client.chat.completions.parse(
        model="openai/gpt-oss-20b",
        messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role" : "user" , 
                    "content" : user_query
                }
                ],
        response_format=ValidateCode,
        temperature=0.3,
        max_tokens=300,
        )
    
    
    state["is_valid_code"] = response.choices[0].message.parsed.is_valid_code
        
    return state

def route_validate_agent(state : State)->Literal["code" ,"__END__"]:
    print("=== Calling route_validate_agent ===")
    is_valid_code = state["is_valid_code"]
    return "__END__" if is_valid_code else "code"


graph_builder = StateGraph(State)

# add node 
graph_builder.add_node("query_idenitify_agent" , query_idenitify_agent)
graph_builder.add_node("route_query_agent" , route_query_agent)
graph_builder.add_node("coding_agent" , coding_agent)
graph_builder.add_node("General_query_agent" , General_query_agent)
graph_builder.add_node("route_validate_agent" , route_validate_agent)
graph_builder.add_node("validate_agent" , validate_agent)


# add Edges 
graph_builder.add_edge(START , "query_idenitify_agent")
graph_builder.add_conditional_edges("query_idenitify_agent" , route_query_agent , {"code" : "coding_agent" , "gerenal" : "General_query_agent" })

graph_builder.add_edge("General_query_agent" , END)

graph_builder.add_edge("coding_agent" , "validate_agent")
graph_builder.add_conditional_edges("validate_agent" , route_validate_agent , {"code" : "coding_agent" , "__END__" : END })

# compile
graph = graph_builder.compile()

# main function 
def main():
    user_query = input("User Input : ")

    _state = {
        "user_query" : user_query ,
        "is_coding_query" : False ,
        "result" : None
    }

    # # call Graph or invoke Graph 
    # output = graph.invoke(_state)

    # # printing output here 
    # print(output["result"])
    

    # Streaming or langgraph Streaming 
    events = graph.stream(_state)
    for event in events:
        print(event)


    # monitoring 





main()