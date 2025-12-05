#!/usr/bin/env python3
"""
Backend API Testing for Dashboard de Productividad Colaborativa
Tests all API endpoints with realistic data
"""

import requests
import sys
import json
from datetime import datetime
from typing import Dict, Any, List

class ProductivityDashboardTester:
    def __init__(self, base_url="https://d94cbc70-29c1-4866-b681-279bd4df2d51.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.employee_id = None
        self.task_id = None
        self.suggestion_id = None

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")

    def make_request(self, method: str, endpoint: str, data: Dict = None) -> tuple:
        """Make HTTP request and return success status and response"""
        url = f"{self.api_url}/{endpoint}" if not endpoint.startswith('http') else endpoint
        headers = {'Content-Type': 'application/json'}
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)
            
            return True, response
        except Exception as e:
            return False, str(e)

    def test_health_check(self):
        """Test API health check endpoint"""
        print("\n🔍 Testing Health Check...")
        success, response = self.make_request('GET', '')
        
        if success and response.status_code == 200:
            data = response.json()
            if "message" in data:
                self.log_test("Health Check", True, f"- Message: {data['message']}")
                return True
        
        self.log_test("Health Check", False, f"- Status: {response.status_code if success else 'Connection Error'}")
        return False

    def test_get_employees(self):
        """Test getting employees list"""
        print("\n🔍 Testing Get Employees...")
        success, response = self.make_request('GET', 'employees')
        
        if success and response.status_code == 200:
            employees = response.json()
            if isinstance(employees, list) and len(employees) > 0:
                # Store first employee ID for later tests
                self.employee_id = employees[0]['id']
                self.log_test("Get Employees", True, f"- Found {len(employees)} employees")
                
                # Validate employee structure
                first_emp = employees[0]
                required_fields = ['id', 'name', 'department', 'role']
                if all(field in first_emp for field in required_fields):
                    self.log_test("Employee Data Structure", True, f"- Sample: {first_emp['name']} ({first_emp['department']})")
                else:
                    self.log_test("Employee Data Structure", False, f"- Missing fields in: {first_emp}")
                return True
        
        self.log_test("Get Employees", False, f"- Status: {response.status_code if success else 'Connection Error'}")
        return False

    def test_get_tasks(self):
        """Test getting tasks list"""
        print("\n🔍 Testing Get Tasks...")
        success, response = self.make_request('GET', 'tasks')
        
        if success and response.status_code == 200:
            tasks = response.json()
            if isinstance(tasks, list) and len(tasks) > 0:
                # Store first task ID for later tests
                self.task_id = tasks[0]['id']
                self.log_test("Get Tasks", True, f"- Found {len(tasks)} tasks")
                
                # Validate task structure
                first_task = tasks[0]
                required_fields = ['id', 'title', 'task_type', 'category']
                if all(field in first_task for field in required_fields):
                    self.log_test("Task Data Structure", True, f"- Sample: {first_task['title']} ({first_task['task_type']})")
                else:
                    self.log_test("Task Data Structure", False, f"- Missing fields in: {first_task}")
                return True
        
        self.log_test("Get Tasks", False, f"- Status: {response.status_code if success else 'Connection Error'}")
        return False

    def test_dashboard_company_health(self):
        """Test dashboard company health endpoint"""
        print("\n🔍 Testing Dashboard Company Health...")
        success, response = self.make_request('GET', 'dashboard/company-health')
        
        if success and response.status_code == 200:
            health_data = response.json()
            required_fields = ['time_distribution', 'department_distribution', 'top_activities', 'total_employees', 'total_suggestions']
            
            if all(field in health_data for field in required_fields):
                self.log_test("Company Health Data", True, f"- Employees: {health_data['total_employees']}, Suggestions: {health_data['total_suggestions']}")
                
                # Test data structure
                if isinstance(health_data['time_distribution'], list):
                    self.log_test("Time Distribution", True, f"- {len(health_data['time_distribution'])} categories")
                else:
                    self.log_test("Time Distribution", False, "- Invalid data structure")
                
                if isinstance(health_data['department_distribution'], list):
                    self.log_test("Department Distribution", True, f"- {len(health_data['department_distribution'])} departments")
                else:
                    self.log_test("Department Distribution", False, "- Invalid data structure")
                
                return True
            else:
                missing = [f for f in required_fields if f not in health_data]
                self.log_test("Company Health Data", False, f"- Missing fields: {missing}")
        
        self.log_test("Dashboard Company Health", False, f"- Status: {response.status_code if success else 'Connection Error'}")
        return False

    def test_create_time_entry(self):
        """Test creating a new time entry"""
        print("\n🔍 Testing Create Time Entry...")
        
        if not self.employee_id or not self.task_id:
            self.log_test("Create Time Entry", False, "- Missing employee_id or task_id from previous tests")
            return False
        
        time_entry_data = {
            "employee_id": self.employee_id,
            "task_id": self.task_id,
            "hours_spent": 2.5,
            "notes": "Test time entry from automated testing",
            "client": "Test Client",
            "project": "Test Project"
        }
        
        success, response = self.make_request('POST', 'time-entries', time_entry_data)
        
        if success and response.status_code == 200:
            entry = response.json()
            if 'id' in entry and entry['hours_spent'] == 2.5:
                self.log_test("Create Time Entry", True, f"- Created entry with ID: {entry['id']}")
                return True
        
        self.log_test("Create Time Entry", False, f"- Status: {response.status_code if success else 'Connection Error'}")
        return False

    def test_get_suggestions(self):
        """Test getting suggestions list"""
        print("\n🔍 Testing Get Suggestions...")
        success, response = self.make_request('GET', 'suggestions')
        
        if success and response.status_code == 200:
            suggestions = response.json()
            if isinstance(suggestions, list):
                self.log_test("Get Suggestions", True, f"- Found {len(suggestions)} suggestions")
                
                if len(suggestions) > 0:
                    # Store first suggestion ID for voting test
                    self.suggestion_id = suggestions[0]['id']
                    first_suggestion = suggestions[0]
                    required_fields = ['id', 'title', 'description', 'votes', 'status']
                    if all(field in first_suggestion for field in required_fields):
                        self.log_test("Suggestion Data Structure", True, f"- Sample: {first_suggestion['title']} ({first_suggestion['votes']} votes)")
                    else:
                        self.log_test("Suggestion Data Structure", False, f"- Missing fields in: {first_suggestion}")
                return True
        
        self.log_test("Get Suggestions", False, f"- Status: {response.status_code if success else 'Connection Error'}")
        return False

    def test_create_suggestion(self):
        """Test creating a new suggestion"""
        print("\n🔍 Testing Create Suggestion...")
        
        if not self.employee_id:
            self.log_test("Create Suggestion", False, "- Missing employee_id from previous tests")
            return False
        
        suggestion_data = {
            "title": "Automated Testing Suggestion",
            "description": "This is a test suggestion created by automated testing to verify the API functionality.",
            "suggested_by": self.employee_id,
            "category": "Testing",
            "potential_time_saving": 1.0
        }
        
        success, response = self.make_request('POST', 'suggestions', suggestion_data)
        
        if success and response.status_code == 200:
            suggestion = response.json()
            if 'id' in suggestion and suggestion['title'] == suggestion_data['title']:
                self.suggestion_id = suggestion['id']  # Update for voting test
                self.log_test("Create Suggestion", True, f"- Created suggestion with ID: {suggestion['id']}")
                return True
        
        self.log_test("Create Suggestion", False, f"- Status: {response.status_code if success else 'Connection Error'}")
        return False

    def test_vote_suggestion(self):
        """Test voting on a suggestion"""
        print("\n🔍 Testing Vote Suggestion...")
        
        if not self.suggestion_id:
            self.log_test("Vote Suggestion", False, "- Missing suggestion_id from previous tests")
            return False
        
        success, response = self.make_request('POST', f'suggestions/{self.suggestion_id}/vote')
        
        if success and response.status_code == 200:
            result = response.json()
            if 'message' in result:
                self.log_test("Vote Suggestion", True, f"- {result['message']}")
                return True
        
        self.log_test("Vote Suggestion", False, f"- Status: {response.status_code if success else 'Connection Error'}")
        return False

    def test_process_optimization(self):
        """Test process optimization endpoint"""
        print("\n🔍 Testing Process Optimization...")
        success, response = self.make_request('GET', 'dashboard/process-optimization')
        
        if success and response.status_code == 200:
            optimization_data = response.json()
            if 'inefficient_processes' in optimization_data and 'optimization_opportunities' in optimization_data:
                opportunities = optimization_data['optimization_opportunities']
                processes = optimization_data['inefficient_processes']
                self.log_test("Process Optimization", True, f"- Found {opportunities} optimization opportunities")
                
                if isinstance(processes, list):
                    self.log_test("Inefficient Processes Data", True, f"- {len(processes)} processes analyzed")
                else:
                    self.log_test("Inefficient Processes Data", False, "- Invalid data structure")
                return True
        
        self.log_test("Process Optimization", False, f"- Status: {response.status_code if success else 'Connection Error'}")
        return False

    def run_all_tests(self):
        """Run all backend API tests"""
        print("🚀 Starting Backend API Testing for Dashboard de Productividad Colaborativa")
        print(f"🌐 Testing against: {self.base_url}")
        print("=" * 80)
        
        # Core API tests
        self.test_health_check()
        self.test_get_employees()
        self.test_get_tasks()
        self.test_dashboard_company_health()
        self.test_process_optimization()
        self.test_get_suggestions()
        
        # CRUD operations tests
        self.test_create_time_entry()
        self.test_create_suggestion()
        self.test_vote_suggestion()
        
        # Print final results
        print("\n" + "=" * 80)
        print(f"📊 BACKEND API TEST RESULTS")
        print(f"✅ Tests Passed: {self.tests_passed}")
        print(f"❌ Tests Failed: {self.tests_run - self.tests_passed}")
        print(f"📈 Success Rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        if self.tests_passed == self.tests_run:
            print("🎉 ALL BACKEND TESTS PASSED!")
            return True
        else:
            print("⚠️  Some backend tests failed. Check the details above.")
            return False

def main():
    """Main function to run backend tests"""
    tester = ProductivityDashboardTester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())