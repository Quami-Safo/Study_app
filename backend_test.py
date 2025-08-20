import requests
import sys
import os
import time
from datetime import datetime
from pathlib import Path

class LectureAITester:
    def __init__(self, base_url="https://examprep-ai-2.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.uploaded_lecture_id = None

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")
        return success

    def test_api_root(self):
        """Test the root API endpoint"""
        try:
            response = requests.get(f"{self.api_url}/", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            if success:
                data = response.json()
                details += f" | Response: {data.get('message', 'No message')}"
            return self.log_test("API Root Endpoint", success, details)
        except Exception as e:
            return self.log_test("API Root Endpoint", False, f"Error: {str(e)}")

    def create_sample_pdf(self):
        """Create a simple PDF file for testing"""
        try:
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import letter
            import io
            
            buffer = io.BytesIO()
            p = canvas.Canvas(buffer, pagesize=letter)
            p.drawString(100, 750, "Sample Lecture Content")
            p.drawString(100, 730, "This is a test lecture about artificial intelligence.")
            p.drawString(100, 710, "AI is transforming various industries including healthcare,")
            p.drawString(100, 690, "finance, and education. Machine learning algorithms enable")
            p.drawString(100, 670, "computers to learn from data without explicit programming.")
            p.drawString(100, 650, "Deep learning, a subset of machine learning, uses neural")
            p.drawString(100, 630, "networks to solve complex problems like image recognition")
            p.drawString(100, 610, "and natural language processing.")
            p.save()
            
            buffer.seek(0)
            return buffer.getvalue()
        except ImportError:
            # Fallback: create a simple text file as PDF (won't work but for testing)
            return b"Sample PDF content for testing"

    def test_file_upload_invalid_type(self):
        """Test file upload with invalid file type"""
        try:
            # Create a fake text file
            files = {'file': ('test.txt', b'This is a text file', 'text/plain')}
            response = requests.post(f"{self.api_url}/upload-lecture", files=files, timeout=30)
            
            success = response.status_code == 400
            details = f"Status: {response.status_code}"
            if response.status_code == 400:
                error_detail = response.json().get('detail', '')
                details += f" | Error: {error_detail}"
                success = "Only PDF and PowerPoint files are supported" in error_detail
            
            return self.log_test("File Upload - Invalid Type", success, details)
        except Exception as e:
            return self.log_test("File Upload - Invalid Type", False, f"Error: {str(e)}")

    def test_file_upload_valid_pdf(self):
        """Test file upload with valid PDF file"""
        try:
            # Create sample PDF content
            pdf_content = self.create_sample_pdf()
            files = {'file': ('sample_lecture.pdf', pdf_content, 'application/pdf')}
            
            print("📤 Uploading PDF file and processing with AI (this may take 30-60 seconds)...")
            response = requests.post(f"{self.api_url}/upload-lecture", files=files, timeout=120)
            
            success = response.status_code in [200, 201]
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                self.uploaded_lecture_id = data.get('id')
                details += f" | ID: {self.uploaded_lecture_id}"
                details += f" | Filename: {data.get('filename')}"
                details += f" | Type: {data.get('file_type')}"
                
                # Check if AI processing worked
                has_summary = bool(data.get('summary'))
                has_questions = bool(data.get('exam_questions'))
                details += f" | Summary: {'✓' if has_summary else '✗'}"
                details += f" | Questions: {'✓' if has_questions else '✗'}"
                
                if has_summary and has_questions:
                    details += f" | Questions count: {len(data.get('exam_questions', []))}"
                else:
                    success = False
                    details += " | AI processing failed"
            else:
                try:
                    error_data = response.json()
                    details += f" | Error: {error_data.get('detail', 'Unknown error')}"
                except:
                    details += f" | Raw response: {response.text[:200]}"
            
            return self.log_test("File Upload - Valid PDF with AI Processing", success, details)
        except Exception as e:
            return self.log_test("File Upload - Valid PDF with AI Processing", False, f"Error: {str(e)}")

    def test_get_all_lectures(self):
        """Test getting all lectures"""
        try:
            response = requests.get(f"{self.api_url}/lectures", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                details += f" | Count: {len(data)}"
                if len(data) > 0:
                    details += f" | First lecture: {data[0].get('filename', 'Unknown')}"
            
            return self.log_test("Get All Lectures", success, details)
        except Exception as e:
            return self.log_test("Get All Lectures", False, f"Error: {str(e)}")

    def test_get_specific_lecture(self):
        """Test getting a specific lecture by ID"""
        if not self.uploaded_lecture_id:
            return self.log_test("Get Specific Lecture", False, "No lecture ID available (upload test failed)")
        
        try:
            response = requests.get(f"{self.api_url}/lectures/{self.uploaded_lecture_id}", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}"
            
            if success:
                data = response.json()
                details += f" | ID: {data.get('id')}"
                details += f" | Filename: {data.get('filename')}"
                has_summary = bool(data.get('summary'))
                has_questions = bool(data.get('exam_questions'))
                details += f" | Summary: {'✓' if has_summary else '✗'}"
                details += f" | Questions: {'✓' if has_questions else '✗'}"
            
            return self.log_test("Get Specific Lecture", success, details)
        except Exception as e:
            return self.log_test("Get Specific Lecture", False, f"Error: {str(e)}")

    def test_get_nonexistent_lecture(self):
        """Test getting a non-existent lecture"""
        try:
            fake_id = "nonexistent-lecture-id"
            response = requests.get(f"{self.api_url}/lectures/{fake_id}", timeout=10)
            success = response.status_code == 404
            details = f"Status: {response.status_code}"
            
            if response.status_code == 404:
                error_data = response.json()
                details += f" | Error: {error_data.get('detail', 'Unknown error')}"
            
            return self.log_test("Get Non-existent Lecture", success, details)
        except Exception as e:
            return self.log_test("Get Non-existent Lecture", False, f"Error: {str(e)}")

    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting LectureAI Backend API Tests")
        print(f"🌐 Testing against: {self.base_url}")
        print("=" * 60)
        
        # Test basic connectivity
        self.test_api_root()
        
        # Test file upload validation
        self.test_file_upload_invalid_type()
        
        # Test valid file upload with AI processing
        self.test_file_upload_valid_pdf()
        
        # Test lecture retrieval
        self.test_get_all_lectures()
        self.test_get_specific_lecture()
        self.test_get_nonexistent_lecture()
        
        # Print summary
        print("=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed! Backend is working correctly.")
            return 0
        else:
            failed_tests = self.tests_run - self.tests_passed
            print(f"⚠️  {failed_tests} test(s) failed. Check the issues above.")
            return 1

def main():
    """Main test runner"""
    tester = LectureAITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())