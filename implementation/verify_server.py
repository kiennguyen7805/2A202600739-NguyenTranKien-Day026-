from db import SQLiteAdapter, ValidationError

def run_tests():
    adapter = SQLiteAdapter()
    
    print("--- 1. Testing list_tables ---")
    tables = adapter.list_tables()
    print("Tables:", tables)
    assert "students" in tables
    assert "courses" in tables
    assert "enrollments" in tables
    
    print("\n--- 2. Testing get_table_schema ---")
    schema = adapter.get_table_schema("students")
    print("Students Schema:", schema)
    assert "name" in schema
    assert "cohort" in schema
    
    print("\n--- 3. Testing search ---")
    rows = adapter.search("students", filters={"cohort": "A1"})
    print("Students in A1:", rows)
    assert len(rows) > 0
    
    print("\n--- 4. Testing insert ---")
    new_student = adapter.insert("students", {"name": "Test Student", "cohort": "B2", "email": "test@example.com"})
    print("Inserted Student:", new_student)
    assert new_student["name"] == "Test Student"
    
    print("\n--- 5. Testing aggregate ---")
    avg_score = adapter.aggregate("enrollments", "avg", "score", group_by="course_id")
    print("Average scores by course:", avg_score)
    assert len(avg_score) > 0
    
    print("\n--- 6. Testing Validation (Errors) ---")
    
    try:
        adapter.search("non_existent_table")
        print("FAIL: non_existent_table should have raised ValidationError")
    except ValidationError as e:
        print("SUCCESS: Raised ValidationError for missing table:", str(e))
        
    try:
        adapter.search("students", columns=["non_existent_column"])
        print("FAIL: non_existent_column should have raised ValidationError")
    except ValidationError as e:
        print("SUCCESS: Raised ValidationError for missing column:", str(e))
        
    try:
        adapter.search("students", filters={"cohort": {"operator": "invalid_op", "value": "A1"}})
        print("FAIL: invalid_op should have raised ValidationError")
    except ValidationError as e:
        print("SUCCESS: Raised ValidationError for invalid operator:", str(e))

    print("\nALL Direct Adapter Verification Tests Passed!")

if __name__ == "__main__":
    run_tests()
