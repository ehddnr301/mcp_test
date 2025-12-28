"""
ODCS Models Validation Tests

이 파일은 ODCS v3.1.0 Pydantic 모델의 유효성을 검증합니다.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from pydantic import ValidationError
from src.models.odcs_models import (
    DataContract,
    Description,
    SchemaObject,
    PropertyObject,
    QualityMetric,
    Server,
    Team,
    TeamMember,
    Role,
    SLAProperty,
    Support,
    Pricing
)


class TestDataContractBasic:
    """DataContract 기본 생성 테스트"""
    
    def test_minimal_contract(self):
        """최소 필수 필드만으로 컨트랙트 생성"""
        contract = DataContract(
            version="1.0.0",
            id="test-contract-123",
            status="draft"
        )
        
        assert contract.version == "1.0.0"
        assert contract.kind == "DataContract"
        assert contract.apiVersion == "v3.1.0"
        assert contract.id == "test-contract-123"
        assert contract.status == "draft"
    
    def test_missing_required_fields(self):
        """필수 필드 누락 시 ValidationError 발생"""
        with pytest.raises(ValidationError):
            DataContract(version="1.0.0")  # id와 status 누락
    
    def test_with_optional_fields(self):
        """Optional 필드 포함 테스트"""
        contract = DataContract(
            version="1.0.0",
            id="test-123",
            status="draft",
            name="Test Dataset",
            domain="analytics",
            tags=["test", "analytics"]
        )
        
        assert contract.name == "Test Dataset"
        assert contract.domain == "analytics"
        assert contract.tags == ["test", "analytics"]


class TestDescription:
    """Description 모델 테스트"""
    
    def test_create_description(self):
        """Description 객체 생성"""
        desc = Description(
            purpose="Test purpose",
            usage="Test usage",
            limitations="Test limitations"
        )
        
        assert desc.purpose == "Test purpose"
        assert desc.usage == "Test usage"
        assert desc.limitations == "Test limitations"
    
    def test_optional_fields(self):
        """모든 필드가 optional"""
        desc = Description()
        assert desc.purpose is None


class TestSchemaModels:
    """Schema 관련 모델 테스트"""
    
    def test_quality_metric(self):
        """QualityMetric 생성"""
        metric = QualityMetric(
            metric="rowCount",
            dimension="completeness",
            mustBe=100
        )
        
        assert metric.metric == "rowCount"
        assert metric.dimension == "completeness"
        assert metric.mustBe == 100
    
    def test_property_object(self):
        """PropertyObject 생성"""
        prop = PropertyObject(
            id="user_id_prop",
            name="user_id",
            logicalType="integer",
            physicalType="bigint",
            required=True,
            primaryKey=True
        )
        
        assert prop.id == "user_id_prop"
        assert prop.name == "user_id"
        assert prop.primaryKey is True
    
    def test_property_with_transform_history(self):
        """변환 히스토리가 포함된 PropertyObject"""
        prop = PropertyObject(
            id="name_prop",
            name="name",
            transformLogic="df['name'].str.upper()",
            transformDescription="모든 문자를 대문자로 변환",
            transformSourceObjects=["name"]
        )
        
        assert prop.transformLogic == "df['name'].str.upper()"
        assert prop.transformDescription == "모든 문자를 대문자로 변환"
        assert prop.transformSourceObjects == ["name"]
    
    def test_stable_id_pattern(self):
        """StableId 패턴 검증 (A-Za-z0-9_-만 허용)"""
        # 유효한 ID
        prop1 = PropertyObject(id="valid_id-123", name="test")
        assert prop1.id == "valid_id-123"
        
        # 무효한 ID (공백 포함)
        with pytest.raises(ValidationError):
            PropertyObject(id="invalid id", name="test")
    
    def test_schema_object(self):
        """SchemaObject 생성"""
        schema = SchemaObject(
            id="users_table",
            name="users",
            physicalType="table",
            properties=[
                PropertyObject(id="id_prop", name="id"),
                PropertyObject(id="name_prop", name="name")
            ]
        )
        
        assert schema.id == "users_table"
        assert len(schema.properties) == 2


class TestTeamModels:
    """Team 관련 모델 테스트"""
    
    def test_team_member(self):
        """TeamMember 생성"""
        member = TeamMember(
            username="john.doe",
            role="Owner",
            dateIn="2024-01-01"
        )
        
        assert member.username == "john.doe"
        assert member.role == "Owner"
    
    def test_team(self):
        """Team 생성"""
        team = Team(
            name="Data Engineering",
            members=[
                TeamMember(username="alice", role="Lead"),
                TeamMember(username="bob", role="Engineer")
            ]
        )
        
        assert team.name == "Data Engineering"
        assert len(team.members) == 2


class TestRoleModel:
    """Role 모델 테스트"""
    
    def test_role(self):
        """Role 생성"""
        role = Role(
            role="data_analyst",
            access="read",
            description="Read-only access for analysts"
        )
        
        assert role.role == "data_analyst"
        assert role.access == "read"


class TestSLAProperty:
    """SLAProperty 모델 테스트"""
    
    def test_sla_with_unit(self):
        """단위가 있는 SLA"""
        sla = SLAProperty(
            property="latency",
            value=4,
            unit="h"
        )
        
        assert sla.property == "latency"
        assert sla.value == 4
        assert sla.unit == "h"
    
    def test_sla_various_value_types(self):
        """다양한 value 타입"""
        sla1 = SLAProperty(property="frequency", value="daily")
        sla2 = SLAProperty(property="retention", value=365, unit="d")
        sla3 = SLAProperty(property="uptime", value=99.9)
        
        assert isinstance(sla1.value, str)
        assert isinstance(sla2.value, int)
        assert isinstance(sla3.value, float)


class TestSupportAndPricing:
    """Support 및 Pricing 모델 테스트"""
    
    def test_support_channel(self):
        """Support 채널 생성"""
        support = Support(
            channel="#data-support",
            tool="slack",
            url="https://example.slack.com/archives/C123",
            description="데이터 품질 이슈 문의"
        )
        
        assert support.channel == "#data-support"
        assert support.tool == "slack"
    
    def test_pricing(self):
        """Pricing 정보"""
        price = Pricing(
            priceAmount=9.95,
            priceCurrency="USD",
            priceUnit="gigabyte"
        )
        
        assert price.priceAmount == 9.95
        assert price.priceCurrency == "USD"


class TestCompleteContract:
    """모든 섹션이 포함된 완전한 컨트랙트 테스트"""
    
    def test_full_contract(self):
        """모든 섹션을 포함한 컨트랙트 생성"""
        contract = DataContract(
            version="1.0.0",
            id="complete-contract-123",
            status="active",
            name="Complete Test Dataset",
            domain="analytics",
            description=Description(
                purpose="테스트 목적",
                usage="테스트 사용법"
            ),
            schema=[
                SchemaObject(
                    id="users_table",
                    name="users",
                    properties=[
                        PropertyObject(
                            id="id_prop",
                            name="id",
                            logicalType="integer",
                            primaryKey=True
                        )
                    ]
                )
            ],
            servers=[
                Server(
                    server="prod-db",
                    type="postgres",
                    environment="prod"
                )
            ],
            team=Team(
                name="Data Team",
                members=[
                    TeamMember(username="alice", role="Owner")
                ]
            ),
            roles=[
                Role(role="analyst", access="read")
            ],
            slaProperties=[
                SLAProperty(property="latency", value=4, unit="h")
            ],
            support=[
                Support(channel="#support", tool="slack")
            ],
            price=Pricing(priceAmount=10.0, priceCurrency="USD")
        )
        
        # 검증
        assert contract.name == "Complete Test Dataset"
        assert len(contract.schema) == 1
        assert len(contract.servers) == 1
        assert contract.team.name == "Data Team"
        assert len(contract.roles) == 1
        assert len(contract.slaProperties) == 1
        assert len(contract.support) == 1
        assert contract.price.priceAmount == 10.0
    
    def test_contract_to_dict(self):
        """컨트랙트를 딕셔너리로 변환"""
        contract = DataContract(
            version="1.0.0",
            id="test-123",
            status="draft",
            name="Test"
        )
        
        contract_dict = contract.model_dump(exclude_none=True)
        
        assert contract_dict["version"] == "1.0.0"
        assert contract_dict["kind"] == "DataContract"
        assert contract_dict["apiVersion"] == "v3.1.0"


class TestServerModel:
    """Server 모델 테스트 (extra fields 허용)"""
    
    def test_server_with_extra_fields(self):
        """타입별 추가 필드 허용"""
        server = Server(
            server="postgres-prod",
            type="postgres",
            environment="prod",
            # PostgreSQL specific fields
            host="db.example.com",
            port=5432,
            database="analytics"
        )
        
        assert server.server == "postgres-prod"
        assert server.type == "postgres"
        # extra fields도 접근 가능 (Config.extra = "allow")
