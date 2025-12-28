# ODCS 기반 데이터 컨트랙트 생성 MCP 서버 구현 계획

## 목표

`fetch_data.py`로 조회한 데이터(`data/cleaned_users.csv`)를 기반으로 **ODCS (Open Data Contract Standard) v3.1.0**의 모든 요소를 지원하는 대화형 데이터 컨트랙트 YAML 생성 도구를 MCP 서버로 구현합니다.

## 배경 및 문제 정의

### 현재 상태
- **데이터 소스**: `fetch_data.py`가 JSONPlaceholder API에서 사용자 데이터를 가져와 클렌징 후 `data/cleaned_users.csv`로 저장
- **기존 MCP 서버**: 간단한 컨트랙트 생성/검증 기능만 제공 (기본적인 header, partners, dataset, quality 섹션만 지원)
- **ODCS 표준**: v3.1.0은 11개 주요 섹션과 다수의 중첩된 필드를 포함하는 복잡한 구조

### 해결할 문제
1. ODCS v3.1.0의 **모든 필드**를 지원하는 포괄적인 데이터 모델 필요
2. 데이터 파일(CSV, JSON 등)을 분석하여 자동으로 스키마 추론
3. 사용자가 대화형으로 ODCS의 각 섹션을 단계별로 작성할 수 있도록 지원
4. 생성된 YAML이 ODCS JSON Schema에 대해 완전히 유효성 검증되어야 함

## User Review Required

> [!IMPORTANT]
> **구현 방향 최종 확정** (2차 피드백 반영)
> 
> ✅ **사용자 최종 요구사항**:
> 1. ~~**우선순위 기반 구현**~~ → **전체 ODCS 섹션 포괄 구현**으로 변경
>    - **Phase 1 (확장)**: 모든 핵심 섹션 포함
>      - Fundamentals, Schema, Quality, Servers
>      - **Team**, **Roles**, **SLA Properties**, **Support** (추가)
>    - Phase 2: 고급 기능 (Relationships, Custom Properties, Transform Logic)
> 
> 2. **대화형 생성 강화**:
>    - 자동 생성: 데이터 스키마, 타입, 기본 품질 메트릭
>    - **대화형 보완 (확대)**: 
>      - ✅ 담당자 정보 (Team members, roles, dates)
>      - ✅ 역할 및 권한 (Roles, access levels, approvers)
>      - ✅ SLA 요구사항 (latency, frequency, retention, availability)
>      - ✅ 데이터 품질 규칙 (추가 메트릭, 임계값)
>      - ✅ 인프라 정보 (실제 서버 연결 정보, 환경)
>      - ✅ 지원 채널 (Slack, Teams, Email, 운영시간)
> 
> 3. **최대한 풍부한 컨트랙트 생성**:
>    - AI Agent가 각 섹션별로 체계적으로 질문
>    - 사용자가 원하는 만큼 상세 정보 입력 가능
>    - ODCS 표준의 모든 필드 활용

> [!WARNING]
> **Breaking Changes**
> 
> 기존 `src/models/contract.py`의 `DataContract` 모델은 ODCS 표준과 맞지 않는 커스텀 구조입니다. 이를 ODCS v3.1.0 스펙에 맞춰 완전히 재작성해야 하며, 기존 저장된 컨트랙트 YAML 파일이 있다면 마이그레이션이 필요할 수 있습니다.

---

## Implementation Strategy

### 전체 ODCS 섹션 포괄 구현

#### Phase 1 (확장 - 완전한 컨트랙트 생성)
**목표**: 데이터 파일 + 대화형 수집으로 **완전한** ODCS YAML 생성

**포함 섹션** (모두 구현):
- ✅ **Fundamentals**: version, kind, apiVersion, id, name, status, description, domain, tags
- ✅ **Schema**: 테이블/컬럼 정의, 데이터 타입, 제약조건
- ✅ **Quality**: 스키마/컬럼 레벨 품질 메트릭 (자동 + 대화형)
- ✅ **Servers**: 실제 서버/인프라 정보 (대화형 수집)
- ✅ **Team**: 팀원, 역할, 담당 기간 (대화형 수집)
- ✅ **Roles**: 접근 권한, 승인자 (대화형 수집)
- ✅ **SLA Properties**: latency, frequency, retention, availability (대화형 수집)
- ✅ **Support**: Slack, Teams, Email 등 지원 채널 (대화형 수집)
- ✅ **Pricing**: 데이터 가격 정보 (선택적)

**자동 생성 가능**:
- 스키마 구조 (테이블명, 컬럼명, 데이터 타입)
- 기본 품질 메트릭 (null 체크, row count)
- 샘플 데이터
- 기본 서버 정보 (로컬 파일)

**대화형 수집 (확대)**:
- **비즈니스 메타데이터**: 이름, 도메인, 목적, 사용법, 제한사항
- **팀 정보**: 팀원 이름, 역할, 합류/퇴사 날짜, 설명
- **역할/권한**: 역할명, 접근 레벨(read/write), 1차/2차 승인자
- **SLA**: 지연시간, 업데이트 주기, 보관기간, 가용시간
- **품질 규칙**: 추가 메트릭, 임계값, 심각도
- **인프라**: 실제 DB/클라우드 연결 정보, 환경
- **지원**: Slack 채널, Teams, Email, 운영시간

#### Phase 2 (고급 기능)
**포함 섹션**:
- Relationships (외래 키, 복합 키)
- Custom Properties
- Authoritative Definitions
- Transform Logic

---

