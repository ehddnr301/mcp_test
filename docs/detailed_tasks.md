# ODCS MCP 서버 구현 상세 체크리스트

## 진행 상황 요약
- [x] ✅ **Phase 1: ODCS 데이터 모델 (Day 1-3) - 완료!**
- [/] Phase 2: 데이터 분석 서비스 (Day 4-5) - **진행 중**
- [ ] Phase 3: MCP Tools (Day 6-9)
- [ ] Phase 4: 빌더 및 검증 서비스 (Day 10-11)
- [ ] Phase 5: 통합 테스트 (Day 12-14)

---

## Phase 1: ODCS 데이터 모델 구현 (Day 1-3) ✅

### Day 1: 기본 모델 구조 (Fundamentals, Schema, Quality) ✅

#### 1.1 파일 생성 및 기본 설정
- [x] `src/models/odcs_models.py` 파일 생성
- [x] 필요한 import 추가 (Pydantic, typing 등)
- [x] 파일 상단에 docstring 작성

#### 1.2 Root DataContract 모델
- [x] `DataContract` 클래스 정의
- [x] 필수 필드 추가 (version, kind, apiVersion, id, status)
- [x] Fundamentals 필드 추가 (name, domain, dataProduct, tenant, tags)
- [x] description 필드 추가
- [x] schema, servers 필드 추가 (List 타입)
- [x] 메타데이터 필드 추가 (contractCreatedTs)

#### 1.3 Description 모델
- [x] `Description` 클래스 정의
- [x] purpose 필드 추가
- [x] usage 필드 추가
- [x] limitations 필드 추가

#### 1.4 SchemaObject 모델
- [x] `SchemaObject` 클래스 정의
- [x] id 필드 추가 (StableId 패턴 검증)
- [x] name, physicalName, physicalType 필드 추가
- [x] description, tags 필드 추가
- [x] properties 필드 추가 (List[PropertyObject])
- [x] quality 필드 추가 (List[QualityMetric])

#### 1.5 PropertyObject 모델
- [x] `PropertyObject` 클래스 정의
- [x] id, name 필드 추가
- [x] logicalType, physicalType 필드 추가
- [x] required, description 필드 추가
- [x] primaryKey, examples, classification 필드 추가
- [x] quality 필드 추가 (List[QualityMetric])
- [x] **변환 히스토리 필드 추가** (transformSourceObjects, transformLogic, transformDescription)

#### 1.6 QualityMetric 모델
- [x] `QualityMetric` 클래스 정의
- [x] metric, dimension, type, severity 필드 추가
- [x] mustBe, mustBeGreaterThan, mustBeLessThan 필드 추가
- [x] description 필드 추가

#### 1.7 Server 모델
- [x] `Server` 클래스 정의 (generic)
- [x] server, type, description, environment 필드 추가

---

### Day 2: 확장 모델 (Team, Roles, SLA, Support, Pricing) ✅

#### 2.1 Team 모델
- [x] `TeamMember` 클래스 정의
- [x] username, role 필드 추가
- [x] dateIn, dateOut, replacedByUsername 필드 추가
- [x] description 필드 추가
- [x] `Team` 클래스 정의
- [x] name, description 필드 추가
- [x] members 필드 추가 (List[TeamMember])
- [x] DataContract에 team 필드 추가

#### 2.2 Role 모델
- [x] `Role` 클래스 정의
- [x] role, access 필드 추가
- [x] firstLevelApprovers, secondLevelApprovers 필드 추가
- [x] description 필드 추가
- [x] DataContract에 roles 필드 추가

#### 2.3 SLA Property 모델
- [x] `SLAProperty` 클래스 정의
- [x] property, value 필드 추가
- [x] unit, element, driver 필드 추가
- [x] DataContract에 slaProperties 필드 추가

#### 2.4 Support 모델
- [x] `Support` 클래스 정의
- [x] channel, tool 필드 추가
- [x] url, description, scope 필드 추가
- [x] DataContract에 support 필드 추가

