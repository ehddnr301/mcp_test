# ODCS 대화형 질문 가이드

## 개요

AI Agent가 사용자와 대화하며 완전한 ODCS 컨트랙트를 생성하기 위한 질문 리스트입니다.  
각 섹션은 **선택적**이지만, 사용자가 원하면 최대한 상세하게 입력할 수 있도록 안내합니다.

---

## Section 1: Fundamentals (필수)

### 자동 생성 항목
- `version`: "1.0.0" (기본값)
- `kind`: "DataContract" (고정)
- `apiVersion`: "v3.1.0" (고정)
- `id`: UUID 자동 생성
- `status`: "draft" (기본값)

### 질문 항목

**Q1. 컨트랙트 이름**
```
이 데이터 컨트랙트의 이름을 정해주세요. 
예: "Users Dataset", "Customer Transactions", "Product Catalog"
```
→ `name` 필드

**Q2. 데이터 도메인**
```
이 데이터가 속한 논리적 도메인을 알려주세요. 
예: "customer_data", "sales", "marketing", "finance"
```
→ `domain` 필드

**Q3. 데이터 프로덕트** (선택)
```
이 데이터가 속한 데이터 프로덕트가 있나요? 
예: "Customer 360", "Sales Analytics Platform"
(없으면 Enter)
```
→ `dataProduct` 필드

**Q4. 설명 - 목적**
```
이 데이터의 주요 목적을 설명해주세요.
예: "고객 행동 분석 및 개인화된 마케팅 캠페인 실행"
```
→ `description.purpose` 필드

**Q5. 설명 - 사용법** (선택)
```
이 데이터를 어떻게 사용해야 하나요?
예: "BI 도구에서 주간 리포트 생성 시 사용. Python Pandas로 분석 가능"
(없으면 Enter)
```
→ `description.usage` 필드

**Q6. 설명 - 제한사항** (선택)
```
이 데이터의 제한사항이나 주의사항이 있나요?
예: "실시간 데이터가 아님. 매일 오전 9시에 업데이트됨"
(없으면 Enter)
```
→ `description.limitations` 필드

**Q7. 태그** (선택)
```
이 데이터를 분류할 태그를 추가하시겠습니까? (쉼표로 구분)
예: customer, pii, marketing
(없으면 Enter)
```
→ `tags` 필드

**Q8. 데이터 변환 스크립트** (선택)
```
이 데이터를 생성하는 변환 스크립트가 있나요?
(예: fetch_data.py, etl_script.py)
→ 스크립트 경로를 입력하면 자동으로 변환 히스토리를 추출합니다.
(없으면 Enter)
```
→ 각 컬럼의 `transformLogic`, `transformDescription`, `transformSourceObjects` 필드 자동 생성

**자동 추출되는 변환 정보 예시**:
```yaml
# fetch_data.py 분석 결과
properties:
  - name: name
    transformLogic: "cleaned_df['name'].str.upper()"
    transformDescription: "모든 문자를 대문자로 변환"
    transformSourceObjects: ["name"]
  
  - name: phone
    transformLogic: "cleaned_df['phone'].str.replace(r'\\D', '', regex=True)"
    transformDescription: "숫자가 아닌 문자를 제거"
    transformSourceObjects: ["phone"]
  
  - name: email
    transformLogic: "cleaned_df['email'].fillna('N/A')"
    transformDescription: "결측치를 특정 값으로 대체"
    transformSourceObjects: ["email"]
```

---

## Section 2: Team (선택)

```
📋 팀 정보를 추가하시겠습니까? (y/n)
```

→ **Yes인 경우**:

**Q1. 팀 이름** (선택)
```
팀 이름을 입력해주세요.
예: "Data Engineering Team", "Customer Insights Team"
(없으면 Enter)
```

**Q2. 팀 설명** (선택)
```
팀에 대한 간단한 설명을 입력해주세요.
(없으면 Enter)
```

**Q3. 팀원 추가**
```
팀원을 추가하시겠습니까? (y/n)
```