## Proposed Changes (Phase 1 MVP)

### Phase 1: ODCS 데이터 모델 구현 (전체 섹션)

**범위**: 모든 주요 ODCS 섹션 구현

---

#### [NEW] [odcs_models.py](file:///home/dwlee/governance_mcp/src/models/odcs_models.py)

**목적**: ODCS v3.1.0의 모든 주요 섹션을 포함한 완전한 모델

**주요 클래스 구조**:

```python
from pydantic import BaseModel, Field
from typing import Optional, List, Literal, Union
from datetime import datetime

# 1. Root Model (전체 필드)
class DataContract(BaseModel):
    """ODCS v3.1.0 Data Contract (Complete)"""
    # 필수 필드
    version: str = Field(..., description="Contract version")
    kind: Literal["DataContract"] = "DataContract"
    apiVersion: Literal["v3.1.0"] = "v3.1.0"
    id: str = Field(..., description="Unique identifier (UUID)")
    status: str = Field(..., description="proposed, draft, active, deprecated, retired")
    
    # Fundamentals
    name: Optional[str] = None
    domain: Optional[str] = None
    dataProduct: Optional[str] = None
    tenant: Optional[str] = None
    description: Optional['Description'] = None
    tags: Optional[List[str]] = None
    
    # 핵심 섹션
    schema: Optional[List['SchemaObject']] = None
    servers: Optional[List['Server']] = None
    
    # 확장 섹션 (이제 Phase 1에 포함)
    team: Optional['Team'] = None
    roles: Optional[List['Role']] = None
    slaProperties: Optional[List['SLAProperty']] = None
    support: Optional[List['Support']] = None
    price: Optional['Pricing'] = None
    
    # 메타데이터
    contractCreatedTs: Optional[str] = None
    
    # Phase 2로 연기
    # authoritativeDefinitions, customProperties, relationships

# 2. Description
class Description(BaseModel):
    purpose: Optional[str] = None
    usage: Optional[str] = None
    limitations: Optional[str] = None

# 3-5. Schema, Property, Quality (기존 유지)
class SchemaObject(BaseModel):
    id: str = Field(..., pattern="^[A-Za-z0-9_-]+$")
    name: str
    physicalName: Optional[str] = None
    physicalType: Optional[str] = "table"
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    properties: Optional[List['PropertyObject']] = None
    quality: Optional[List['QualityMetric']] = None

class PropertyObject(BaseModel):
    id: str = Field(..., pattern="^[A-Za-z0-9_-]+$")
    name: str
    logicalType: Optional[str] = None
    physicalType: Optional[str] = None
    required: Optional[bool] = None
    description: Optional[str] = None
    primaryKey: Optional[bool] = False
    examples: Optional[List[str]] = None
    classification: Optional[str] = None
    quality: Optional[List['QualityMetric']] = None
    
    # 데이터 변환 히스토리 (NEW!)
    transformSourceObjects: Optional[List[str]] = Field(None, description="Source tables/columns used in transformation")
    transformLogic: Optional[str] = Field(None, description="Transformation logic (SQL or Python code)")
    transformDescription: Optional[str] = Field(None, description="Business-friendly transformation description")

class QualityMetric(BaseModel):
    metric: str
    dimension: Optional[str] = None
    type: Optional[str] = "library"
    severity: Optional[str] = "warning"
    mustBe: Optional[Union[int, float, str]] = None
    mustBeGreaterThan: Optional[Union[int, float]] = None
    mustBeLessThan: Optional[Union[int, float]] = None
    description: Optional[str] = None

# 6. Server (간소화 버전)
class Server(BaseModel):
    server: str
    type: str
    description: Optional[str] = None
    environment: Optional[str] = None
    # 타입별 추가 필드는 **kwargs로 처리 (dict 저장)

# 7. Team (NEW - Phase 1 포함)
class TeamMember(BaseModel):
    username: str
    role: Optional[str] = None
    dateIn: Optional[str] = None
    dateOut: Optional[str] = None
    replacedByUsername: Optional[str] = None
    description: Optional[str] = None

class Team(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    members: Optional[List[TeamMember]] = None

# 8. Role (NEW - Phase 1 포함)
class Role(BaseModel):
    role: str = Field(..., description="Role name")
    access: str = Field(..., description="read, write, admin")
    firstLevelApprovers: Optional[str] = None
    secondLevelApprovers: Optional[str] = None
    description: Optional[str] = None

# 9. SLA Property (NEW - Phase 1 포함)
class SLAProperty(BaseModel):
    property: str = Field(..., description="latency, frequency, retention, etc.")
    value: Union[str, int, float]
    unit: Optional[str] = None
    element: Optional[str] = None
    driver: Optional[str] = None  # regulatory, analytics, operational

# 10. Support (NEW - Phase 1 포함)
class Support(BaseModel):
    channel: str = Field(..., description="Channel name or identifier")
    tool: Optional[str] = Field(None, description="slack, teams, email, etc.")
    url: Optional[str] = None
    description: Optional[str] = None
    scope: Optional[str] = None

# 11. Pricing (NEW - Phase 1 포함)
class Pricing(BaseModel):
    priceAmount: Optional[Union[int, float]] = None
    priceCurrency: Optional[str] = "USD"
    priceUnit: Optional[str] = None  # megabyte, gigabyte, record
```

**Phase 2로 연기**:
- Relationships, Custom Properties, Authoritative Definitions
- 35개 서버 타입별 상세 모델 (Phase 1은 generic Server + dict로 처리)

