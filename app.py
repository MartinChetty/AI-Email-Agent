import streamlit as st
from agent import agent
from langchain_core.messages import HumanMessage
from langgraph.types import Command

st.set_page_config(page_title="AI Email Agent", layout="wide")
st.title("---------------------------AI Email Agent with Approval----------------------------")

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "interrupt_data" not in st.session_state:
    st.session_state.interrupt_data = None

if "show_edit_box" not in st.session_state:
    st.session_state.show_edit_box = False

config = {
    "configurable": {
        "thread_id": "user_1"
    }
}

# Display chat history
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

# Chat input
user_input = st.chat_input("Type your message...")     #Send email to john@test.com saying Hello
if user_input:
    st.chat_message("user").write(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    result = agent.invoke(
        {"messages": [HumanMessage(content=user_input)]},
        config=config
    )

    if "__interrupt__" in result:
        st.warning("⚠️ Action requires approval!")

        st.session_state.interrupt_data = result["__interrupt__"][0].value
        action = st.session_state.interrupt_data["action_requests"][0]

        st.write("### 🔍 Tool Request")
        st.json(action)

    else:
        response = result["messages"][-1].content
        st.chat_message("assistant").write(response)
        st.session_state.messages.append({"role": "assistant", "content": response})


# APPROVAL BUTTONS
if st.session_state.interrupt_data:

    col1, col2, col3 = st.columns(3)

    # ✅ APPROVE
    with col1:
        if st.button("✅ Approve"):
            result = agent.invoke(
                Command(resume={"decisions": [{"type": "approve"}]}),
                config=config
            )

            response = "✅ Action approved and executed successfully.\n\n" + result["messages"][-1].content

            st.chat_message("assistant").write(response)
            st.session_state.messages.append({"role": "assistant", "content": response})

            st.session_state.interrupt_data = None
            st.rerun()

    # ❌ REJECT
    with col2:
        if st.button("❌ Reject"):
            result = agent.invoke(
                Command(resume={"decisions": [{"type": "reject"}]}),
                config=config
            )

            response = "❌ Action has been rejected successfully."

            st.chat_message("assistant").write(response)
            st.session_state.messages.append({"role": "assistant", "content": response})

            st.session_state.interrupt_data = None
            st.rerun()

    # ✏️ EDIT BUTTON
    with col3:
        if st.button("✏️ Edit"):
            st.session_state.show_edit_box = True


# ✏️ EDIT FORM
if st.session_state.get("show_edit_box", False) and st.session_state.interrupt_data:

    action = st.session_state.interrupt_data["action_requests"][0]

    new_email = st.text_input("Recipient", value=action["args"].get("recipient", ""))
    new_subject = st.text_input("Subject", value=action["args"].get("subject", ""))
    new_body = st.text_area("Body", value=action["args"].get("body", ""))

    if st.button("Submit Edit"):

        result = agent.invoke(
            Command(
                resume={
                    "decisions": [{
                        "type": "edit",
                        "edited_action": {
                            "name": action["name"],  
                            "args": {
                                "recipient": new_email,
                                "subject": new_subject,
                                "body": new_body
                            }
                        }
                    }]
                }
            ),
            config=config
        )

        response = "✏️ Action edited and executed successfully.\n\n" + result["messages"][-1].content

        st.chat_message("assistant").write(response)
        st.session_state.messages.append({"role": "assistant", "content": response})

        st.session_state.interrupt_data = None
        st.session_state.show_edit_box = False

        st.rerun()