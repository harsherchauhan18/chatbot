import sqlite3  # added
from langgraph.graph import StateGraph,START,END
from dotenv import load_dotenv
from typing import TypedDict,Annotated
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver  # added
import os
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage

load_dotenv()

google_api_key = os.getenv("GOOGLE_API_KEY")
model = ChatGoogleGenerativeAI(model="models/gemini-2.0-flash", google_api_key=google_api_key)


class ChatState(TypedDict):
  messages: Annotated[list[BaseMessage],add_messages]

def chat_node(state: ChatState):
  # take user query from state
  prompt = state['messages']
  # send to llm
  response = model.invoke(prompt)
  # response store state
  return {'messages':[response]}

conn = sqlite3.connect(database='chatbot.db',check_same_thread=False) 

# checkpointer 
checkpointer = SqliteSaver(conn=conn) # the checkpointer is what makes your chatbot “remember” all conversations permanently

graph = StateGraph(ChatState)

# add nodes
graph.add_node('chat_node',chat_node)
graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

chatbot = graph.compile(checkpointer=checkpointer)

# checkpointer.list(None) -> gives the data of all the checkpoints threads 
def retrieve_all_threads():
  all_threads = set()
  for checkpoint in checkpointer.list(None): 
    all_threads.add(checkpoint.config['configurable']['thread_id'])

  return list(all_threads)

# test 

CONFIG = {'configurable':{"thread_id":'thread-1'}} 
# every thread is storing individual chat data
response = chatbot.invoke(
  {'messages':[HumanMessage(content='hi im harshvardhan')]},
  config=CONFIG,
)

print(response)