---

#### [MODIFY] [contract.py](file:///home/dwlee/governance_mcp/src/models/contract.py)

**변경 내용**:
- 기존 커스텀 `DataContract` 모델 제거 또는 deprecated로 표시
- `odcs_models.py`에서 `DataContract` import하여 재사용
- 하위 호환성을 위해 레거시 모델을 별도 클래스로 유지 가능

**마이그레이션 전략**:
```python
# 기존 모델을 LegacyDataContract로 rename
class LegacyDataContract(BaseModel):
    # ... 기존 필드

# ODCS 표준 모델 사용
from src.models.odcs_models import DataContract as ODCSDataContract
DataContract = ODCSDataContract  # Alias
```

---

### Phase 2: 데이터 분석 및 스키마 추론 서비스

데이터 파일(CSV, JSON)을 분석하여 ODCS Schema 섹션을 자동 생성합니다.

---

#### [NEW] [data_analyzer.py](file:///home/dwlee/governance_mcp/src/services/data_analyzer.py)

**목적**: 데이터 파일 분석 + **변환 히스토리 추출**

**주요 기능**:

```python
import ast
import inspect

class DataAnalyzer:
    @staticmethod
    def analyze_csv(filepath: str) -> Dict:
        """CSV 파일 분석하여 스키마 정보 추출"""
        df = pd.read_csv(filepath)
        
        properties = []
        for col_name in df.columns:
            col_data = df[col_name]
            
            # 데이터 타입 추론
            logical_type = DataAnalyzer._infer_logical_type(col_data)
            physical_type = DataAnalyzer._infer_physical_type(col_data, logical_type)
            
            # 통계 정보
            null_count = col_data.isnull().sum()
            
            # 샘플 데이터 (최대 3개)
            examples = col_data.dropna().head(3).astype(str).tolist()
            
            property_obj = {
                "id": f"{col_name}_prop",
                "name": col_name,
                "logicalType": logical_type,
                "physicalType": physical_type,
                "required": null_count == 0,
                "examples": examples,
                "quality": []
            }
            
            # Null 체크 품질 메트릭
            if null_count > 0:
                property_obj["quality"].append({
                    "metric": "nullValues",
                    "mustBe": 0,
                    "dimension": "completeness",
                    "type": "library",
                    "severity": "warning"
                })
            
            properties.append(property_obj)
        
        return {
            "id": "main_table",
            "name": Path(filepath).stem,
            "physicalType": "table",
            "properties": properties,
            "quality": [
                {
                    "metric": "rowCount",
                    "mustBe": len(df),
                    "dimension": "completeness",
                    "type": "library"
                }
            ]
        }
    
    @staticmethod
    def extract_transformation_history(script_path: str) -> Dict[str, Dict]:
        """
        데이터 변환 스크립트(fetch_data.py 등)를 분석하여 변환 히스토리 추출
        
        Returns:
            {
                "column_name": {
                    "transformSourceObjects": ["original_column", "api_field"],
                    "transformLogic": "col['name'].str.upper()",
                    "transformDescription": "이름을 대문자로 변환"
                }
            }
        """
        with open(script_path, 'r') as f:
            source_code = f.read()
        
        # Python AST로 파싱
        tree = ast.parse(source_code)
        
        transformations = {}
        
        # AST를 순회하며 변환 로직 추출
        for node in ast.walk(tree):
            # DataFrame 컬럼 변환 감지 (예: df['col'] = df['col'].str.upper())
            if isinstance(node, ast.Assign):
                # 할당문 분석
                if isinstance(node.targets[0], ast.Subscript):
                    col_name = DataAnalyzer._extract_column_name(node.targets[0])
                    transform_logic = ast.unparse(node.value)
                    
                    # 변환 설명 추론
                    description = DataAnalyzer._infer_transform_description(transform_logic)
                    
                    transformations[col_name] = {
                        "transformLogic": transform_logic,
                        "transformDescription": description,
                        "transformSourceObjects": [col_name]  # 원본 컬럼
                    }
        
        return transformations
    
    @staticmethod
    def _extract_column_name(node) -> str:
        """AST 노드에서 컬럼 이름 추출"""
        if isinstance(node.slice, ast.Constant):
            return node.slice.value
        return "unknown"
    
    @staticmethod
    def _infer_transform_description(logic: str) -> str:
        """변환 로직에서 비즈니스 설명 추론"""
        patterns = {
            ".str.upper()": "모든 문자를 대문자로 변환",
            ".str.lower()": "모든 문자를 소문자로 변환",
            ".str.replace": "특정 문자열 치환",
            ".fillna": "결측치를 특정 값으로 대체",
            ".astype": "데이터 타입 변환",
            "\\D": "숫자가 아닌 문자를 제거"
        }
        
        for pattern, description in patterns.items():
            if pattern in logic:
                return description
        
        return f"커스텀 변환: {logic}"
    
    @staticmethod
    def analyze_csv_with_history(filepath: str, script_path: Optional[str] = None) -> Dict:
        """
        CSV 분석 + 변환 히스토리 통합
        """
        # 기본 스키마 분석
        schema = DataAnalyzer.analyze_csv(filepath)
        
        # 변환 히스토리 추출 (스크립트 경로가 제공된 경우)
        if script_path and os.path.exists(script_path):
            transformations = DataAnalyzer.extract_transformation_history(script_path)
            
            # 각 컬럼에 변환 정보 추가
            for prop in schema["properties"]:
                col_name = prop["name"]
                if col_name in transformations:
                    prop.update(transformations[col_name])
        
        return schema
```

