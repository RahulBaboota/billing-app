"""
Streamlit Chat Interface for Billing Agent

A simple chat interface that allows users to interact with the billing agent
to generate invoices and get responses.
"""

import streamlit as st
import os
from datetime import datetime
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage, AIMessage
import base64
from io import BytesIO

# Import the billing agent components
from billing_agent import generate_invoice, get_system_prompt

# Load environment variables
load_dotenv()

def html_to_pdf(html_content):
    """Convert HTML content to PDF bytes"""
    try:
        from weasyprint import HTML, CSS
        from weasyprint.text.fonts import FontConfiguration

        # Try to create font configuration (may not work on all systems)
        try:
            font_config = FontConfiguration()
        except Exception:
            font_config = None

        html_doc = HTML(string=html_content)
        css_string = """
        @page {
            size: A4;
            margin: 1cm;
        }
        body {
            font-family: 'Courier New', Courier, monospace;
            font-size: 11px;
            line-height: 1.1;
        }
        """
        css_doc = CSS(string=css_string)
        pdf_bytes = html_doc.write_pdf(stylesheets=[css_doc], font_config=font_config)
        return pdf_bytes
    except ImportError:
        st.error("❌ WeasyPrint not available - PDF generation disabled")
        return None
    except Exception as e:
        st.error(f"❌ PDF generation failed: {str(e)}")
        st.info("💡 Tip: PDF generation may not work on all cloud platforms. Consider downloading HTML or using alternative PDF services.")
        return None

# Page configuration
st.set_page_config(
    page_title="Billing Agent Chat",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent" not in st.session_state:
    st.session_state.agent = None
if "model" not in st.session_state:
    st.session_state.model = None

# Sidebar configuration
with st.sidebar:
    st.title("💰 Billing Agent")
    st.markdown("---")

    # API Configuration
    st.subheader("Configuration")

    # Get API key from environment (always read from .env)
    api_key = os.getenv("OPENAI_API_KEY")

    # Get model from environment
    model_name = os.getenv("OPENAI_MODEL")

    if st.button("Initialize Agent") or st.session_state.agent is None:
        if api_key:
            with st.spinner("Initializing billing agent..."):
                try:
                    # Create OpenAI model instance
                    llm = ChatOpenAI(
                        model=model_name,
                        api_key=api_key
                    )
                    st.session_state.llm = llm

                    # Get system prompt with pricing information
                    system_prompt = get_system_prompt()

                    # Create the React agent
                    agent = create_react_agent(
                        model=llm,
                        tools=[generate_invoice],
                        prompt=system_prompt
                    )

                    st.session_state.agent = agent
                    st.success("✅ Agent initialized successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Failed to initialize agent: {str(e)}")
        else:
            st.error("Please set OPENAI_API_KEY in your .env file")

    st.markdown("---")
    st.markdown("### How to use:")
    st.markdown("""
    **Example messages:**
    - "I need an invoice for 5 units of M4GUD-625 TABS"
    - "Create invoice for 10 DENZ FOAM with 20% discount"
    - "Generate invoice for 3 ORAGUD MOUTH WASH"
    ```
    """)

def main():
    st.title("💬 Billing Agent Chat")

    # Check if agent is initialized
    if st.session_state.agent is None:
        st.info("👋 Welcome! click 'Initialize Agent' in the sidebar to start chatting.")
        return

    # Display chat messages
    st.markdown("### Chat History")

    for message in st.session_state.messages:
        with st.container():
            if isinstance(message, HumanMessage):
                with st.chat_message("user"):
                    st.markdown(message.content)
            else:
                with st.chat_message("assistant"):
                    st.markdown(message.content)

    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Add user message to chat
        user_message = HumanMessage(content=prompt)
        st.session_state.messages.append(user_message)

        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("🤔 Thinking..."):
                try:
                    # Get response from agent
                    result = st.session_state.agent.invoke({
                        "messages": st.session_state.messages
                    })

                    # Get the latest AI message
                    ai_message = result['messages'][-1]

                    # Add to session state
                    st.session_state.messages.append(ai_message)

                    # Display response and tool messages
                    # First display the AI message
                    st.markdown(ai_message.content)

                    # Then check for tool messages and display them
                    for message in result["messages"]:
                        if hasattr(message, 'type') and message.type == "tool":
                            tool_content = message.content
                            if tool_content and tool_content.strip():
                                st.success("✅ Invoice generated successfully!")

                                # Generate unique filename with timestamp
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                pdf_filename = f"invoice_{timestamp}.pdf"

                                # Generate PDF from HTML
                                pdf_bytes = html_to_pdf(tool_content)

                                if pdf_bytes:
                                    st.download_button(
                                        label="📄 Download PDF Invoice",
                                        data=pdf_bytes,
                                        file_name=pdf_filename,
                                        mime="application/pdf",
                                        key=f"download_pdf_{timestamp}"
                                    )
                                else:
                                    st.error("❌ PDF generation failed")

                    # Invoice generation status already shown above when tool content is displayed

                except Exception as e:
                    error_message = f"❌ Error: {str(e)}"
                    st.error(error_message)
                    # Add error message to chat
                    error_msg = AIMessage(content=error_message)
                    st.session_state.messages.append(error_msg)

    # Clear chat button
    if st.session_state.messages and st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

if __name__ == "__main__":
    main()
