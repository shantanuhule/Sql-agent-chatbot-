import streamlit as st
from pathlib import Path
from langchain_classic.agents import create_sql_agent
from langchain_classic.sql_database import SQLDatabase
from langchain_classic.agents.agent_types import AgentType
from langchain_classic.callbacks import StreamlitCallbackHandler
from langchain_classic.agents.agent_toolkits import SQLDatabaseToolkit
from sqlalchemy import create_engine
import sqlite3
from langchain_groq import ChatGroq

st.set_page_config(page_title="Langchain: Chat With Sql DB")
st.title("Langchain: Chat With Sql DB")

LOCALDB="USE_LOCALDB"
MYSQL="USE_MYSQL"

radio=["Use sql-3 database -Student.db","Connect to you sql DB"]

selected_opt=st.sidebar.radio(label="Choose your DB:",options=radio)

if radio.index(selected_opt)==1:
    db_uri=MYSQL
    mysql_host=st.sidebar.text_input("Enter Your my sql Host:")
    mysql_user=st.sidebar.text_input("Enter Your mysql User:")
    mysql_password=st.sidebar.text_input("Enter Your mysql Password:")
    mysql_db=st.sidebar.text_input("Enter mysql database:")
else:
    db_uri=LOCALDB

api_key=st.sidebar.text_input(label="Groq APi Key:",type="password")

if not db_uri:
    st.info("Please Enter DB Info")
if not api_key:
    st.info("Please Enter Groq API Key")

import httpx
custom_client = httpx.Client(verify=False)
llm=ChatGroq(api_key=api_key,model="openai/gpt-oss-120b",streaming=True,http_client=custom_client)

@st.cache_resource(ttl="2h")
def configure_db(db_uri,mysql_host=None,mysql_user=None,mysql_password=None,mysql_db=None):
    if db_uri==LOCALDB:
        db_file_path=(Path(__file__).parent/"student.db").absolute()
        print(db_file_path)

        creator= lambda: sqlite3.connect(f"file:{db_file_path}?mode=ro",uri=True)

        return SQLDatabase(create_engine("sqlite:///",creator=creator))
    elif db_uri==MYSQL:
        if not (mysql_db and mysql_user and mysql_password and mysql_db):
            st.error("Please Enter all mysql connnection details")
            st.stop()
        return SQLDatabase(create_engine(f"mysql+msqlconnector://{mysql_user}:{mysql_password}@{mysql_host}/{mysql_db}"))
    


if db_uri==MYSQL:
    db=configure_db(db_uri,mysql_host,mysql_user,mysql_password,mysql_db)

else:
    db=configure_db(db_uri)


#toolkit

toolkit=SQLDatabaseToolkit(db=db,llm=llm)

agent=create_sql_agent(
    llm=llm,
    toolkit=toolkit,
    verbose=True,
    agent_type='tool-calling',
    
)

if 'messages' not in st.session_state or st.sidebar.button('Clear message history'):
    st.session_state["messages"]=[{"role":"assistant","content":"How can I help you?"}]

for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

user_query=st.chat_input(placeholder="Ask Anything from database")

if user_query:
    st.session_state.messages.append({"role":"user","content":user_query})

    st.chat_message("user").write(user_query)

    with st.chat_message("assistant"):
        streamlit_callback=StreamlitCallbackHandler(st.container())

        response=agent.run(user_query,callbacks=[streamlit_callback])

        st.session_state.messages.append({"role":"assistant","content":response})

        st.write(response)