**변환 히스토리 추출 예시**:

`fetch_data.py`의 다음 코드:
```python
cleaned_df['name'] = cleaned_df['name'].str.upper()
cleaned_df['phone'] = cleaned_df['phone'].str.replace(r'\D', '', regex=True)
```

→ ODCS YAML 출력:
```yaml
properties:
  - id: name_prop
    name: name
    transformLogic: "cleaned_df['name'].str.upper()"
    transformDescription: "모든 문자를 대문자로 변환"
    transformSourceObjects: ["name"]
  
  - id: phone_prop
    name: phone
    transformLogic: "cleaned_df['phone'].str.replace(r'\\D', '', regex=True)"
    transformDescription: "숫자가 아닌 문자를 제거"
    transformSourceObjects: ["phone"]
```
    
    @staticmethod
    def _infer_logical_type(series: pd.Series) -> str:
        """Pandas dtype을 ODCS logicalType으로 변환"""
        dtype_str = str(series.dtype)
        
        if dtype_str.startswith('int'):
            return 'integer'
        elif dtype_str.startswith('float'):
            return 'decimal'
        elif dtype_str == 'bool':
            return 'boolean'
        elif dtype_str == 'datetime64':
            return 'timestamp'
        else:
            # 문자열 패턴 분석
            if series.dropna().empty:
                return 'string'
            
            sample = series.dropna().iloc[0]
            if isinstance(sample, str):
                # 날짜 패턴 체크
                if re.match(r'^\d{4}-\d{2}-\d{2}$', sample):
                    return 'date'
                if '@' in sample:
                    return 'string'  # email은 logicalType extension 필요
            
            return 'string'
    
    @staticmethod
    def _infer_physical_type(series: pd.Series, logical_type: str) -> str:
        """logicalType에 맞는 physicalType 추천"""
        if logical_type == 'integer':
            max_val = series.max() if not series.empty else 0
            if max_val < 32767:
                return 'smallint'
            elif max_val < 2147483647:
                return 'integer'
            else:
                return 'bigint'
        elif logical_type == 'string':
            max_len = series.astype(str).str.len().max()
            return f'varchar({max(max_len * 2, 255)})'  # 여유있게 설정
        elif logical_type == 'decimal':
            return 'numeric(18,2)'
        elif logical_type == 'date':
            return 'date'
        elif logical_type == 'timestamp':
            return 'timestamp'
        else:
            return 'text'
    
    @staticmethod
    def analyze_json(filepath: str) -> Dict:
        """JSON 파일 분석 (JSONLines, nested JSON 지원)"""
        # JSON 스키마 추론 로직
        pass
```

---

### Phase 3: ODCS 생성 도구 (Tools)

**Phase 1 핵심 도구** (모든 섹션 지원):

1. ✅ `analyze_data_file` - 데이터 파일 분석 (**변환 스크립트 분석 기능 포함**)
   - CSV/JSON 스키마 분석
   - **옵션: 변환 스크립트 경로 제공 시 자동으로 변환 히스토리 추출**
2. ✅ `generate_complete_odcs_interactive` - **통합 대화형 ODCS 생성** (핵심!)
   - 모든 섹션을 순차적으로 질문하며 생성
   - 변환 히스토리 자동 통합
3. ✅ `add_team_member` - 팀원 추가
4. ✅ `add_role` - 접근 권한 추가
5. ✅ `add_sla_property` - SLA 속성 추가
6. ✅ `add_support_channel` - 지원 채널 추가
7. ✅ `add_quality_rule` - 품질 규칙 추가
8. ✅ `add_server` - 서버 정보 추가
9. ✅ `validate_odcs_contract` - JSON Schema 검증

**Phase 2로 연기**:
- Relationships 관련 도구
- Custom Properties 관련 도구

---

#### 핵심 워크플로우

```
1. 사용자: "data/cleaned_users.csv 파일로 완전한 데이터 컨트랙트 만들어줘"
   ↓
2. AI Agent: analyze_data_file("data/cleaned_users.csv")
   → 스키마 자동 분석
   ↓
3. AI Agent: "이 데이터를 생성한 변환 스크립트가 있나요?"
   User: "fetch_data.py"
   ↓
4. AI Agent: extract_transformation_history("fetch_data.py")
   → 자동으로 변환 로직 추출
   📋 감지된 변환:
   - name: 대문자 변환
   - phone: 특수문자 제거
   - email: 결측치 처리
   ↓
5. AI Agent: generate_complete_odcs_interactive()
   → 섹션별 대화형 질문 시작
   
   [Fundamentals]
   AI: "컨트랙트 이름을 정해주세요"
   User: "Users Dataset"
   ...
   
   [Team]
   AI: "팀 정보를 추가하시겠습니까? (y/n)"
   User: "y"
   ...
   
   [Roles, SLA, Quality, Infrastructure, Support]
   ...
   
   ↓
6. AI Agent: validate_odcs_contract(contract_id)
   → ✅ Valid ODCS v3.1.0 Contract
   ✅ 변환 히스토리 3개 컬럼 포함
   ↓
7. 완성된 YAML 저장 및 사용자에게 제공
   - 데이터 리니지 추적 가능
   - 각 컬럼의 변환 과정 문서화