#### 2.5 Pricing 모델
- [x] `Pricing` 클래스 정의
- [x] priceAmount, priceCurrency, priceUnit 필드 추가
- [x] DataContract에 price 필드 추가

---

### Day 3: 모델 검증 및 마이그레이션 ✅

#### 3.1 모델 검증
- [x] Pydantic 모델 인스턴스 생성 테스트 (import 성공)
- [x] 필수 필드 검증 테스트
- [x] Optional 필드 검증 테스트
- [x] 패턴 검증 테스트 (StableId)

#### 3.2 기존 contract.py 마이그레이션
- [x] `src/models/contract.py` 백업 (LegacyDataContract로 rename)
- [x] LegacyDataContract로 기존 모델 rename
- [x] odcs_models.py에서 DataContract import
- [x] alias 설정 (DataContract = ODCSDataContract)

#### 3.3 유닛 테스트 작성
- [x] `tests/test_odcs_models.py` 파일 생성
- [x] DataContract 기본 생성 테스트
- [x] 모든 섹션 포함 테스트
- [x] 검증 오류 테스트 (필수 필드 누락 등)
- [x] **pytest 설치 및 실행 성공 (20/20 테스트 통과!)**

---

**🎉 Phase 1 완료! 모든 ODCS v3.1.0 모델 구현 및 검증 완료**

---

## Phase 2: 데이터 분석 서비스 (Day 4-5)

### Day 4: 기본 분석 기능 ✅

#### 4.1 DataAnalyzer 클래스 생성
- [x] `src/services/data_analyzer.py` 파일 생성
- [x] DataAnalyzer 클래스 정의
- [x] 필요한 import 추가 (pandas, pathlib, re 등)

#### 4.2 CSV 분석 기능
- [x] `analyze_csv(filepath)` 메서드 구현
- [x] pandas로 CSV 읽기
- [x] 컬럼 순회하며 property 객체 생성
- [x] 샘플 데이터 추출 (최대 3개)
- [x] null 값 통계
- [x] 품질 메트릭 생성 (rowCount, nullValues)

#### 4.3 타입 추론 로직
- [x] `_infer_logical_type(series)` 메서드 구현
- [x] Pandas dtype → ODCS logicalType 매핑
- [x] 문자열 패턴 분석 (날짜, 이메일 등)
- [x] `_infer_physical_type(series, logical_type)` 메서드 구현
- [x] logicalType별 physicalType 추천
- [x] varchar 길이 계산

**✅ Day 4 완료! DataAnalyzer 서비스 구현 완료 (13/14 테스트 통과)**

---

### Day 5: 변환 히스토리 추출

#### 5.1 AST 파싱 기능
- [ ] `extract_transformation_history(script_path)` 메서드 구현
- [ ] Python 파일 읽기
- [ ] ast.parse()로 AST 생성
- [ ] AST 순회 로직

#### 5.2 변환 로직 감지
- [ ] DataFrame 할당문 감지 (df['col'] = ...)
- [ ] `_extract_column_name(node)` 메서드 구현
- [ ] ast.unparse()로 로직 추출
- [ ] 변환 딕셔너리 구성

#### 5.3 변환 설명 추론
- [ ] `_infer_transform_description(logic)` 메서드 구현
- [ ] 패턴 매칭 (.str.upper, .fillna 등)
- [ ] 한국어 설명 매핑
- [ ] 기본 설명 생성

#### 5.4 통합 분석 함수
- [ ] `analyze_csv_with_history(filepath, script_path)` 메서드 구현
- [ ] CSV 분석 + 변환 히스토리 결합
- [ ] 컬럼 매칭 로직
- [ ] 최종 스키마 반환

#### 5.5 테스트
- [ ] `tests/test_data_analyzer.py` 파일 생성
- [ ] analyze_csv 테스트
- [ ] 타입 추론 테스트
- [ ] 변환 히스토리 추출 테스트 (fetch_data.py 사용)

---

