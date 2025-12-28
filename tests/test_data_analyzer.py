"""
Data Analyzer Tests

DataAnalyzer 서비스의 기능을 테스트합니다.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
import pandas as pd
import tempfile
import os
from src.services.data_analyzer import DataAnalyzer


class TestDataAnalyzerCSV:
    """CSV 분석 기능 테스트"""
    
    def test_analyze_cleaned_users_csv(self):
        """실제 cleaned_users.csv 파일 분석"""
        csv_path = "data/cleaned_users.csv"
        
        if not os.path.exists(csv_path):
            pytest.skip("cleaned_users.csv not found")
        
        result = DataAnalyzer.analyze_csv(csv_path)
        
        # 기본 구조 검증
        assert result["id"] == "cleaned_users_table"
        assert result["name"] == "cleaned_users"
        assert result["physicalType"] == "table"
        
        # Properties 검증
        assert "properties" in result
        assert len(result["properties"]) == 5  # id, name, username, email, phone
        
        # Quality 검증
        assert "quality" in result
        assert len(result["quality"]) == 1
        assert result["quality"][0]["metric"] == "rowCount"
    
    def test_analyze_simple_csv(self):
        """간단한 CSV 파일 분석 테스트"""
        # 임시 CSV 파일 생성
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write("id,name,age,is_active\n")
            f.write("1,Alice,30,true\n")
            f.write("2,Bob,25,false\n")
            f.write("3,Charlie,35,true\n")
            temp_path = f.name
        
        try:
            result = DataAnalyzer.analyze_csv(temp_path)
            
            # Properties 검증
            props = {p["name"]: p for p in result["properties"]}
            
            assert "id" in props
            assert props["id"]["logicalType"] == "integer"
            assert props["id"]["required"] is True
            
            assert "name" in props
            assert props["name"]["logicalType"] == "string"
            
            assert "age" in props
            assert props["age"]["logicalType"] == "integer"
            
            # Quality metric 검증
            assert result["quality"][0]["metric"] == "rowCount"
            assert result["quality"][0]["mustBe"] == 3
        
        finally:
            os.unlink(temp_path)
    
    def test_analyze_csv_with_nulls(self):
        """Null 값이 있는 CSV 분석"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write("id,name,email\n")
            f.write("1,Alice,alice@example.com\n")
            f.write("2,Bob,\n")  # email에 null
            f.write("3,Charlie,charlie@example.com\n")
            temp_path = f.name
        
        try:
            result = DataAnalyzer.analyze_csv(temp_path)
            
            # email 컬럼 찾기
            email_prop = next(p for p in result["properties"] if p["name"] == "email")
            
            # required가 False여야 함
            assert email_prop["required"] is False
            
            # null 값 품질 메트릭이 있어야 함
            assert len(email_prop["quality"]) > 0
            assert email_prop["quality"][0]["metric"] == "nullValues"
        
        finally:
            os.unlink(temp_path)


class TestTypeInference:
    """타입 추론 로직 테스트"""
    
    def test_infer_integer_type(self):
        """Integer 타입 추론"""
        series = pd.Series([1, 2, 3, 4, 5])
        logical_type = DataAnalyzer._infer_logical_type(series)
        assert logical_type == "integer"
    
    def test_infer_string_type(self):
        """String 타입 추론"""
        series = pd.Series(["apple", "banana", "cherry"])
        logical_type = DataAnalyzer._infer_logical_type(series)
        assert logical_type == "string"
    
    def test_infer_decimal_type(self):
        """Decimal 타입 추론"""
        series = pd.Series([1.5, 2.7, 3.14])
        logical_type = DataAnalyzer._infer_logical_type(series)
        assert logical_type == "decimal"
    
    def test_infer_boolean_type(self):
        """Boolean 타입 추론"""
        series = pd.Series([True, False, True])
        logical_type = DataAnalyzer._infer_logical_type(series)
        assert logical_type == "boolean"
    
    def test_infer_date_pattern(self):
        """날짜 패턴 감지"""
        series = pd.Series(["2024-01-15", "2024-02-20", "2024-03-10"])
        logical_type = DataAnalyzer._infer_logical_type(series)
        assert logical_type == "date"


class TestPhysicalTypeInference:
    """Physical 타입 추론 테스트"""
    
    def test_physical_type_smallint(self):
        """Smallint 범위의 정수"""
        series = pd.Series([1, 2, 100])
        physical_type = DataAnalyzer._infer_physical_type(series, "integer")
        assert physical_type == "smallint"
    
    def test_physical_type_integer(self):
        """Integer 범위의 정수"""
        series = pd.Series([1, 2, 100000])
        physical_type = DataAnalyzer._infer_physical_type(series, "integer")
        assert physical_type == "integer"
    
    def test_physical_type_bigint(self):
        """Bigint 범위의 정수"""
        series = pd.Series([1, 2, 9999999999])
        physical_type = DataAnalyzer._infer_physical_type(series, "integer")
        assert physical_type == "bigint"
    
    def test_physical_type_varchar(self):
        """Varchar 크기 계산"""
        series = pd.Series(["short", "medium length", "this is a longer string"])
        physical_type = DataAnalyzer._infer_physical_type(series, "string")
        # 최대 길이 * 2, 최소 255
        assert "varchar" in physical_type
        assert physical_type == "varchar(255)"  # 최소값


class TestQualityMetrics:
    """품질 메트릭 생성 테스트"""
    
    def test_row_count_metric(self):
        """Row count 메트릭 생성"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write("id\n1\n2\n3\n")
            temp_path = f.name
        
        try:
            result = DataAnalyzer.analyze_csv(temp_path)
            row_count_metric = result["quality"][0]
            
            assert row_count_metric["metric"] == "rowCount"
            assert row_count_metric["mustBe"] == 3
            assert row_count_metric["dimension"] == "completeness"
        
        finally:
            os.unlink(temp_path)
    
    def test_null_values_metric(self):
        """Null values 메트릭 생성"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write("col1\nvalue1\n\nvalue3\n")
            temp_path = f.name
        
        try:
            result = DataAnalyzer.analyze_csv(temp_path)
            col1_prop = result["properties"][0]
            
            # Null이 있으므로 quality 메트릭이 있어야 함
            assert len(col1_prop["quality"]) > 0
            assert col1_prop["quality"][0]["metric"] == "nullValues"
            assert col1_prop["quality"][0]["severity"] == "warning"
        
        finally:
            os.unlink(temp_path)
