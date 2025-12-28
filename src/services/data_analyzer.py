"""
Data Analyzer Service

이 모듈은 데이터 파일(CSV, JSON)을 분석하여 ODCS 스키마 정보를 자동으로 추출합니다.
- 데이터 타입 추론
- 기본 품질 메트릭 생성
- 샘플 데이터 추출
"""

import pandas as pd
import re
from pathlib import Path
from typing import Dict, List, Optional


class DataAnalyzer:
    """데이터 파일 분석 및 스키마 추론"""
    
    @staticmethod
    def analyze_csv(filepath: str) -> Dict:
        """
        CSV 파일을 분석하여 ODCS 스키마 정보를 추출합니다.
        
        Args:
            filepath: CSV 파일 경로
            
        Returns:
            ODCS SchemaObject 형식의 딕셔너리
        """
        # CSV 읽기
        df = pd.read_csv(filepath)
        
        properties = []
        
        # 각 컬럼 분석
        for col_name in df.columns:
            col_data = df[col_name]
            
            # 데이터 타입 추론
            logical_type = DataAnalyzer._infer_logical_type(col_data)
            physical_type = DataAnalyzer._infer_physical_type(col_data, logical_type)
            
            # 통계 정보
            null_count = col_data.isnull().sum()
            total_count = len(col_data)
            
            # 샘플 데이터 추출 (최대 3개, null 제외)
            examples = col_data.dropna().head(3).astype(str).tolist()
            
            # PropertyObject 구성
            property_obj = {
                "id": f"{col_name}_prop",
                "name": col_name,
                "logicalType": logical_type,
                "physicalType": physical_type,
                "required": bool(null_count == 0),  # numpy bool → Python bool
                "examples": examples,
                "quality": []
            }
            
            # Null 체크 품질 메트릭 추가
            if null_count > 0:
                property_obj["quality"].append({
                    "metric": "nullValues",
                    "mustBe": 0,
                    "dimension": "completeness",
                    "type": "library",
                    "severity": "warning",
                    "description": f"{null_count}/{total_count} null values found"
                })
            
            properties.append(property_obj)
        
        # SchemaObject 구성
        schema = {
            "id": f"{Path(filepath).stem}_table",
            "name": Path(filepath).stem,
            "physicalType": "table",
            "description": f"Auto-generated from {Path(filepath).name}",
            "properties": properties,
            "quality": [
                {
                    "metric": "rowCount",
                    "mustBe": len(df),
                    "dimension": "completeness",
                    "type": "library",
                    "description": f"Total {len(df)} rows"
                }
            ]
        }
        
        return schema
    
    @staticmethod
    def _infer_logical_type(series: pd.Series) -> str:
        """
        Pandas dtype을 ODCS logicalType으로 변환합니다.
        
        Args:
            series: Pandas Series
            
        Returns:
            ODCS logicalType (string, integer, decimal, boolean, date, timestamp, etc.)
        """
        dtype_str = str(series.dtype)
        
        # Pandas dtype 기반 추론
        if dtype_str.startswith('int'):
            return 'integer'
        elif dtype_str.startswith('float'):
            return 'decimal'
        elif dtype_str == 'bool':
            return 'boolean'
        elif dtype_str.startswith('datetime64'):
            return 'timestamp'
        else:
            # 문자열인 경우 패턴 분석
            if series.dropna().empty:
                return 'string'
            
            # 샘플 값으로 패턴 감지
            sample = series.dropna().iloc[0]
            if isinstance(sample, str):
                # 날짜 패턴 (YYYY-MM-DD)
                if re.match(r'^\d{4}-\d{2}-\d{2}$', sample):
                    return 'date'
                # 이메일 패턴
                if re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', sample):
                    return 'string'  # email은 string의 특수 케이스
                # URL 패턴
                if sample.startswith('http://') or sample.startswith('https://'):
                    return 'string'
            
            return 'string'
    
    @staticmethod
    def _infer_physical_type(series: pd.Series, logical_type: str) -> str:
        """
        logicalType에 맞는 physicalType을 추천합니다.
        
        Args:
            series: Pandas Series
            logical_type: ODCS logicalType
            
        Returns:
            Physical type (varchar(255), bigint, numeric(18,2), etc.)
        """
        if logical_type == 'integer':
            # 최대값 기준으로 적절한 integer 타입 선택
            if series.empty:
                return 'integer'
            
            max_val = series.max()
            if max_val < 32767:
                return 'smallint'
            elif max_val < 2147483647:
                return 'integer'
            else:
                return 'bigint'
        
        elif logical_type == 'string':
            # 최대 문자열 길이 기준으로 varchar 크기 결정
            if series.empty:
                return 'varchar(255)'
            
            max_len = series.astype(str).str.len().max()
            # 여유있게 2배로 설정, 최소 255
            recommended_len = max(int(max_len * 2), 255)
            return f'varchar({recommended_len})'
        
        elif logical_type == 'decimal':
            return 'numeric(18,2)'
        
        elif logical_type == 'boolean':
            return 'boolean'
        
        elif logical_type == 'date':
            return 'date'
        
        elif logical_type == 'timestamp':
            return 'timestamp'
        
        else:
            return 'text'
    
    @staticmethod
    def analyze_json(filepath: str) -> Dict:
        """
        JSON 파일을 분석하여 ODCS 스키마 정보를 추출합니다.
        (JSONLines, nested JSON 지원 예정)
        
        Args:
            filepath: JSON 파일 경로
            
        Returns:
            ODCS SchemaObject 형식의 딕셔너리
        """
        # TODO: JSON 파일 분석 구현
        # 1. JSON 파일 읽기
        # 2. 중첩 구조 플랫화
        # 3. 스키마 추론
        raise NotImplementedError("JSON analysis will be implemented in Phase 2")