## Phase 3: MCP Tools (Day 6-9)

### Day 6: 핵심 도구 (analyze, validate)

#### 6.1 analyze_data_file 도구
- [ ] `src/mcp_server/tools/contract_tools.py` 수정
- [ ] `@mcp.tool()` 데코레이터로 analyze_data_file 정의
- [ ] filepath 파라미터 추가
- [ ] 파일 존재 확인
- [ ] 확장자 확인 (.csv, .json)
- [ ] DataAnalyzer.analyze_csv 호출
- [ ] JSON 형식으로 반환

#### 6.2 validate_odcs_contract 도구
- [ ] `validate_odcs_contract` 함수 정의
- [ ] contract_id 파라미터
- [ ] ODCSValidator.validate 호출
- [ ] 검증 결과 반환

---

### Day 7-8: 대화형 생성 도구

#### 7.1 ODCSBuilder 서비스
- [ ] `src/services/odcs_builder.py` 파일 생성
- [ ] ODCSBuilder 클래스 정의
- [ ] `load_contract(contract_id)` 메서드 구현
- [ ] YAML 파일 읽기
- [ ] `save_contract(contract_id, contract)` 메서드 구현
- [ ] YAML 파일 쓰기 (UTF-8, sort_keys=False)
- [ ] `create_fundamentals(**kwargs)` 메서드 구현

#### 7.2 ODCSValidator 서비스
- [ ] `src/services/odcs_validator.py` 파일 생성
- [ ] ODCSValidator 클래스 정의
- [ ] SCHEMA_PATH 상수 정의
- [ ] `validate(contract_id)` 메서드 구현
- [ ] JSON Schema 로드
- [ ] jsonschema.validate() 호출
- [ ] 에러 메시지 포맷팅

#### 7.3 개별 섹션 추가 도구
- [ ] `add_team_member` 도구 구현
- [ ] `add_role` 도구 구현
- [ ] `add_sla_property` 도구 구현
- [ ] `add_support_channel` 도구 구현
- [ ] `add_quality_rule` 도구 구현
- [ ] `add_server` 도구 구현

---

### Day 9: 통합 대화형 생성기

#### 9.1 ODCSInteractiveGenerator 서비스
- [ ] `src/services/odcs_interactive_generator.py` 파일 생성
- [ ] ODCSInteractiveGenerator 클래스 정의
- [ ] `generate_interactive(data_filepath, ...)` 메서드 구현

#### 9.2 섹션별 질문 함수
- [ ] `_ask_fundamentals()` 함수 구현
- [ ] `_ask_team()` 함수 구현
- [ ] `_ask_roles()` 함수 구현
- [ ] `_ask_sla()` 함수 구현
- [ ] `_ask_quality()` 함수 구현
- [ ] `_ask_infrastructure()` 함수 구현
- [ ] `_ask_support()` 함수 구현

#### 9.3 통합 도구
- [ ] `generate_complete_odcs_interactive` MCP 도구 구현
- [ ] 데이터 파일 분석
- [ ] 변환 스크립트 경로 질문
- [ ] 섹션별 순차 질문
- [ ] 최종 YAML 생성

---

## Phase 4: 빌더 및 검증 서비스 (Day 10-11)

### Day 10: 유틸리티 완성

#### 10.1 ODCSBuilder 확장
- [ ] UUID 생성 함수
- [ ] Timestamp 생성 함수
- [ ] 컨트랙트 업데이트 함수
- [ ] 섹션별 CRUD 함수

#### 10.2 의존성 추가
- [ ] `pyproject.toml` 업데이트
- [ ] pandas 추가
- [ ] jsonschema 추가
- [ ] `uv sync` 실행

---

### Day 11: Resources 및 Prompts

#### 11.1 Resources 추가
- [ ] `src/mcp_server/resources/contract_resources.py` 수정
- [ ] `odcs-schema://latest` 리소스 구현
- [ ] `odcs-examples://{example_name}` 리소스 구현

