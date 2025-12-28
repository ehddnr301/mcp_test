ODCS MCP 서버 MVP 워크플로우
사용자 시나리오: CSV 파일로부터 ODCS 자동 생성
1단계: 데이터 파일 준비
# 현재 상태: data/cleaned_users.csv가 이미 존재
# (fetch_data.py로 생성됨)
2단계: AI Agent와 대화 시작
사용자 요청:

"data/cleaned_users.csv 파일을 분석해서 ODCS 데이터 컨트랙트를 만들어줘"
3단계: AI Agent의 자동 처리
3-1. 데이터 파일 분석
# AI가 내부적으로 호출
analyze_data_file("data/cleaned_users.csv")
분석 결과 (AI가 확인):

{
  "id": "cleaned_users",
  "name": "cleaned_users",
  "physicalType": "table",
  "properties": [
    {
      "id": "id_prop",
      "name": "id",
      "logicalType": "integer",
      "physicalType": "integer",
      "required": true,
      "examples": ["1", "2", "3"]
    },
    {
      "id": "name_prop", 
      "name": "name",
      "logicalType": "string",
      "physicalType": "varchar(255)",
      "required": true,
      "examples": ["LEANNE GRAHAM", "ERVIN HOWELL"]
    }
  ],
  "quality": [
    {"metric": "rowCount", "mustBe": 5, "dimension": "completeness"}
  ]
}
3-2. 필수 정보 대화형 수집
AI → 사용자:

데이터 파일을 분석했습니다! 5개 컬럼 (id, name, username, email, phone)이 있네요.
ODCS 컨트랙트를 완성하기 위해 몇 가지 정보가 필요합니다:
1. 컨트랙트 이름: 무엇으로 할까요? (예: "Users Dataset")
2. 데이터 도메인: 어떤 도메인인가요? (예: "user_management")
3. 목적: 이 데이터의 목적은 무엇인가요? (예: "사용자 프로필 분석")
사용자 응답:

이름: Users Dataset
도메인: customer_data
목적: 고객 분석 및 마케팅 캠페인
3-3. ODCS YAML 자동 생성
# AI가 호출
generate_complete_odcs_from_data(
    data_filepath="data/cleaned_users.csv",
    contract_name="Users Dataset",
    domain="customer_data",
    interactive=True
)
생성된 YAML:

version: "1.0.0"
kind: DataContract
apiVersion: v3.1.0
id: "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
name: "Users Dataset"
status: draft
domain: customer_data
description:
  purpose: "고객 분석 및 마케팅 캠페인"
schema:
  - id: cleaned_users
    name: cleaned_users
    physicalType: table
    properties:
      - id: id_prop
        name: id
        logicalType: integer
        physicalType: integer
        required: true
        primaryKey: true
      
      - id: name_prop
        name: name
        logicalType: string
        physicalType: varchar(255)
        required: true
      
      - id: email_prop
        name: email
        logicalType: string
        physicalType: varchar(255)
        required: true
        classification: restricted
    
    quality:
      - metric: rowCount
        mustBe: 5
        dimension: completeness
servers:
  - server: local-file
    type: local
    environment: dev
contractCreatedTs: "2025-12-28T13:41:00Z"
3-4. 검증
validate_odcs_contract("contract-id")
결과: ✅ Valid ODCS v3.1.0 Contract

핵심 차별화 포인트
자동 생성
스키마 구조 완전 자동 추론
데이터 타입 자동 매핑
기본 품질 메트릭 자동 생성
대화형 보완
필수 비즈니스 정보를 자연어로 수집
단계별 진행 안내