```

---

#### [MODIFY] [contract_tools.py](file:///home/dwlee/governance_mcp/src/mcp_server/tools/contract_tools.py)

**추가할 Tools**:

```python
@mcp.tool()
def analyze_data_file(filepath: str) -> str:
    """
    데이터 파일(CSV, JSON)을 분석하여 스키마 정보를 추출합니다.
    
    Args:
        filepath: 분석할 데이터 파일 경로 (절대 경로 또는 상대 경로)
    
    Returns:
        분석된 스키마 정보 (JSON 형식)
    """
    from src.services.data_analyzer import DataAnalyzer
    
    if not os.path.exists(filepath):
        return f"Error: File not found: {filepath}"
    
    ext = Path(filepath).suffix.lower()
    
    if ext == '.csv':
        schema_info = DataAnalyzer.analyze_csv(filepath)
    elif ext == '.json':
        schema_info = DataAnalyzer.analyze_json(filepath)
    else:
        return f"Error: Unsupported file type: {ext}"
    
    return json.dumps(schema_info, indent=2)


@mcp.tool()
def create_odcs_fundamentals(
    contract_id: str,
    name: str,
    version: str = "1.0.0",
    status: str = "draft",
    domain: Optional[str] = None,
    data_product: Optional[str] = None,
    description_purpose: Optional[str] = None,
    description_usage: Optional[str] = None,
    description_limitations: Optional[str] = None,
    tags: Optional[List[str]] = None
) -> str:
    """
    ODCS 데이터 컨트랙트의 기본 정보(Fundamentals) 섹션을 생성합니다.
    
    Args:
        contract_id: 고유 식별자 (UUID 권장)
        name: 데이터 컨트랙트 이름
        version: 버전 (semantic versioning)
        status: 상태 (proposed, draft, active, deprecated, retired)
        domain: 논리적 데이터 도메인
        data_product: 데이터 프로덕트 이름
        description_purpose: 목적 설명
        description_usage: 사용 방법
        description_limitations: 제한사항
        tags: 태그 목록
    
    Returns:
        생성된 기본 정보 섹션 (YAML)
    """
    from src.services.odcs_builder import ODCSBuilder
    
    fundamentals = ODCSBuilder.create_fundamentals(
        contract_id=contract_id,
        name=name,
        version=version,
        status=status,
        domain=domain,
        data_product=data_product,
        description_purpose=description_purpose,
        description_usage=description_usage,
        description_limitations=description_limitations,
        tags=tags or []
    )
    
    return yaml.dump(fundamentals, allow_unicode=True, sort_keys=False)


@mcp.tool()
def add_odcs_schema_from_data(
    contract_id: str,
    data_filepath: str,
    schema_name: Optional[str] = None,
    physical_type: str = "table"
) -> str:
    """
    데이터 파일을 분석하여 ODCS Schema 섹션을 자동 생성하고 기존 컨트랙트에 추가합니다.
    
    Args:
        contract_id: 추가할 컨트랙트 ID
        data_filepath: 분석할 데이터 파일 경로
        schema_name: 스키마 이름 (미지정시 파일명 사용)
        physical_type: 물리적 타입 (table, view, stream 등)
    
    Returns:
        업데이트된 컨트랙트 YAML
    """
    from src.services.odcs_builder import ODCSBuilder
    from src.services.data_analyzer import DataAnalyzer
    
    # 데이터 파일 분석
    if data_filepath.endswith('.csv'):
        schema_info = DataAnalyzer.analyze_csv(data_filepath)
    else:
        return "Error: Only CSV files are currently supported"
    
    # 기존 컨트랙트 로드
    contract = ODCSBuilder.load_contract(contract_id)
    
    # 스키마 추가
    if schema_name:
        schema_info["name"] = schema_name
        schema_info["id"] = f"{schema_name}_obj"
    
    if "schema" not in contract:
        contract["schema"] = []
    
    contract["schema"].append(schema_info)
    
    # 저장
    ODCSBuilder.save_contract(contract_id, contract)
    
    return yaml.dump(contract, allow_unicode=True, sort_keys=False)


@mcp.tool()
def add_odcs_server(
    contract_id: str,
    server_name: str,
    server_type: str,
    **server_config
) -> str:
    """
    ODCS Servers 섹션에 서버 정보를 추가합니다.
    
    Args:
        contract_id: 컨트랙트 ID
        server_name: 서버 이름
        server_type: 서버 타입 (postgres, bigquery, s3, kafka 등)
        **server_config: 서버 타입별 설정 (host, port, database 등)
    
    Returns:
        업데이트된 컨트랙트 YAML
    
    Examples:
        # PostgreSQL
        add_odcs_server("my-contract", "my-db", "postgres", 
                       host="localhost", port=5432, database="mydb", schema="public")
        
        # BigQuery
        add_odcs_server("my-contract", "bq-prod", "bigquery",
                       project="my-project", dataset="my_dataset")
    """
    from src.services.odcs_builder import ODCSBuilder
    
    contract = ODCSBuilder.load_contract(contract_id)
    
    server_obj = {
        "server": server_name,
        "type": server_type,
        **server_config
    }
    
    if "servers" not in contract:
        contract["servers"] = []
    
    contract["servers"].append(server_obj)
    
    ODCSBuilder.save_contract(contract_id, contract)
    return yaml.dump(contract, allow_unicode=True, sort_keys=False)


