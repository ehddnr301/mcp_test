# Governance MCP 서버

데이터 거버넌스 계약(Data Governance Contracts)을 관리하기 위한 MCP(Model Context Protocol) 서버입니다. 이 서버는 표준화된 인터페이스를 통해 ODCS(Open Data Contract Standard) 스타일의 데이터 계약을 생성, 조회, 검증 및 관리할 수 있도록 지원합니다.

## 개요

Governance MCP 서버는 LangChain/AI 에이전트 또는 사용자가 데이터 거버넌스 메타데이터와 상호 작용할 수 있는 도구와 리소스를 제공합니다. 데이터 계약은 로컬 `contracts/` 디렉토리에 YAML 파일로 관리됩니다.

### 주요 기능

*   **계약 관리**: 정의된 스키마를 준수하는 데이터 계약을 생성하고 저장합니다.
*   **검증 (Validation)**: Pydantic 모델을 사용하여 계약 YAML 내용의 유효성을 검증합니다.
*   **조회 (Retrieval)**: 사용 가능한 모든 계약 목록을 조회하거나 공급자(Provider) 이름으로 특정 계약의 세부 정보를 조회합니다.
*   **SLA 관리**: 계약 내의 서비스 수준 계약(SLA)을 업데이트하는 전용 도구를 제공합니다.
*   **초안 작성 지원**: ODCS 계약 템플릿 생성을 돕는 프롬프트를 제공합니다.

## 설치

이 프로젝트는 의존성 관리를 위해 `uv`를 사용합니다.

### 필수 조건