→ **Yes인 경우, 반복**:

```
팀원 정보:
- 사용자명: [필수]
- 역할: (예: "Owner", "Data Engineer", "Data Scientist")
- 합류 날짜: (YYYY-MM-DD 형식, 예: 2024-01-15)
- 퇴사 날짜: (YYYY-MM-DD, 없으면 Enter)
- 설명: (예: "데이터 품질 담당", 없으면 Enter)

팀원을 더 추가하시겠습니까? (y/n)
```

→ `team.members[]` 필드

---

## Section 3: Roles (접근 권한) (선택)

```
🔐 접근 권한(Roles)을 정의하시겠습니까? (y/n)
```

→ **Yes인 경우, 반복**:

```
역할 정보:
- 역할 이름: [필수] (예: "data_analyst_read", "ml_engineer_write")
- 접근 레벨: [필수] read / write / admin
- 1차 승인자: (예: "Reporting Manager", 없으면 Enter)
- 2차 승인자: (예: "Data Governance Lead", 없으면 Enter)
- 설명: (없으면 Enter)

역할을 더 추가하시겠습니까? (y/n)
```

→ `roles[]` 필드

---

## Section 4: SLA Properties (서비스 수준 계약) (선택)

```
⏱️ SLA를 정의하시겠습니까? (y/n)
```

→ **Yes인 경우, 각 속성별 질문**:

### SLA 주요 속성

**Latency (지연시간)**
```
데이터 업데이트 지연시간을 설정하시겠습니까? (y/n)
→ 값: (숫자, 예: 4)
→ 단위: (d=일, h=시간, m=분, 예: d)
```

**Frequency (업데이트 주기)**
```
데이터 업데이트 주기를 설정하시겠습니까? (y/n)
→ 값: (숫자, 예: 1)
→ 단위: (d=일, h=시간, w=주, 예: d)
```

**Retention (보관기간)**
```
데이터 보관기간을 설정하시겠습니까? (y/n)
→ 값: (숫자, 예: 3)
→ 단위: (y=년, m=월, d=일, 예: y)
```

**General Availability (가용 시작일)**
```
데이터 일반 가용 시작일을 입력하세요. (ISO 8601 형식)
예: 2024-01-15T09:00:00+09:00
(없으면 Enter)
```

**Time of Availability (가용 시간)**
```
데이터 가용 시간대를 입력하세요.
예: 09:00-18:00 (KST)
(없으면 Enter)
```

→ `slaProperties[]` 필드

---

## Section 5: Data Quality (추가 품질 규칙) (선택)

자동 생성된 품질 메트릭 외에 추가 규칙을 정의합니다.

```
📊 추가 데이터 품질 규칙을 정의하시겠습니까? (y/n)
```

→ **Yes인 경우, 반복**:

**테이블 레벨 품질 규칙**
```
품질 규칙:
- 메트릭 종류: (rowCount, freshness, schema_change, custom)
- 조건: (mustBe / mustBeGreaterThan / mustBeLessThan)
- 값: (숫자 또는 문자열)
- 차원: (completeness, accuracy, validity, consistency, uniqueness)
- 심각도: (error, warning, info)
- 설명: (규칙에 대한 설명)

규칙을 더 추가하시겠습니까? (y/n)
```

**컬럼 레벨 품질 규칙**
```
특정 컬럼에 대한 품질 규칙을 추가하시겠습니까? (y/n)
→ 컬럼 이름: [선택]
→ (위와 동일한 메트릭 입력)
```

→ `schema[].quality[]` 또는 `schema[].properties[].quality[]` 필드

---

## Section 6: Infrastructure (서버 정보) (선택)

자동 생성된 로컬 파일 서버 외에 실제 서버 정보를 추가합니다.

```
🖥️ 실제 서버/인프라 정보를 추가하시겠습니까? (y/n)
```

→ **Yes인 경우**:

**서버 타입 선택**
```
서버 타입을 선택하세요:
1. PostgreSQL
2. MySQL
3. BigQuery
4. Snowflake
5. S3
6. Kafka
7. 기타 (직접 입력)
```

