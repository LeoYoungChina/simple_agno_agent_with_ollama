import os
from textwrap import dedent
import streamlit as st
import json
from datetime import datetime
from agno.agent import Agent
from agno.models.dashscope import DashScope
from agno.tools.tavily import TavilyTools
from agno.tools.thinking import ThinkingTools
import time

def initialize_app():
    st.title("🔍 Simple WebSearch Tavily")
    with st.sidebar:
        st.header("设置")
    
    if "msgs" not in st.session_state:
        st.session_state["msgs"] = []
        
    return True

def setup_agent():
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    agent = Agent(
        model=DashScope(
            id="qwen3-235b-a22b-thinking-2507",
            api_key="sk-a3a228f6afcc4e3d9a34a5c5a7270fb3",
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
            ),
        markdown=True,
        tools=[
            #ThinkingTools(add_instructions=True),
            TavilyTools(api_key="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"),
        ],
        instructions=dedent(f"""
            You are a helpful AI assistant with web search capabilities.
            
            First get Current Time: {current_time}
            
            Your capabilities:
            1. Answer questions using your knowledge
            2. Search the web for up-to-date information when needed
            3. Provide clear and concise responses
        """),
        show_tool_calls=True,
    )
    return agent

def process_assistant_response(agent, messages):
    # 创建回答占位符
    message_placeholder = st.empty()
    
    full_response = ""
    
    run_response = agent.run(
        messages=messages, 
        stream=True
    )
    
    for chunk in run_response:
        # 处理回答内容
        if chunk.content:
            full_response += chunk.content
            message_placeholder.markdown(full_response + "▌")
    
    # 更新最终内容（去掉光标）
    message_placeholder.markdown(full_response)
    
    return full_response

def main():
    initialize_app()
    agent = setup_agent()
    
    # 显示历史消息
    for msg in st.session_state["msgs"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("输入问题"):
        st.session_state["msgs"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            full_response = process_assistant_response(agent, st.session_state["msgs"])
            st.session_state["msgs"].append({"role": "assistant", "content": full_response})

if __name__ == "__main__":
    main()