*   Python 3.13 이상
*   [uv](https://docs.astral.sh/uv/) 설치됨

### 설정

1.  저장소 복제:
    ```bash
    git clone <repository-url>
    cd governance_mcp
    ```

2.  의존성 설치:
    ```bash
    uv sync
    ```

## 사용 방법

## 사용 방법

### 1. 서버 실행 (필수)

서버는 기본적으로 **SSE 모드(웹 서버)**로 실행되며, 원격 접속 및 클라이언트 테스트를 대기합니다.
다른 작업을 수행하기 전에 먼저 서버를 실행해두세요.

```bash
uv run python server.py
```

*   서버 주소: `http://0.0.0.0:8000/sse`
*   **주의**: `verify.py`나 `agent.py`를 실행하려면 이 서버가 백그라운드나 다른 터미널에서 실행 중이어야 합니다.

### 2. 클라이언트 실행 (테스트 및 에이전트)

서버가 실행 중인 상태에서, **별도의 터미널**을 열고 다음 클라이언트들을 실행할 수 있습니다.

**A. 검증 스크립트 (CLI)**
서버의 주요 기능(계약 생성, 조회, 수정, 검증)을 순차적으로 테스트합니다.
```bash
uv run verify.py
```

**B. LangGraph 에이전트**
LLM(OpenAI)을 사용하여 자연어 명령을 처리하는 에이전트를 실행합니다.
```bash
uv run agent.py
```

### 3. 개발 및 디버깅 (MCP Inspector)

MCP Inspector를 사용하여 웹 UI에서 직접 서버를 테스트하려면 `mcp dev` 명령어를 사용합니다.
(이 명령어는 자체적으로 서버 인스턴스를 실행하므로 위에서 실행한 서버와는 별개입니다.)

```bash
uv run mcp dev server.py
```

### 4. Docker 배포

서버를 Docker 컨테이너로 실행할 수 있습니다.

1.  이미지 빌드:
    ```bash
    docker build -t governance-mcp .
    ```

2.  컨테이너 실행:
    ```bash
    docker run -p 8000:8000 governance-mcp
    ```
    (이후 `agent.py` 등을 실행하여 접속 가능)

## 기능

### 리소스 (Resources)

서버는 데이터 계약을 리소스로 노출하여 클라이언트가 내용을 읽을 수 있도록 합니다.

*   `contracts://list`: 사용 가능한 모든 데이터 계약의 형식이 지정된 목록을 반환합니다.
*   `contracts://{provider_name}`: 지정된 공급자의 전체 계약 YAML 내용을 반환합니다 (예: `contracts://TestProvider`).

### 도구 (Tools)

도구를 사용하여 모델이 계약에 대한 작업을 수행할 수 있습니다.

*   **`create_contract`**: YAML 문자열에서 새로운 데이터 계약을 생성합니다.
    *   *입력*: `yaml_content` (문자열)
*   **`validate_contract`**: 주어진 YAML 문자열이 유효한 ODCS 계약인지 저장하지 않고 확인합니다.
    *   *입력*: `yaml_content` (문자열)
*   **`update_sla`**: 기존 계약의 SLA 필드를 업데이트합니다.
    *   *입력*: `provider` (문자열), `new_sla` (문자열)

### 프롬프트 (Prompts)

*   **`draft_odcs_contract`**: 공급자와 데이터셋 이름을 기반으로 새로운 ODCS 데이터 계약 템플릿을 생성합니다.
    *   *입력*: `provider` (문자열), `dataset_name` (문자열)

## 데이터 스키마 (Data Schema)

계약은 ODCS(Open Data Contract Standard)에서 영감을 받은 구조를 따릅니다:

*   **헤더 (Header)**: ID, 버전, 상태 (Draft, Active, Retired)
*   **파트너 (Partners)**: 제공자(Provider) 및 소비자(Consumer) 식별
*   **데이터셋 (Dataset)**: 이름, 유형 및 스키마 필드
*   **품질 (Quality)**: SLA, 최신성(Freshness), Null 체크
*   **보안 (Security)**: 분류(Classification)

예시:
```yaml
header:
  id: "uuid-123"
  version: "1.0"
  status: "Draft"
partners:
  provider: "SalesTeam"
  consumer: "DataEng"
dataset:
  name: "daily_sales"
  type: "CSV"
  schema_fields:
    - name: "amount"
      type: "DECIMAL"
quality:
  sla: "Daily 9AM"
  freshness: "24h"
security:
  classification: "Internal"
```

## 프로젝트 구조

*   `server.py`: `FastMCP`를 사용한 주요 MCP 서버 구현.
*   `schema.py`: 데이터 계약 스키마를 정의하는 Pydantic 모델.
*   `contracts/`: 계약 YAML 파일이 저장되는 디렉토리 (자동 생성됨).
*   `verify.py`: 로컬에서 서버 기능을 검증하기 위한 스크립트 (전체 서버 실행 없이).
*   `pyproject.toml`: Python 프로젝트 구성 및 의존성.

## 테스트 가이드 (Testing Guide)

[MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector)를 사용하여 서버를 테스트하는 방법입니다.

### 1. Inspector 실행 및 연결

다음 명령어로 Inspector를 실행합니다:

```bash
uv run mcp dev server.py:mcp
```

**만약 "Connect to an MCP server" 설정 화면이 나타나는 경우:**
자동 연결이 실패했거나 수동 설정이 필요한 경우입니다. 다음과 같이 입력하고 **Connect**를 누르세요.

*   **Transport Type**: `STDIO`
*   **Command**: `uv`
*   **Arguments**: `run python server.py`

### 2. 테스트 시나리오

연결에 성공하면 화면에서 기능들을 사용할 수 있습니다.

#### 1단계: 계약 초안 작성 (Prompts)
1.  상단 **Prompts** 탭 클릭.
2.  `draft_odcs_contract` 선택.
3.  **Arguments** 입력:
    *   `provider`: `MarketingTeam`
    *   `dataset_name`: `campaign_analytics`
4.  **Run Prompt** 클릭.
5.  결과(YAML)를 복사해둡니다.

#### 2단계: 계약 생성 (Tools)
1.  상단 **Tools** 탭 클릭.
2.  `create_contract` 선택.
3.  **Arguments**의 `yaml_content`에 복사한 YAML 붙여넣기.
4.  **Run Tool** 클릭.
5.  "Successfully created contract..." 메시지 확인.

#### 3단계: 계약 확인 (Resources)
1.  상단 **Resources** 탭 클릭.
2.  `contracts://list`의 **Read Resource** 버튼 클릭 -> 목록 확인.
3.  `contracts://MarketingTeam`을 직접 입력하거나 조회 -> 내용 확인.

#### 4단계: SLA 수정 (Tools)
1.  **Tools** 탭에서 `update_sla` 선택.
2.  입력:
    *   `provider`: `MarketingTeam`
    *   `new_sla`: `Monday 10AM`
3.  **Run Tool** 클릭.
4.  **Resources**에서 변경된 내용 확인.

### 3. 트러블슈팅 (원격 서버 / Port Forwarding 환경)

원격 서버(SSH, VS Code Remote 등)에서 `mcp dev`를 실행하는 경우, 브라우저가 로컬 머신에서 실행되므로 연결 문제가 발생할 수 있습니다.

**증상**: Inspector 웹사이트는 열리지만 "Disconnected" 상태이거나 연결이 되지 않음.
**원인**: Inspector는 웹 UI 포트(기본 5173 또는 6274)와 **WebSocket Proxy 포트(기본 6277)** 두 가지를 사용합니다. IDE(VS Code 등)가 웹 포트만 자동으로 포워딩하고, WebSocket 포트는 포워딩하지 않았을 가능성이 높습니다.

**해결 방법**:
1.  **WebSocket 포트 포워딩**: 터미널 로그에 `Proxy server listening on 127.0.0.1:6277`라고 뜬다면, **6277** 포트도 추가로 포워딩해주세요.
2.  **CLI 테스트 (권장)**: 브라우저 설정이 복잡하다면 아래 명령어로 CLI에서 테스트하세요.

```bash
uv run verify.py
```

이 스크립트는 서버의 모든 주요 기능(생성, 목록 조회, 상세 조회, 수정, 검증)을 순차적으로 실행하여 결과를 출력합니다.
