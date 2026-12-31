from langgraph.checkpoint.mongodb import MongoDBSaver
from util import (checkpoint_with_graph, mongo_uri, thread_id)
from langgraph.types import Command
import json
from langchain_core.messages import HumanMessage


def human_support():
    DB_URI = mongo_uri()
    config = thread_id()

    with MongoDBSaver.from_conn_string(DB_URI) as checkpointer:
        graph = checkpoint_with_graph(checkpointer)

        graph_state = graph.get_state(config)
        messages = graph_state.values.get("messages", [])
        user_question = [
                m.content for m in messages if isinstance(m, HumanMessage)
            ][-3:]  # last 3 user messages


        print("User's Query: ", user_question)
        answer = input("Human Support: ")
        human_command = Command(resume={"data": answer})
        events = graph.stream(human_command, config, stream_mode="values")
        for event in events:
                event['messages'][-1].pretty_print()


human_support()