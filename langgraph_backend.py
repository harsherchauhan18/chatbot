from langgraph.graph import StateGraph,START,END
from dotenv import load_dotenv
from typing import TypedDict,Annotated
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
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
  return {'messages':response}

checkpointer = MemorySaver()   # 

graph = StateGraph(ChatState)

# add nodes
graph.add_node('chat_node',chat_node)
graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

chatbot = graph.compile(checkpointer=checkpointer)

# CONFIG = {'configurable':{"thread_id":'thread_id'}}

# response = chatbot.invoke(
#   {'messages':[HumanMessage(content='Ji im harsh')]},
#   config=CONFIG
# )

# print(chatbot.get_state(config = CONFIG).values['messages'])

# for message_chunk, metadata in chatbot.stream(
#   {'messages':[HumanMessage(content='What is the recipe to make pasta')]},
#   config={'configurable':{'thread_id':'thread-1'}},
#   stream_mode='messages'
# ):
#    if message_chunk.content:
#      print(message_chunk.content,end=" ",flush=True)





# stream = chatbot.stream(
#   {'messages':[HumanMessage(content='What is the recipe to make pasta')]},
#   config = {'configurable': {'thread_id' : 'thread-1'}},
#   stream_mode = 'messages'
# )

# print(type(stream))