@mcp.tool()
def add_odcs_team_member(
    contract_id: str,
    username: str,
    role: str,
    date_in: Optional[str] = None,
    description: Optional[str] = None
) -> str:
    """
    ODCS Team 섹션에 팀원을 추가합니다.
    
    Args:
        contract_id: 컨트랙트 ID
        username: 사용자명
        role: 역할 (Owner, Data Scientist, Data Engineer 등)
        date_in: 합류 날짜 (YYYY-MM-DD)
        description: 역할 설명
    
    Returns:
        업데이트된 컨트랙트 YAML
    """
    from src.services.odcs_builder import ODCSBuilder
    
    contract = ODCSBuilder.load_contract(contract_id)
    
    if "team" not in contract:
        contract["team"] = {"members": []}
    elif "members" not in contract["team"]:
        contract["team"]["members"] = []
    
    member = {
        "username": username,
        "role": role
    }
    if date_in:
        member["dateIn"] = date_in
    if description:
        member["description"] = description
    
    contract["team"]["members"].append(member)
    
    ODCSBuilder.save_contract(contract_id, contract)
    return yaml.dump(contract, allow_unicode=True, sort_keys=False)


@mcp.tool()
def add_odcs_sla(
    contract_id: str,
    property_name: str,
    value: Union[str, int, float],
    unit: Optional[str] = None,
    element: Optional[str] = None
) -> str:
    """
    ODCS SLA Properties를 추가합니다.
    
    Args:
        contract_id: 컨트랙트 ID
        property_name: SLA 속성 (latency, frequency, retention, generalAvailability 등)
        value: 속성 값
        unit: 단위 (d=일, h=시간, y=년 등)
        element: 적용 대상 요소 (table.column 형식)
    
    Returns:
        업데이트된 컨트랙트 YAML
    """
    from src.services.odcs_builder import ODCSBuilder
    
    contract = ODCSBuilder.load_contract(contract_id)
    
    if "slaProperties" not in contract:
        contract["slaProperties"] = []
    
    sla = {
        "property": property_name,
        "value": value
    }
    if unit:
        sla["unit"] = unit
    if element:
        sla["element"] = element
    
    contract["slaProperties"].append(sla)
    
    ODCSBuilder.save_contract(contract_id, contract)
    return yaml.dump(contract, allow_unicode=True, sort_keys=False)


@mcp.tool()
def validate_odcs_contract(contract_id: str) -> str:
    """
    ODCS 컨트랙트가 JSON Schema에 대해 유효한지 검증합니다.
    
    Args:
        contract_id: 검증할 컨트랙트 ID
    
    Returns:
        검증 결과 (성공 또는 오류 메시지)
    """
    from src.services.odcs_validator import ODCSValidator
    
    return ODCSValidator.validate(contract_id)


@mcp.tool()
def generate_complete_odcs_from_data(
    data_filepath: str,
    contract_name: str,
    domain: Optional[str] = None,
    interactive: bool = False
) -> str:
    """
    데이터 파일을 기반으로 완전한 ODCS YAML을 생성합니다.
    
    Args:
        data_filepath: 데이터 파일 경로
        contract_name: 컨트랙트 이름
        domain: 데이터 도메인
        interactive: True이면 대화형 모드 (추가 정보 입력 안내)
    
    Returns:
        생성된 ODCS YAML 또는 대화형 프롬프트
    """
    from src.services.odcs_generator import ODCSGenerator
    
    if interactive:
        return ODCSGenerator.generate_interactive(data_filepath, contract_name, domain)
    else:
        return ODCSGenerator.generate_auto(data_filepath, contract_name, domain)
```

---

### Phase 4: ODCS 빌더 및 검증 서비스

---

#### [NEW] [odcs_builder.py](file:///home/dwlee/governance_mcp/src/services/odcs_builder.py)

**목적**: ODCS 컨트랙트를 단계별로 생성하고 관리하는 유틸리티

```python
class ODCSBuilder:
    @staticmethod
    def create_fundamentals(**kwargs) -> Dict:
        """기본 정보 섹션 생성"""
        # 구현 생략
        pass
    
    @staticmethod
    def load_contract(contract_id: str) -> Dict:
        """컨트랙트 로드"""
        pass
    
    @staticmethod
    def save_contract(contract_id: str, contract: Dict):
        """컨트랙트 저장"""
        pass
```

---

#### [NEW] [odcs_validator.py](file:///home/dwlee/governance_mcp/src/services/odcs_validator.py)

**목적**: ODCS JSON Schema 기반 유효성 검증

```python
import jsonschema

class ODCSValidator:
    SCHEMA_PATH = "open-data-contract-standard/schema/odcs-json-schema-latest.json"
    
    @classmethod
    def validate(cls, contract_id: str) -> str:
        """컨트랙트를 JSON Schema로 검증"""
        contract = ODCSBuilder.load_contract(contract_id)
        
        with open(cls.SCHEMA_PATH, 'r') as f:
            schema = json.load(f)
        
        try:
            jsonschema.validate(instance=contract, schema=schema)
            return "✅ Valid ODCS v3.1.0 Contract"
        except jsonschema.ValidationError as e:
            return f"❌ Validation Error: {e.message}\nPath: {'.'.join(str(p) for p in e.path)}"
