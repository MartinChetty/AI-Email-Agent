from langchain.agents import create_agent
from langchain.agents.middleware.human_in_the_loop import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langchain_ollama import ChatOllama

from tools import read_email,send_email

memory=InMemorySaver()
llm=ChatOllama(model="llama3.1")
agent=create_agent(
    model=llm,
    tools=[read_email,send_email],
    checkpointer=memory,
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "send_email":True #Interrupt only when sending email..
            }
        )
    ]
)