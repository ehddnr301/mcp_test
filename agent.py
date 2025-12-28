"""
LangGraph 에이전트 클라이언트

목적:
    거버넌스 MCP 서버를 LangGraph 기반 에이전트와 연동하는 방법을 보여주는 예제입니다.
    이 에이전트는 LLM(OpenAI)을 사용하여 사용자의 질문을 추론하고 적절한 MCP 도구를 호출합니다.

구성 요소:
    - load_mcp_tools: MCP 도구들을 LangChain 호환 도구로 변환합니다.
    - create_react_agent: ReAct 에이전트 루프를 생성합니다.
    - main(): 서버에 연결하고 에이전트를 초기화한 뒤, 예제 쿼리를 실행합니다.

사용법:
    uv run agent.py
"""
import os
import asyncio
from dotenv import load_dotenv

# Load environment variables (OPENAI_API_KEY)
load_dotenv()

from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from mcp import ClientSession
from mcp.client.sse import sse_client

async def main():
    # 1. Start the server process (SSE Transport)
    # The agent now connects to the already running server at http://0.0.0.0:8000/sse
    # Ensure 'uv run python server.py' is running in another terminal.
    
    print("🔌 Starting MCP Client (SSE Mode)...")
    print("Connecting to http://0.0.0.0:8000/sse")

    try:
        async with sse_client("http://0.0.0.0:8000/sse") as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("✅ Connected to Governance MCP Server")

                # 2. Convert MCP tools to LangChain tools
                # langchain-mcp-adapters handles the conversion and execution binding
                tools = await load_mcp_tools(session)
                print(f"🛠️ Loaded tools: {[t.name for t in tools]}")

                # 3. Initialize LLM (OpenAI)
                llm = ChatOpenAI(model="gpt-4o", temperature=0)

                # 4. Create ReAct Agent using LangGraph
                agent = create_react_agent(llm, tools)

                # 5. Run the agent with a test query
                query = "Create a draft data contract for a 'FraudDetection' dataset provided by the 'SecurityTeam'."
                print(f"\n🤖 Agent Query: {query}")
                print("-" * 50)

                inputs = {"messages": [("user", query)]}
                async for chunk in agent.astream(inputs, stream_mode="values"):
                    message = chunk["messages"][-1]
                    message.pretty_print()
                
                print("-" * 50)
                
                # Follow-up: Create the contract based on the draft (Simulated interaction)
                follow_up = "Okay, now create the actual contract using that structure."
                print(f"\n🤖 Follow-up: {follow_up}")
                
                inputs["messages"].append(("user", follow_up))
                async for chunk in agent.astream(inputs, stream_mode="values"):
                    message = chunk["messages"][-1]
                    message.pretty_print()

    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("Make sure the server is running: uv run python server.py")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        print(f"An error occurred: {e}")