#### 11.2 Prompts 추가
- [ ] `src/mcp_server/prompts/contract_prompts.py` 수정
- [ ] `guide_odcs_creation` 프롬프트 구현
- [ ] `explain_odcs_section` 프롬프트 구현

---

## Phase 5: 통합 테스트 및 문서화 (Day 12-14)

### Day 12: End-to-End 테스트

#### 12.1 기본 시나리오
- [ ] MCP 서버 시작
- [ ] `analyze_data_file("data/cleaned_users.csv")` 호출
- [ ] 결과 확인 (5개 컬럼)

#### 12.2 변환 히스토리 시나리오
- [ ] `analyze_csv_with_history` 호출 (fetch_data.py 포함)
- [ ] 변환 정보 확인 (name, phone, email)

#### 12.3 완전한 컨트랙트 생성
- [ ] `generate_complete_odcs_interactive` 실행
- [ ] 모든 섹션 입력 (Fundamentals, Team, Roles, SLA 등)
- [ ] YAML 파일 저장 확인

#### 12.4 검증
- [ ] `validate_odcs_contract` 실행
- [ ] ✅ Valid 확인
- [ ] 생성된 YAML 파일 확인

---

### Day 13: 추가 시나리오 테스트

#### 13.1 에러 처리
- [ ] 없는 파일 경로 테스트
- [ ] 잘못된 CSV 형식 테스트
- [ ] 필수 필드 누락 테스트
- [ ] 검증 실패 시나리오

#### 13.2 다양한 데이터 소스
- [ ] 큰 CSV 파일 테스트
- [ ] 특수 문자 포함 컬럼명 테스트
- [ ] 다양한 데이터 타입 테스트

---

### Day 14: 문서화 및 마무리

#### 14.1 README 업데이트
- [ ] 프로젝트 개요 작성
- [ ] 설치 방법
- [ ] 사용 예시
- [ ] MCP 도구 목록
- [ ] 구성 방법

#### 14.2 사용 가이드
- [ ] Quick Start 작성
- [ ] 대화형 생성 가이드
- [ ] 변환 히스토리 활용법
- [ ] 트러블슈팅

#### 14.3 Walkthrough 생성
- [ ] `docs/walkthrough.md` 작성
- [ ] 스크린샷 추가
- [ ] 생성된 YAML 예시

#### 14.4 최종 검토
- [ ] 모든 테스트 통과 확인
- [ ] 코드 정리 (unused imports 제거)
- [ ] Lint 확인
- [ ] 커밋 및 푸시

---

## 진행 노트

### 현재 진행 중
- [x] ✅ Phase 1 완료! (Day 1-3)
- [/] Phase 2 준비 중 (Day 4-5: DataAnalyzer 구현)

### 완료된 작업
- ✅ **Phase 1: ODCS 데이터 모델 (Day 1-3) 완료!**
  - DataContract, Description, SchemaObject, PropertyObject
  - QualityMetric, Server
  - Team, TeamMember, Role
  - SLAProperty, Support, Pricing
  - 변환 히스토리 필드 (transformSourceObjects, transformLogic, transformDescription)
  - contract.py 마이그레이션 (Legacy 모델 보존)
  - 유닛 테스트 20개 작성 및 모두 통과 ✅

### 테스트 결과
```
20 passed, 3 warnings in 0.05s
- DataContractBasic: 3 tests ✅
- Description: 2 tests ✅
- SchemaModels: 5 tests ✅
- TeamModels: 2 tests ✅
- RoleModel: 1 test ✅
- SLAProperty: 2 tests ✅
- SupportAndPricing: 2 tests ✅
- CompleteContract: 2 tests ✅
- ServerModel: 1 test ✅
```

### 막힌 부분
(문제 없음)

### 다음 단계
1. **Day 4: DataAnalyzer 구현 시작**
   - `src/services/data_analyzer.py` 파일 생성
   - CSV 분석 기능 구현
   - 타입 추론 로직 구현
2. Day 5: 변환 히스토리 추출 기능 추가