**타입별 세부 정보** (예: PostgreSQL)
```
PostgreSQL 서버 정보:
- 서버 이름: [필수] (예: "production-db")
- Host: [필수] (예: "db.example.com")
- Port: [필수] (예: 5432)
- Database: [필수] (예: "customer_db")
- Schema: [필수] (예: "public")
- 환경: (prod, staging, dev)
- 설명: (선택)

서버를 더 추가하시겠습니까? (y/n)
```

→ `servers[]` 필드

---

## Section 7: Support (지원 채널) (선택)

```
💬 지원 채널을 추가하시겠습니까? (y/n)
```

→ **Yes인 경우, 반복**:

```
지원 채널 정보:
- 채널 이름: [필수] (예: "#data-support", "data-eng-team")
- 도구: (slack, teams, email, jira, confluence)
- URL: (예: "https://example.slack.com/archives/C123456", 없으면 Enter)
- 설명: (예: "데이터 품질 이슈 문의", 없으면 Enter)
- 범위: (issues, questions, general, 없으면 Enter)

채널을 더 추가하시겠습니까? (y/n)
```

→ `support[]` 필드

---

## Section 8: Pricing (가격 정보) (선택)

```
💰 데이터 가격 정보를 추가하시겠습니까? (y/n)
```

→ **Yes인 경우**:

```
가격 정보:
- 금액: (숫자, 예: 9.95)
- 통화: (USD, KRW, EUR 등, 기본값: USD)
- 단위: (megabyte, gigabyte, record, query 등)
```

→ `price` 필드

---

## 워크플로우 예시

```
AI: 데이터 파일을 분석했습니다! 5개 컬럼이 있네요.
    기본 정보부터 입력해주세요.

[Fundamentals 섹션 질문]
AI: 컨트랙트 이름을 정해주세요.
User: Users Dataset

AI: 데이터 도메인을 알려주세요.
User: customer_data

AI: 이 데이터의 주요 목적을 설명해주세요.
User: 고객 분석 및 마케팅 캠페인

[자동 생성]
AI: ✅ 기본 컨트랙트가 생성되었습니다!

[Team 섹션]
AI: 📋 팀 정보를 추가하시겠습니까? (y/n)
User: y

AI: 팀 이름을 입력해주세요.
User: Data Engineering Team

AI: 팀원을 추가하시겠습니까? (y/n)
User: y

AI: 팀원 정보를 입력해주세요.
    사용자명:
User: john.doe

AI: 역할:
User: Owner

AI: 합류 날짜: (YYYY-MM-DD)
User: 2024-01-01

AI: 팀원을 더 추가하시겠습니까? (y/n)
User: n

[Roles 섹션]
AI: 🔐 접근 권한을 정의하시겠습니까? (y/n)
User: y
...

[최종]
AI: ✅ 완전한 ODCS 컨트랙트가 생성되었습니다!
    검증 중...
    ✅ Valid ODCS v3.1.0 Contract
    
    저장 위치: contracts/users-dataset.yaml
```

---

## AI Agent 구현 가이드

### 대화 흐름 관리

1. **순차적 질문**: 한 섹션씩 순서대로 진행
2. **컨텍스트 유지**: 이전 답변 기억
3. **기본값 제공**: 선택 항목은 Skip 가능 안내
4. **예시 제공**: 어려운 항목은 예시 포함
5. **진행상황 표시**: 현재 어느 섹션인지 명시

### 응답 검증

- 필수 항목 누락 시 재질문
- 형식 오류 시 수정 요청 (날짜, 숫자 등)
- 잘못된 enum 값 시 옵션 재안내

### 사용자 경험

- **간결한 질문**: 한 번에 하나씩
- **진행률 표시**: "5/8 섹션 완료"
- **언제든 종료 가능**: "stop" 입력 시 현재까지 저장
- **수정 가능**: 생성 후 특정 섹션만 재입력 가능
