import streamlit as st
from langgraph_database_backend import chatbot, retrieve_all_threads
from langchain_core.messages import HumanMessage
import uuid
from langgraph.checkpoint.sqlite import SqliteSaver


# ************************* utility functions ***********

def generate_thread_id():
  thread_id = uuid.uuid4()
  return thread_id

def reset_chat():
  thread_id = generate_thread_id()
  st.session_state['thread_id'] = thread_id
  add_thread(st.session_state['thread_id'])
  st.session_state['message_history'] = []

def add_thread(thread_id):
  if thread_id not in st.session_state['chat_threads']:
    st.session_state['chat_threads'].append(thread_id)
    
def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])  # taken from the graph

# st.session_state -> dict -> 

#   **********SESSION SETUP************* 

if 'message_history' not in st.session_state:
  st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
  st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
  st.session_state['chat_threads'] = retrieve_all_threads()
# instead of initialising empty list we need to ask our backend for how many threads already exist,and we need to add them initialy
add_thread(st.session_state['thread_id'])

# SIDEBAR UI

st.sidebar.title('LangGraph Chatbot')
if st.sidebar.button('New Chat'):
  reset_chat()

st.sidebar.header('My conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
  if st.sidebar.button(str(thread_id)):   # if this button is clicked 
    st.session_state['thread_id'] = thread_id
    messages = load_conversation(thread_id)  # due to format issue in our messages dictionary we have to manually assign human and system mgs 

    temp_messages = []

    for msg in messages:
      if isinstance(msg, HumanMessage):
        role='user'
      else:
        role='assistant'
      temp_messages.append({'role':role,'content': msg.content})

    st.session_state['message_history'] = temp_messages  
 
# MAIN UI

# LOADING THE CONVERSATION HISTORY

for message in st.session_state['message_history']:
  with st.chat_message(message['role']):
    st.text(message['content'])

user_input = st.chat_input('Type here')

if user_input:
  # first add the msg to msg history

  # if st.session_state['chat_threads'][st.session_state['thread_id']] is str(thread_id):
  #       # take first 30 characters of user_input as chat name
  #       st.session_state['chat_threads'][st.session_state['thread_id']] = user_input[:30] + "..."

  st.session_state['message_history'].append({'role':'user', 'content': user_input})
  with st.chat_message('user'):
    st.text(user_input)

  # CONFIG = {'configurable':{"thread_id":st.session_state['thread_id']}}  

  CONFIG = {
      'configurable':{"thread_id":st.session_state['thread_id']},
      'metadata': {  # asked to add for langsmith thread section
        'thread_id': st.session_state['thread_id']
      },
      'run_name': 'chatt_turn', # optional
  }

  # first add the msg to msg history
  with st.chat_message('assistant'):
    
    ai_message = st.write_stream(
      message_chunk.content for message_chunk, metadata in chatbot.stream(
  {'messages':[HumanMessage(content=user_input)]},
  config=CONFIG,
  stream_mode='messages'
)
    )
   

  st.session_state['message_history'].append({'role':'assistant', 'content': ai_message})






