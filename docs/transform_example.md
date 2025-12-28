# fetch_data.py 변환 히스토리 → ODCS YAML 예시

## 원본 코드 (fetch_data.py)

```python
# (1) 필요한 컬럼만 선택
cleaned_df = df[['id', 'name', 'username', 'email', 'phone']].copy()

# (2) 데이터 변환: 이름(name)을 모두 대문자로 변경
cleaned_df['name'] = cleaned_df['name'].str.upper()

# (3) 데이터 정제: 전화번호에서 특수문자 제거하고 숫자만 남기기
cleaned_df['phone'] = cleaned_df['phone'].str.replace(r'\D', '', regex=True)

# (4) 결측치 처리: 만약 이메일이 비어있다면 'N/A'로 채우기
cleaned_df['email'] = cleaned_df['email'].fillna('N/A')

# (5) 필터링: ID가 5 이하인 데이터만 추출
cleaned_df = cleaned_df[cleaned_df['id'] <= 5]
```

---

## 생성되는 ODCS YAML (변환 히스토리 포함)

```yaml
version: "1.0.0"
kind: DataContract
apiVersion: v3.1.0
id: "abc-123-def-456"
name: "Users Dataset"
status: draft
domain: customer_data

description:
  purpose: "고객 분석 및 마케팅 캠페인"
  usage: "BI 도구에서 주간 리포트 생성"
  limitations: "JSONPlaceholder API에서 추출한 샘플 데이터. ID 5 이하만 포함"

schema:
  - id: cleaned_users
    name: cleaned_users
    physicalType: table
    description: "JSONPlaceholder API에서 가져온 사용자 데이터 (클렌징됨)"
    
    properties:
      # 1. ID (변환 없음)
      - id: id_prop
        name: id
        logicalType: integer
        physicalType: integer
        required: true
        primaryKey: true
        description: "사용자 고유 식별자"
        examples: ["1", "2", "3"]
      
      # 2. Name (대문자 변환)
      - id: name_prop
        name: name
        logicalType: string
        physicalType: varchar(255)
        required: true
        description: "사용자 이름 (대문자 변환됨)"
        examples: ["LEANNE GRAHAM", "ERVIN HOWELL", "CLEMENTINE BAUCH"]
        
        # 🔥 변환 히스토리
        transformSourceObjects: ["name"]
        transformLogic: "cleaned_df['name'].str.upper()"
        transformDescription: "모든 문자를 대문자로 변환"
      
      # 3. Username (변환 없음)
      - id: username_prop
        name: username
        logicalType: string
        physicalType: varchar(255)
        required: true
        description: "사용자 아이디"
        examples: ["Bret", "Antonette", "Samantha"]
      
      # 4. Email (결측치 처리)
      - id: email_prop
        name: email
        logicalType: string
        physicalType: varchar(255)
        required: true
        classification: restricted
        description: "사용자 이메일 (결측치는 'N/A'로 대체)"
        examples: ["Sincere@april.biz", "Shanna@melissa.tv"]
        
        # 🔥 변환 히스토리
        transformSourceObjects: ["email"]
        transformLogic: "cleaned_df['email'].fillna('N/A')"
        transformDescription: "결측치를 특정 값으로 대체"
      
      # 5. Phone (특수문자 제거)
      - id: phone_prop
        name: phone
        logicalType: string
        physicalType: varchar(255)
        required: true
        description: "전화번호 (숫자만 포함)"
        examples: ["1770736803156442", "010692659309125"]
        
        # 🔥 변환 히스토리
        transformSourceObjects: ["phone"]
        transformLogic: "cleaned_df['phone'].str.replace(r'\\D', '', regex=True)"
        transformDescription: "숫자가 아닌 문자를 제거"
    
    quality:
      - metric: rowCount
        mustBe: 5
        dimension: completeness
        type: library
        description: "ID 5 이하 필터링 결과"

servers:
  - server: jsonplaceholder-api
    type: api
    description: "JSONPlaceholder 테스트 API"
    environment: dev
    location: "https://jsonplaceholder.typicode.com/users"
  
  - server: local-file
    type: local
    description: "로컬 CSV 파일"
    environment: dev
    location: "file:///home/dwlee/governance_mcp/data/cleaned_users.csv"

team:
  members:
    - username: john.doe
      role: Owner
      dateIn: "2024-01-01"

contractCreatedTs: "2025-12-28T22:55:00+09:00"
```

---

## 핵심 포인트

### 1. 데이터 리니지 추적
- `transformSourceObjects`: 원본 데이터 출처
- `transformLogic`: 실제 변환 코드
- `transformDescription`: 비즈니스 친화적 설명

### 2. 자동 추출
AI Agent가 `fetch_data.py`를 AST로 파싱하여 자동으로:
- 컬럼별 변환 로직 감지
- 변환 유형 분류 (대문자 변환, 정규식, fillna 등)
- 한국어 설명 자동 생성

### 3. 수동 보완 가능
자동 추출된 정보를 사용자가 대화형으로 수정/보완:
```
AI: "name 컬럼에 대문자 변환이 감지되었습니다. 설명을 수정하시겠습니까?"
User: "네, '마케팅 캠페인 시스템과의 통합을 위해 대문자로 정규화'로 변경해주세요"
```

### 4. 복잡한 변환도 지원
- SQL 쿼리 (데이터베이스에서 가져온 경우)
- Spark/Pandas 변환 로직
- dbt 모델 참조
