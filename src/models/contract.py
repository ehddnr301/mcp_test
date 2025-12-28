"""
ODCS (Open Data Contract Standard) Models

This module provides ODCS v3.1.0 compliant models.
Legacy models are preserved for backward compatibility.
"""
from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field

# ==================== ODCS v3.1.0 Models (Primary) ====================
# Import all ODCS standard models
from src.models.odcs_models import (
    DataContract as ODCSDataContract,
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

# Alias for primary usage
DataContract = ODCSDataContract

# ==================== Legacy Models (Backward Compatibility) ====================

class ContractStatus(str, Enum):
    DRAFT = "Draft"
    ACTIVE = "Active"
    RETIRED = "Retired"

class ContractHeader(BaseModel):
    id: str = Field(description="Unique identifier for the contract")
    version: str = Field(description="Version of the contract")
    status: ContractStatus = Field(description="Current status of the contract")

class Partners(BaseModel):
    provider: str = Field(description="Data provider name (e.g., External Vendor)")
    consumer: str = Field(description="Data consumer name (e.g., Internal Team)")

class SchemaField(BaseModel):
    name: str = Field(description="Column name")
    type: str = Field(description="Data type (e.g., STRING, INTEGER)")
    description: Optional[str] = Field(None, description="Description of the column")

class Dataset(BaseModel):
    name: str = Field(description="Name of the dataset or table")
    type: str = Field(description="Format (e.g., JSON, CSV, DB Table)")
    schema_fields: List[SchemaField] = Field(description="List of columns/fields")

class Quality(BaseModel):
    sla: str = Field(description="Service Level Agreement (e.g., Daily 9AM)")
    freshness: str = Field(description="Data freshness requirement")
    null_check: List[str] = Field(default_factory=list, description="List of columns that must not be null")

class Security(BaseModel):
    classification: str = Field(description="Data classification (e.g., Public, Confidential)")

class LegacyDataContract(BaseModel):
    """
    레거시 데이터 컨트랙트 모델 (하위 호환성 유지)
    
    새 코드에서는 DataContract (ODCS v3.1.0)를 사용하세요.
    """
    header: ContractHeader
    partners: Partners
    dataset: Dataset
    quality: Quality
    security: Security