```

---

#### [NEW] [odcs_generator.py](file:///home/dwlee/governance_mcp/src/services/odcs_generator.py)

**목적**: 완전 자동 또는 대화형 ODCS 생성

```python
class ODCSGenerator:
    @staticmethod
    def generate_auto(data_filepath: str, contract_name: str, domain: str) -> str:
        """데이터 파일로부터 자동으로 ODCS 생성"""
        import uuid
        from datetime import datetime
        
        # 1. 기본 정보
        contract_id = str(uuid.uuid4())
        contract = {
            "version": "1.0.0",
            "kind": "DataContract",
            "apiVersion": "v3.1.0",
            "id": contract_id,
            "name": contract_name,
            "status": "draft",
            "contractCreatedTs": datetime.utcnow().isoformat() + "Z"
        }
        
        if domain:
            contract["domain"] = domain
        
        # 2. 스키마 분석
        if data_filepath.endswith('.csv'):
            schema_info = DataAnalyzer.analyze_csv(data_filepath)
            contract["schema"] = [schema_info]
        
        # 3. 기본 서버 정보 (로컬 파일)
        contract["servers"] = [{
            "server": "local-file",
            "type": "local",
            "location": f"file://{os.path.abspath(data_filepath)}"
        }]
        
        # 4. 저장
        ODCSBuilder.save_contract(contract_id, contract)
        
        return yaml.dump(contract, allow_unicode=True, sort_keys=False)
    
    @staticmethod
    def generate_interactive(data_filepath: str, contract_name: str, domain: str) -> str:
        """대화형 가이드 메시지 반환"""
        # 기본 컨트랙트 생성
        yaml_content = ODCSGenerator.generate_auto(data_filepath, contract_name, domain)
        
        return f"""
✅ 기본 ODCS 컨트랙트가 생성되었습니다!

{yaml_content}

📋 다음 정보를 추가하시겠습니까?

1. **Team 정보**: 데이터 소유자 및 팀원 추가
   - 도구: `add_odcs_team_member`
   
2. **SLA 설정**: 데이터 가용성, 지연시간, 보관기간 등
   - 도구: `add_odcs_sla`
   
3. **품질 메트릭**: 추가 데이터 품질 규칙
   - 현재 자동으로 null 체크가 추가되었습니다
   
4. **서버 정보**: 실제 데이터베이스 연결 정보
   - 도구: `add_odcs_server`
   
5. **가격 정보**: 데이터 사용 비용
   
필요한 항목이 있으면 해당 도구를 사용해주세요!
"""
```

---

### Phase 5: Resources 및 Prompts

---

#### [MODIFY] [contract_resources.py](file:///home/dwlee/governance_mcp/src/mcp_server/resources/contract_resources.py)

**추가 리소스**:

```python
@mcp.resource("odcs-schema://latest")
def get_odcs_schema() -> str:
    """ODCS v3.1.0 JSON Schema 조회"""
    with open("open-data-contract-standard/schema/odcs-json-schema-latest.json") as f:
        return f.read()

@mcp.resource("odcs-examples://{example_name}")
def get_odcs_example(example_name: str) -> str:
    """ODCS 예제 파일 조회 (full-example, postgresql-adventureworks 등)"""
    example_path = f"open-data-contract-standard/docs/examples/all/{example_name}.odcs.yaml"
    if os.path.exists(example_path):
        with open(example_path) as f:
            return f.read()
    return f"Example '{example_name}' not found"
```

---

#### [MODIFY] [contract_prompts.py](file:///home/dwlee/governance_mcp/src/mcp_server/prompts/contract_prompts.py)

**새로운 프롬프트**:

```python
@mcp.prompt()
def guide_odcs_creation(data_filepath: str) -> str:
    """ODCS 생성 가이드 프롬프트"""
    return f"""
당신은 ODCS (Open Data Contract Standard) v3.1.0 전문가입니다.

사용자가 데이터 파일 `{data_filepath}`에 대한 데이터 컨트랙트를 작성하려고 합니다.

다음 단계로 안내해주세요:

1. **데이터 분석**: `analyze_data_file` 도구로 스키마 정보 파악
2. **기본 정보 수집**: 
   - 컨트랙트 이름, 도메인, 목적
   - 데이터 프로덕트(해당하는 경우)
3. **자동 생성 또는 단계별 생성 선택**:
   - 빠른 생성: `generate_complete_odcs_from_data`
   - 상세 생성: `create_odcs_fundamentals` → `add_odcs_schema_from_data` → ...
4. **추가 정보 입력**:
   - 팀원 정보
   - SLA 요구사항
   - 서버/인프라 정보
5. **검증**: `validate_odcs_contract`로 최종 확인

사용자와 대화하며 필요한 정보를 수집하고, 적절한 도구를 순서대로 호출하여 완성도 높은 ODCS 를 작성하세요.
"""

@mcp.prompt()
def explain_odcs_section(section_name: str) -> str:
    """ODCS 섹션 설명 프롬프트"""
    descriptions = {
        "fundamentals": "기본 정보: version, id, name, status, domain, description 등",
        "schema": "데이터 스키마: 테이블, 컬럼, 데이터 타입, 관계, 파티션 정보",
        "servers": "인프라: 데이터가 저장된 서버/플랫폼 정보",
        "team": "팀 정보: 데이터 소유자, 담당자, 역할",
        "roles": "접근 권한: 역할별 read/write 권한 및 승인자",
        "slaProperties": "SLA: latency, frequency, retention, availability",
        "quality": "품질 메트릭: rowCount, nullValues, uniqueness 등",
        "support": "지원 채널: Slack, Teams, Email 등",
        "price": "가격 정보: 데이터 사용 비용",
        # ... 추가
    }
    
    return f"ODCS {section_name} 섹션: {descriptions.get(section_name, '정보 없음')}"
