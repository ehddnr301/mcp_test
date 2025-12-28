"""
ODCS (Open Data Contract Standard) v3.1.0 Pydantic Models

이 모듈은 ODCS v3.1.0 표준에 따른 데이터 컨트랙트 모델을 정의합니다.
모든 주요 섹션을 포함하며, 데이터 변환 히스토리 추적 기능을 지원합니다.

Phase 1 포함 섹션:
- Fundamentals (기본 정보)
- Schema (데이터 스키마)
- Quality (품질 메트릭)
- Servers (서버/인프라)
- Team (팀 정보)
- Roles (접근 권한)
- SLA Properties (서비스 수준 계약)
- Support (지원 채널)
- Pricing (가격 정보)

Phase 2로 연기:
- Relationships
- Custom Properties
- Authoritative Definitions
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Literal, Union
from datetime import datetime


# ==================== Root Model ====================

class DataContract(BaseModel):
    """ODCS v3.1.0 Data Contract (Complete Implementation)"""
    
    # 필수 필드
    version: str = Field(..., description="Contract version (semantic versioning)")
    kind: Literal["DataContract"] = Field(default="DataContract", description="Must be 'DataContract'")
    apiVersion: Literal["v3.1.0"] = Field(default="v3.1.0", description="ODCS version")
    id: str = Field(..., description="Unique identifier (UUID recommended)")
    status: str = Field(..., description="Status: proposed, draft, active, deprecated, retired")
    
    # Fundamentals
    name: Optional[str] = Field(None, description="Contract name")
    domain: Optional[str] = Field(None, description="Logical data domain")
    dataProduct: Optional[str] = Field(None, description="Data product name")
    tenant: Optional[str] = Field(None, description="Tenant/organization")
    description: Optional['Description'] = None
    tags: Optional[List[str]] = Field(None, description="Classification tags")
    
    # Core sections
    schema: Optional[List['SchemaObject']] = Field(None, description="Data schema definitions")
    servers: Optional[List['Server']] = Field(None, description="Server/infrastructure info")
    
    # Extended sections (Phase 1)
    team: Optional['Team'] = Field(None, description="Team information")
    roles: Optional[List['Role']] = Field(None, description="Access roles")
    slaProperties: Optional[List['SLAProperty']] = Field(None, description="SLA definitions")
    support: Optional[List['Support']] = Field(None, description="Support channels")
    price: Optional['Pricing'] = Field(None, description="Pricing information")
    
    # Metadata
    contractCreatedTs: Optional[str] = Field(None, description="ISO 8601 timestamp")
    
    class Config:
        # Pydantic v2 호환성
        json_schema_extra = {
            "example": {
                "version": "1.0.0",
                "kind": "DataContract",
                "apiVersion": "v3.1.0",
                "id": "abc-123-def-456",
                "status": "draft",
                "name": "Users Dataset"
            }
        }


# ==================== Description ====================

class Description(BaseModel):
    """Dataset description with purpose, usage, and limitations"""
    
    purpose: Optional[str] = Field(None, description="Purpose of the dataset")
    usage: Optional[str] = Field(None, description="Intended usage")
    limitations: Optional[str] = Field(None, description="Known limitations")


# ==================== Schema Objects ====================

class QualityMetric(BaseModel):
    """Quality metric definition for schema or property level"""
    
    metric: str = Field(..., description="Metric name: rowCount, nullValues, uniqueness, etc.")
    dimension: Optional[str] = Field(None, description="Quality dimension: completeness, accuracy, validity, consistency, uniqueness")
    type: Optional[str] = Field("library", description="library or custom")
    severity: Optional[str] = Field("warning", description="error, warning, info")
    description: Optional[str] = Field(None, description="Metric description")
    
    # Check conditions (use only one)
    mustBe: Optional[Union[int, float, str]] = None
    mustBeGreaterThan: Optional[Union[int, float]] = None
    mustBeLessThan: Optional[Union[int, float]] = None


class PropertyObject(BaseModel):
    """Column/property definition with transformation history support"""
    
    # Basic fields
    id: str = Field(..., pattern="^[A-Za-z0-9_-]+$", description="Stable ID")
    name: str = Field(..., description="Column name")
    logicalType: Optional[str] = Field(None, description="Logical type: string, integer, date, timestamp, etc.")
    physicalType: Optional[str] = Field(None, description="Physical type: varchar(255), bigint, etc.")
    required: Optional[bool] = Field(None, description="Is this column required?")
    description: Optional[str] = Field(None, description="Column description")
    
    # Additional metadata
    primaryKey: Optional[bool] = Field(False, description="Is this a primary key?")
    examples: Optional[List[str]] = Field(None, description="Sample values")
    classification: Optional[str] = Field(None, description="public, internal, confidential, restricted")
    
    # Quality metrics
    quality: Optional[List[QualityMetric]] = Field(None, description="Column-level quality metrics")
    
    # 🔥 Transformation history (NEW!)
    transformSourceObjects: Optional[List[str]] = Field(None, description="Source tables/columns used in transformation")
    transformLogic: Optional[str] = Field(None, description="Transformation logic (SQL or Python code)")
    transformDescription: Optional[str] = Field(None, description="Business-friendly transformation description")


class SchemaObject(BaseModel):
    """Schema definition (table, view, stream, etc.)"""
    
    id: str = Field(..., pattern="^[A-Za-z0-9_-]+$", description="Stable ID")
    name: str = Field(..., description="Schema name")
    physicalName: Optional[str] = Field(None, description="Physical name in database")
    physicalType: Optional[str] = Field("table", description="table, view, stream, topic, etc.")
    description: Optional[str] = Field(None, description="Schema description")
    tags: Optional[List[str]] = None
    
    # Core: column definitions
    properties: Optional[List[PropertyObject]] = Field(None, description="Column definitions")
    
    # Schema-level quality metrics
    quality: Optional[List[QualityMetric]] = Field(None, description="Schema-level quality metrics")


# ==================== Server ====================

class Server(BaseModel):
    """Generic server definition (simplified for Phase 1)"""
    
    server: str = Field(..., description="Server identifier")
    type: str = Field(..., description="Server type: postgres, bigquery, s3, kafka, local, etc.")
    description: Optional[str] = Field(None, description="Server description")
    environment: Optional[str] = Field(None, description="prod, dev, staging, etc.")
    
    # Type-specific fields can be added as additional kwargs
    # Phase 2: Implement type-specific models (PostgresServer, BigQueryServer, etc.)
    
    class Config:
        extra = "allow"  # Allow additional fields for type-specific configs


# ==================== Team ====================

class TeamMember(BaseModel):
    """Team member information"""
    
    username: str = Field(..., description="Username or email")
    role: Optional[str] = Field(None, description="Role: Owner, Data Engineer, Data Scientist, etc.")
    dateIn: Optional[str] = Field(None, description="Join date (YYYY-MM-DD)")
    dateOut: Optional[str] = Field(None, description="Leave date (YYYY-MM-DD)")
    replacedByUsername: Optional[str] = Field(None, description="Replaced by (username)")
    description: Optional[str] = Field(None, description="Role description")


class Team(BaseModel):
    """Team information with members"""
    
    name: Optional[str] = Field(None, description="Team name")
    description: Optional[str] = Field(None, description="Team description")
    members: Optional[List[TeamMember]] = Field(None, description="Team members")


# ==================== Role ====================

class Role(BaseModel):
    """Access role definition"""
    
    role: str = Field(..., description="Role name")
    access: str = Field(..., description="Access level: read, write, admin")
    firstLevelApprovers: Optional[str] = Field(None, description="First level approvers")
    secondLevelApprovers: Optional[str] = Field(None, description="Second level approvers")
    description: Optional[str] = Field(None, description="Role description")


# ==================== SLA Property ====================

class SLAProperty(BaseModel):
    """Service Level Agreement property"""
    
    property: str = Field(..., description="Property name: latency, frequency, retention, generalAvailability, etc.")
    value: Union[str, int, float] = Field(..., description="Property value")
    unit: Optional[str] = Field(None, description="Unit: d (days), h (hours), y (years), etc.")
    element: Optional[str] = Field(None, description="Target element (table.column format)")
    driver: Optional[str] = Field(None, description="Driver: regulatory, analytics, operational")


# ==================== Support ====================

class Support(BaseModel):
    """Support channel definition"""
    
    channel: str = Field(..., description="Channel name or identifier")
    tool: Optional[str] = Field(None, description="Tool: slack, teams, email, jira, etc.")
    url: Optional[str] = Field(None, description="Channel URL")
    description: Optional[str] = Field(None, description="Channel description")
    scope: Optional[str] = Field(None, description="Scope: issues, questions, general")


# ==================== Pricing ====================

class Pricing(BaseModel):
    """Pricing information"""
    
    priceAmount: Optional[Union[int, float]] = Field(None, description="Price amount")
    priceCurrency: Optional[str] = Field("USD", description="Currency: USD, KRW, EUR, etc.")
    priceUnit: Optional[str] = Field(None, description="Unit: megabyte, gigabyte, record, query, etc.")


# ==================== Forward References ====================
# Pydantic requires update_forward_refs() for models with forward references

DataContract.model_rebuild()
