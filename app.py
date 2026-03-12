import streamlit as st
import os
import uuid
from pathlib import Path
from workflows.ingestion_workflow import stream_ingestion_workflow
from workflows.retrieval_workflow import stream_retrieval_workflow
from nodes.retrieval.response_generation import stream_response_generation
from config.settings import UPLOAD_DIR, MAX_FILE_SIZE_MB

# Page configuration
st.set_page_config(
    page_title="Smart Document Processor",
    page_icon="📄",
    layout="wide"
)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'ingestion_status' not in st.session_state:
    st.session_state.ingestion_status = None

if 'current_user_id' not in st.session_state:
    st.session_state.current_user_id = ""

# Create upload directory if it doesn't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Sidebar for document upload
with st.sidebar:
    st.header("📤 Document Upload")
    
    # User ID input
    user_id = st.text_input(
        "User ID",
        value=st.session_state.current_user_id,
        placeholder="Enter your user ID",
        help="Enter a unique identifier for yourself"
    )
    
    if user_id:
        st.session_state.current_user_id = user_id
    
    # File upload
    uploaded_file = st.file_uploader(
        "Upload PDF Document",
        type=['pdf'],
        help=f"Maximum file size: {MAX_FILE_SIZE_MB}MB"
    )
    
    # Upload button
    if st.button("📥 Process Document", type="primary", disabled=not (uploaded_file and user_id)):
        if uploaded_file and user_id:
            try:
                # Check file size
                file_size_mb = uploaded_file.size / (1024 * 1024) # 1 byte * 1024 = 1 kbyte => 1kbyte*1024 = 1MB
                if file_size_mb > MAX_FILE_SIZE_MB:
                    st.error(f"File size ({file_size_mb:.2f}MB) exceeds maximum allowed size ({MAX_FILE_SIZE_MB}MB)")
                else:
                    # Generate unique file ID
                    file_id = str(uuid.uuid4())
                    filename = uploaded_file.name
                    
                    # Save uploaded file temporarily
                    file_path = os.path.join(UPLOAD_DIR, f"{file_id}_{filename}")
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    st.success(f"File uploaded: {filename}")
                    
                    # Show processing status
                    st.subheader("Processing Status")
                    status_container = st.empty()
                    
                    # Run ingestion workflow with streaming
                    try:
                        for state_update in stream_ingestion_workflow(
                            user_id=user_id,
                            file_id=file_id,
                            filename=filename,
                            file_path=file_path
                        ):
                            # Extract the actual state from the update
                            # LangGraph stream returns dict with node names as keys
                            for node_name, node_state in state_update.items():
                                if isinstance(node_state, dict) and 'ingestion_status' in node_state:
                                    status = node_state['ingestion_status'][-1]
                                    error = node_state.get('error')
                                    
                                    # Update status display
                                    if error:
                                        status_container.error(f"❌ {status}")
                                    else:
                                        status_container.info(f"⏳ {status}")
                                    
                                    # Store in session state
                                    st.session_state.ingestion_status = status
                        
                        # Final success message
                        status_container.success("✅ Document ingestion completed successfully!")
                        
                        # Clean up temporary file (optional)
                        # os.remove(file_path)
                        
                    except Exception as e:
                        status_container.error(f"❌ Error during ingestion: {str(e)}")
                        st.error(f"Ingestion failed: {str(e)}")
                    
            except Exception as e:
                st.error(f"Error uploading file: {str(e)}")
    
    # Show current status if available
    if st.session_state.ingestion_status:
        st.divider()
        st.subheader("Last Status")
        st.info(st.session_state.ingestion_status)

# Main chat window
st.title("💬 Smart Document Assistant")
st.caption("Ask questions about your uploaded documents")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask a question about your documents..."):
    if not st.session_state.current_user_id:
        st.error("⚠️ Please enter your User ID in the sidebar first!")
    else:
        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
    
    # Generate assistant response
        with st.chat_message("assistant"):
            try:
                token_stream = (
                    chunk.content
                    for chunk, metadata in stream_retrieval_workflow(
                        user_id=st.session_state.current_user_id,
                        query=prompt,
                    )
                    if metadata.get("langgraph_node") == "response_generation" and chunk.content
                )

                full_response = st.write_stream(token_stream)
                if not full_response:
                    full_response = "I couldn't find relevant information in your documents."

            except Exception as e:
                full_response = f"❌ Error: {str(e)}"
                st.error(full_response)
        
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": full_response})


            # message_placeholder = st.empty()
            # full_response = ""
            
            # try:
            #     # Run retrieval workflow
            #     workflow_state = None
                
            #     # Stream workflow execution to get final state
            #     for state_update in stream_retrieval_workflow(
            #         user_id=st.session_state.current_user_id,
            #         query=prompt
            #     ):
            #         # Get the last state update
            #         for node_name, node_state in state_update.items():
            #             if isinstance(node_state, dict):
            #                 workflow_state = node_state
                
            #     # Check if we have top_k_chunks to generate response
            #     if workflow_state and workflow_state.get('top_k_chunks'):
            #         # Stream the response generation
            #         for chunk in stream_response_generation(workflow_state):
            #             full_response += chunk
            #             message_placeholder.markdown(full_response + "▌")
                    
            #         # Final response without cursor
            #         message_placeholder.markdown(full_response)
                
            #     elif workflow_state and workflow_state.get('answer'):
            #         # Use pre-generated answer if streaming not available
            #         full_response = workflow_state['answer']
            #         message_placeholder.markdown(full_response)
                
            #     else:
            #         # No results found
            #         full_response = "I couldn't find any relevant information in your documents to answer this question. Please try rephrasing or upload more documents."
            #         message_placeholder.markdown(full_response)
                
            # except Exception as e:
            #     error_msg = f"❌ Error: {str(e)}"
            #     message_placeholder.error(error_msg)
            #     full_response = error_msg