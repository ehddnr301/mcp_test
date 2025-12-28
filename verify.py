"""
거버넌스 MCP 클라이언트 검증 스크립트

목적:
    서버의 기능을 검증하기 위해 독립적인 MCP 클라이언트(Stdio 전송 방식 사용) 역할을 수행합니다.
    Claude Desktop이나 IDE와 같은 실제 클라이언트가 MCP 서버와 상호작용하는 환경을 시뮬레이션합니다.

구성 요소:
    - ClientSession: 서버와의 연결을 수립합니다.
    - run(): 다음의 테스트 시나리오를 순차적으로 실행하는 비동기 메인 함수입니다:
        1. create_contract (도구 실행)
        2. contracts://list (리소스 조회)
        3. contracts://{provider} (리소스 상세 조회)
        4. update_sla (도구 실행)
        5. validate_contract (도구 실행)

사용법:
    uv run verify.py
"""
import asyncio
import sys
from mcp import ClientSession
from mcp.client.sse import sse_client

# Sample valid contract YAML
sample_yaml = """
header:
  id: "test-id-123"
  version: "1.0"
  status: "Draft"
partners:
  provider: "TestProvider"
  consumer: "InternalTeam"
dataset:
  name: "test_dataset"
  type: "JSON"
  schema_fields:
    - name: "col1"
      type: "STRING"
quality:
  sla: "Daily 9AM"
  freshness: "24h"
  null_check: ["col1"]
security:
  classification: "Internal"
"""

async def run():
    print("🔌 connecting to server at http://0.0.0.0:8000/sse...")
    
    try:
        async with sse_client("http://0.0.0.0:8000/sse") as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                print("✅ Connected to Governance MCP Server")

                # 1. Create Contract (Tool)
                print("\n--- 1. Create Contract (Tool) ---")
                result = await session.call_tool(
                    name="create_contract",
                    arguments={"yaml_content": sample_yaml}
                )
                print(f"Result: {result.content[0].text}")

                # 2. List Contracts (Resource)
                print("\n--- 2. List Contracts (Resource) ---")
                contracts = await session.read_resource("contracts://list")
                print(f"Content: {contracts.contents[0].text}")

                # 3. Get Contract (Resource)
                print("\n--- 3. Get Contract (Resource) ---")
                contract_detail = await session.read_resource("contracts://TestProvider")
                print(f"Content:\n{contract_detail.contents[0].text}")

                # 4. Update SLA (Tool)
                print("\n--- 4. Update SLA (Tool) ---")
                update_result = await session.call_tool(
                    name="update_sla",
                    arguments={"provider": "TestProvider", "new_sla": "Hourly"}
                )
                print(f"Result: {update_result.content[0].text}")

                # 5. Get Updated Contract (Resource)
                print("\n--- 5. Get Updated Contract (Resource) ---")
                updated_contract = await session.read_resource("contracts://TestProvider")
                print(f"Content:\n{updated_contract.contents[0].text}")

                # 6. Validate Contract (Tool)
                print("\n--- 6. Validate Updated Contract (Tool) ---")
                # Reuse the content we just fetched
                yaml_content = updated_contract.contents[0].text
                if "Error" not in yaml_content:
                     val_result = await session.call_tool(
                         name="validate_contract",
                         arguments={"yaml_content": yaml_content}
                     )
                     print(f"Result: {val_result.content[0].text}")
                else:
                     print("Skipping validation due to fetch error.")
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        print("Make sure the server is running: uv run python server.py")


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        print(f"An error occurred: {e}")
