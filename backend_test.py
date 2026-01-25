#!/usr/bin/env python3
"""
TriadAI Backend API Testing Suite
Tests all endpoints for the 3 assistants platform
"""

import requests
import sys
import json
import time
from datetime import datetime
from typing import Dict, Any

class TriadAITester:
    def __init__(self, base_url="https://ia-assistentes.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name: str, success: bool, details: str = ""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name}")
        else:
            print(f"❌ {name} - {details}")
        
        self.test_results.append({
            "test": name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })

    def make_request(self, method: str, endpoint: str, data: Dict = None, expected_status: int = 200) -> tuple:
        """Make HTTP request with error handling"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)
            else:
                return False, f"Unsupported method: {method}"

            success = response.status_code == expected_status
            response_data = {}
            
            try:
                response_data = response.json()
            except:
                response_data = {"text": response.text}

            return success, response_data, response.status_code

        except requests.exceptions.Timeout:
            return False, "Request timeout", 408
        except requests.exceptions.ConnectionError:
            return False, "Connection error", 0
        except Exception as e:
            return False, str(e), 0

    def test_health_check(self):
        """Test health endpoint"""
        success, data, status = self.make_request('GET', 'health')
        self.log_test("Health Check", success, f"Status: {status}")
        return success

    def test_user_registration(self):
        """Test user registration"""
        test_email = f"test_{int(time.time())}@example.com"
        user_data = {
            "name": "Test User",
            "email": test_email,
            "password": "TestPass123!"
        }
        
        success, data, status = self.make_request('POST', 'auth/register', user_data)
        
        if success and 'access_token' in data:
            self.token = data['access_token']
            self.user_id = data['user']['id']
            self.log_test("User Registration", True)
            return True
        else:
            self.log_test("User Registration", False, f"Status: {status}, Data: {data}")
            return False

    def test_user_login(self):
        """Test user login with existing credentials"""
        if not self.token:
            return False
            
        # Try to get current user to verify token works
        success, data, status = self.make_request('GET', 'auth/me')
        self.log_test("User Authentication", success, f"Status: {status}")
        return success

    def test_chat_juliana(self):
        """Test chat with Juliana (empathetic friend)"""
        chat_data = {
            "assistant": "juliana",
            "message": "Oi Juliana! Como você está hoje? Preciso de um conselho sobre relacionamentos.",
            "mode": "conciso"
        }
        
        success, data, status = self.make_request('POST', 'chat', chat_data)
        
        if success:
            # Check if response is in Portuguese and has expected structure
            has_conversational = 'conversational_text' in data
            has_portuguese = any(word in str(data).lower() for word in ['oi', 'olá', 'como', 'você', 'está'])
            is_juliana = data.get('assistente') == 'Juliana'
            
            if has_conversational and has_portuguese and is_juliana:
                self.log_test("Chat with Juliana (Portuguese)", True)
                return True
            else:
                self.log_test("Chat with Juliana (Portuguese)", False, f"Missing elements: conversational={has_conversational}, portuguese={has_portuguese}, juliana={is_juliana}")
                return False
        else:
            self.log_test("Chat with Juliana (Portuguese)", False, f"Status: {status}, Data: {data}")
            return False

    def test_chat_mariana(self):
        """Test chat with Mariana (fashion specialist)"""
        chat_data = {
            "assistant": "mariana",
            "message": "Mariana, preciso de dicas de look para um encontro casual. Que tipo de roupa você recomenda?",
            "mode": "detalhado"
        }
        
        success, data, status = self.make_request('POST', 'chat', chat_data)
        
        if success:
            has_conversational = 'conversational_text' in data
            has_fashion_terms = any(word in str(data).lower() for word in ['look', 'roupa', 'estilo', 'moda', 'peça'])
            is_mariana = data.get('assistente') == 'Mariana'
            
            if has_conversational and has_fashion_terms and is_mariana:
                self.log_test("Chat with Mariana (Fashion)", True)
                return True
            else:
                self.log_test("Chat with Mariana (Fashion)", False, f"Missing elements: conversational={has_conversational}, fashion={has_fashion_terms}, mariana={is_mariana}")
                return False
        else:
            self.log_test("Chat with Mariana (Fashion)", False, f"Status: {status}, Data: {data}")
            return False

    def test_chat_fred(self):
        """Test chat with Fred (investment analyst)"""
        chat_data = {
            "assistant": "fred",
            "message": "Fred, me fale sobre as ações da Apple (AAPL). Vale a pena investir agora?",
            "mode": "detalhado"
        }
        
        success, data, status = self.make_request('POST', 'chat', chat_data)
        
        if success:
            has_conversational = 'conversational_text' in data
            has_investment_terms = any(word in str(data).lower() for word in ['ação', 'investir', 'mercado', 'análise', 'disclaimer'])
            is_fred = data.get('assistente') == 'Fred'
            
            if has_conversational and has_investment_terms and is_fred:
                self.log_test("Chat with Fred (Investment)", True)
                return True
            else:
                self.log_test("Chat with Fred (Investment)", False, f"Missing elements: conversational={has_conversational}, investment={has_investment_terms}, fred={is_fred}")
                return False
        else:
            self.log_test("Chat with Fred (Investment)", False, f"Status: {status}, Data: {data}")
            return False

    def test_market_endpoints(self):
        """Test Fred's market data endpoints"""
        # Test stock quote
        success, data, status = self.make_request('GET', 'market/quote/AAPL')
        if success and 'symbol' in data:
            self.log_test("Market Quote (AAPL)", True)
        else:
            self.log_test("Market Quote (AAPL)", False, f"Status: {status}")
            
        # Test stock search
        success, data, status = self.make_request('GET', 'market/search?q=Apple')
        if success and isinstance(data, list):
            self.log_test("Market Search", True)
        else:
            self.log_test("Market Search", False, f"Status: {status}")

    def test_fashion_endpoints(self):
        """Test Mariana's fashion endpoints"""
        # Test fashion trends
        success, data, status = self.make_request('GET', 'fashion/trends')
        if success and isinstance(data, list):
            self.log_test("Fashion Trends", True)
        else:
            self.log_test("Fashion Trends", False, f"Status: {status}")
            
        # Test lookbook
        success, data, status = self.make_request('GET', 'fashion/lookbook')
        if success and isinstance(data, list):
            self.log_test("Fashion Lookbook", True)
        else:
            self.log_test("Fashion Lookbook", False, f"Status: {status}")

    def test_chat_history(self):
        """Test chat history functionality"""
        # Test getting history for Juliana
        success, data, status = self.make_request('GET', 'chat/history/juliana')
        if success and isinstance(data, list):
            self.log_test("Chat History (Juliana)", True)
        else:
            self.log_test("Chat History (Juliana)", False, f"Status: {status}")

    def test_preferences(self):
        """Test preferences system"""
        # Get preferences
        success, data, status = self.make_request('GET', 'preferences')
        if success:
            self.log_test("Get Preferences", True)
            
            # Update preference
            pref_data = {
                "assistant": "juliana",
                "key": "response_mode",
                "value": "detalhado"
            }
            success, data, status = self.make_request('PUT', 'preferences', pref_data)
            self.log_test("Update Preferences", success, f"Status: {status}")
        else:
            self.log_test("Get Preferences", False, f"Status: {status}")

    def test_notifications(self):
        """Test notifications system"""
        # Get notifications
        success, data, status = self.make_request('GET', 'notifications')
        if success and isinstance(data, list):
            self.log_test("Get Notifications", True)
        else:
            self.log_test("Get Notifications", False, f"Status: {status}")

    def run_all_tests(self):
        """Run complete test suite"""
        print("🚀 Starting TriadAI Backend Tests...")
        print(f"Testing against: {self.base_url}")
        print("=" * 50)
        
        # Core functionality tests
        if not self.test_health_check():
            print("❌ Health check failed - stopping tests")
            return False
            
        if not self.test_user_registration():
            print("❌ User registration failed - stopping tests")
            return False
            
        if not self.test_user_login():
            print("❌ User authentication failed - stopping tests")
            return False
        
        # Chat functionality tests (core feature)
        print("\n🤖 Testing Chat Functionality...")
        self.test_chat_juliana()
        time.sleep(2)  # Wait for AI response processing
        
        self.test_chat_mariana()
        time.sleep(2)
        
        self.test_chat_fred()
        time.sleep(2)
        
        # Additional features
        print("\n📊 Testing Additional Features...")
        self.test_market_endpoints()
        self.test_fashion_endpoints()
        self.test_chat_history()
        self.test_preferences()
        self.test_notifications()
        
        # Results
        print("\n" + "=" * 50)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return True
        else:
            print(f"⚠️  {self.tests_run - self.tests_passed} tests failed")
            return False

def main():
    tester = TriadAITester()
    success = tester.run_all_tests()
    
    # Save detailed results
    with open('/app/backend_test_results.json', 'w') as f:
        json.dump({
            "summary": {
                "total_tests": tester.tests_run,
                "passed_tests": tester.tests_passed,
                "success_rate": tester.tests_passed / tester.tests_run if tester.tests_run > 0 else 0,
                "timestamp": datetime.now().isoformat()
            },
            "detailed_results": tester.test_results
        }, f, indent=2)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())