```

---

### Phase 6: 의존성 추가

---

#### [MODIFY] [pyproject.toml](file:///home/dwlee/governance_mcp/pyproject.toml)

```toml
[project]
dependencies = [
    "fastmcp>=0.3.0",
    "pydantic>=2.0.0",
    "pyyaml>=6.0.0",
    "pandas>=2.0.0",       # 데이터 분석
    "jsonschema>=4.0.0",   # ODCS 검증
]
```

---

## Verification Plan

### Automated Tests

#### 1. 유닛 테스트

**파일**: `tests/test_data_analyzer.py`

```bash
# 테스트 실행
uv run pytest tests/test_data_analyzer.py -v
```

**테스트 내용**:
- `test_analyze_csv_basic`: CSV 파일 분석 기본 동작
- `test_infer_types`: 데이터 타입 추론 정확성
- `test_null_detection`: Null 값 감지 및 품질 메트릭 생성

#### 2. ODCS 검증 테스트

**파일**: `tests/test_odcs_validator.py`

```bash
uv run pytest tests/test_odcs_validator.py -v
```

**테스트 내용**:
- `test_validate_full_example`: ODCS 공식 예제 검증
- `test_validate_generated`: 자동 생성된 컨트랙트 검증
- `test_invalid_contract`: 잘못된 컨트랙트 감지

#### 3. 통합 테스트

**파일**: `tests/test_odcs_generation.py`

```bash
uv run pytest tests/test_odcs_generation.py -v
```

**테스트 내용**:
- `test_generate_from_csv`: CSV → ODCS YAML 전체 플로우
- `test_add_team_and_sla`: 단계별 빌딩 플로우

---

### Manual Verification

#### 1. MCP 서버 실행 및 테스트

```bash
# 1. MCP 서버 시작
uv run python -m src.main

# 2. 별도 터미널에서 agent.py로 테스트
uv run python agent.py
```

**테스트 시나리오** (agent.py에서 LLM에게 요청):

```
"data/cleaned_users.csv 파일을 분석해서 ODCS 데이터 컨트랙트를 생성해줘. 
컨트랙트 이름은 'Users Dataset'이고, 도메인은 'user_management'로 설정해줘."
```

**예상 결과**:
1. `analyze_data_file` 도구 호출
2. `generate_complete_odcs_from_data` 또는 단계별 도구 호출
3. ODCS YAML 생성 및 검증
4. `contracts/` 디렉토리에 YAML 파일 저장

#### 2. ODCS 예제와 비교 검증

```bash
# 생성된 YAML과 공식 예제 비교
diff contracts/users-dataset.yaml open-data-contract-standard/docs/examples/all/full-example.odcs.yaml
```

**확인 사항**:
- 필수 필드 존재 여부 (version, kind, apiVersion, id, status)
- 스키마 섹션의 properties 구조
- JSON Schema 검증 통과 여부

#### 3. 다양한 데이터 소스 테스트

**테스트할 파일**:
- CSV 파일 (현재: `data/cleaned_users.csv`)
- JSON 파일 (추가 예정)
- 다양한 데이터 타입 (정수, 문자열, 날짜, 불린)

---

## Implementation Sequence (Phase 1 - 완전한 컨트랙트 생성)

1. **Day 1-3: ODCS 데이터 모델 (전체 섹션)**
   - `odcs_models.py` 작성 (Fundamentals, Schema, Quality, Servers, Team, Roles, SLA, Support, Pricing)
   - 기존 `contract.py` 마이그레이션
   - Pydantic 모델 유닛 테스트

2. **Day 4-5: 데이터 분석 서비스**
   - `data_analyzer.py` 구현 (CSV 파일 분석)
   - 타입 추론 로직
   - 분석 결과 검증 테스트

3. **Day 6-9: 핵심 MCP Tools (확장)**
   - `analyze_data_file` 구현
   - **`generate_complete_odcs_interactive`** 구현 (핵심 - 대화형 질문 엔진)
     - Fundamentals 섹션 질문
     - Team 섹션 질문
     - Roles 섹션 질문
     - SLA 섹션 질문
     - Quality 섹션 질문
     - Infrastructure 섹션 질문
     - Support 섹션 질문
   - `add_team_member`, `add_role`, `add_sla_property` 등 개별 도구
   - `validate_odcs_contract` 구현
   
4. **Day 10-11: 빌더 및 검증 서비스**
   - `odcs_builder.py` 구현 (load/save/create)
   - `odcs_validator.py` 구현 (JSON Schema 검증)
   - `odcs_interactive_generator.py` 구현 (대화형 질문 로직)

5. **Day 12-14: 통합 테스트 및 문서화**
   - End-to-end 테스트 (CSV → 대화형 질문 → 완전한 YAML → 검증)
   - 다양한 시나리오 테스트
   - README 및 사용 가이드 작성
   - Walkthrough 생성

**예상 총 소요 시간**: 14일 (2주)

**Phase 2 일정** (별도 계획):
- Relationships, Custom Properties, Authoritative Definitions (5-7일)

---

## Future Enhancements

1. **데이터 소스 확장**
   - Parquet, Avro, ORC 파일 지원
   - Database Direct Connection (PostgreSQL, BigQuery, Snowflake)
   - API 엔드포인트 스키마 추출

2. **AI 기반 자동 완성**
   - 컬럼 설명 자동 생성 (LLM 활용)
   - 비즈니스 용어 매핑
   - 데이터 lineage 자동 추적

3. **UI 대시보드**
   - 웹 기반 ODCS 편집기
   - 시각적 스키마 다이어그램
   - 버전 관리 및 diff 뷰

4. **Catalog 통합**
   - DataHub, Amundsen 연동
   - dbt 메타데이터 import
   - Git 기반 버전 관리
