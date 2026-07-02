import os
import sys
import pytest
import json

# Ensure parent directory is in path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from db import ValidationError
from mcp_server import search, insert, aggregate, database_schema, table_schema

def test_search_valid():
    # Search all students in cohort A1
    results = search(table="students", filters={"cohort": "A1"})
    assert len(results) > 0
    for row in results:
        assert row["cohort"] == "A1"

def test_search_invalid_table():
    with pytest.raises(ValidationError, match="Table 'non_existent' does not exist"):
        search(table="non_existent")

def test_search_invalid_column():
    with pytest.raises(ValidationError, match="Column 'non_existent' does not exist"):
        search(table="students", columns=["non_existent"])

def test_search_invalid_filter_column():
    with pytest.raises(ValidationError, match="Filter column 'invalid_col' does not exist"):
        search(table="students", filters={"invalid_col": "val"})

def test_search_invalid_filter_operator():
    with pytest.raises(ValidationError, match="Unsupported operator"):
        search(table="students", filters={"cohort": {"operator": "invalid_op", "value": "A1"}})

def test_insert_valid():
    # Insert new student
    email = "test_insert@example.com"
    new_student = insert(table="students", values={
        "name": "Jane Doe",
        "cohort": "B2",
        "email": email
    })
    assert new_student["name"] == "Jane Doe"
    assert new_student["cohort"] == "B2"
    assert new_student["email"] == email
    assert "id" in new_student

def test_insert_empty():
    with pytest.raises(ValidationError, match="Insert values must be a non-empty dictionary"):
        insert(table="students", values={})

def test_aggregate_valid():
    # Average score by course_id
    results = aggregate(table="enrollments", metric="avg", column="score", group_by="course_id")
    assert len(results) > 0
    for row in results:
        assert "course_id" in row
        assert "value" in row

def test_aggregate_invalid_metric():
    with pytest.raises(ValidationError, match="Unsupported metric"):
        aggregate(table="enrollments", metric="invalid_metric", column="score")

def test_database_schema_resource():
    schema_str = database_schema()
    schema = json.loads(schema_str)
    assert "students" in schema
    assert "courses" in schema
    assert "enrollments" in schema
    assert schema["students"]["name"]["type"] == "TEXT"

def test_table_schema_resource():
    schema_str = table_schema(table_name="students")
    schema = json.loads(schema_str)
    assert "name" in schema
    assert "cohort" in schema
    assert schema["name"]["type"] == "TEXT"
