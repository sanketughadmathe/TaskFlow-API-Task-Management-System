# Task 15: Load Testing & Security

**Epic:** Testing & Quality
**Timeline:** Days 33-34
**Estimated Effort:** 16 hours

## Description
Perform comprehensive load testing to validate performance under 100+ concurrent users, conduct security audits to identify vulnerabilities, and document performance benchmarks and security findings.

## Acceptance Criteria

### Day 33: Load Testing Implementation
- [ ] Create `tests/load/locustfile.py`:
  - [ ] Simulate 100+ concurrent users
  - [ ] Test read-heavy workload scenarios
  - [ ] Test write operations under load
  - [ ] Measure response times and throughput
  - [ ] Test different user behavior patterns
- [ ] Implement load testing scenarios:
  - [ ] User authentication and session management
  - [ ] Task CRUD operations under load
  - [ ] Project management operations
  - [ ] File upload/download operations
  - [ ] WebSocket connection handling
- [ ] Run load tests and collect metrics:
  - [ ] Response time percentiles (50th, 95th, 99th)
  - [ ] Request throughput (requests per second)
  - [ ] Error rates and failure analysis
  - [ ] Resource utilization (CPU, memory, database)

### Day 34: Security Audit & Vulnerability Assessment
- [ ] Perform basic security checks:
  - [ ] SQL injection prevention verification
  - [ ] XSS prevention in API responses
  - [ ] CORS configuration validation
  - [ ] Rate limiting effectiveness testing
  - [ ] JWT token security assessment
- [ ] Conduct vulnerability scanning:
  - [ ] Input validation bypass attempts
  - [ ] Authentication bypass testing
  - [ ] Authorization escalation attempts
  - [ ] File upload security validation
  - [ ] API endpoint security assessment
- [ ] Document security findings:
  - [ ] Vulnerability assessment report
  - [ ] Security recommendations
  - [ ] Remediation priorities
  - [ ] Security best practices compliance

## Technical Requirements

### Load Testing with Locust
```python
# tests/load/locustfile.py
import json
import random
from locust import HttpUser, task, between
from locust.exception import RescheduleTask

class TaskFlowUser(HttpUser):
    wait_time = between(1, 3)  # Wait 1-3 seconds between requests

    def on_start(self):
        """Called when a user starts - login and get token"""
        self.login()

    def login(self):
        """Login and store authentication token"""
        # Create a test user or use existing credentials
        login_data = {
            "username": f"testuser_{random.randint(1, 1000)}",
            "password": "testpassword123"
        }

        # Try to register first (might fail if user exists)
        register_data = {
            "email": f"testuser_{random.randint(1, 1000)}@test.com",
            "username": login_data["username"],
            "password": login_data["password"],
            "role": "user"
        }

        self.client.post("/api/v1/auth/register", json=register_data)

        # Login to get token
        response = self.client.post("/api/v1/auth/login", json=login_data)

        if response.status_code == 200:
            token_data = response.json()
            self.token = token_data["access_token"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            # If login fails, reschedule the task
            raise RescheduleTask()

    @task(3)
    def get_tasks(self):
        """Get user's tasks - most common operation"""
        response = self.client.get("/api/v1/tasks", headers=self.headers)

        if response.status_code == 401:
            # Token expired, re-login
            self.login()
            response = self.client.get("/api/v1/tasks", headers=self.headers)

    @task(2)
    def get_task_by_id(self):
        """Get specific task by ID"""
        # First get list of tasks to get a valid ID
        response = self.client.get("/api/v1/tasks", headers=self.headers)

        if response.status_code == 200:
            tasks = response.json()
            if tasks["items"]:
                task_id = tasks["items"][0]["id"]
                self.client.get(f"/api/v1/tasks/{task_id}", headers=self.headers)

    @task(1)
    def create_task(self):
        """Create a new task"""
        task_data = {
            "title": f"Load Test Task {random.randint(1, 10000)}",
            "description": "Task created during load testing",
            "status": random.choice(["todo", "in_progress"]),
            "priority": random.choice(["low", "medium", "high"])
        }

        self.client.post("/api/v1/tasks", json=task_data, headers=self.headers)

    @task(1)
    def update_task(self):
        """Update an existing task"""
        # Get a task to update
        response = self.client.get("/api/v1/tasks", headers=self.headers)

        if response.status_code == 200:
            tasks = response.json()
            if tasks["items"]:
                task_id = tasks["items"][0]["id"]
                update_data = {
                    "status": random.choice(["todo", "in_progress", "done"]),
                    "priority": random.choice(["low", "medium", "high", "urgent"])
                }

                self.client.patch(
                    f"/api/v1/tasks/{task_id}",
                    json=update_data,
                    headers=self.headers
                )

    @task(2)
    def get_projects(self):
        """Get user's projects"""
        self.client.get("/api/v1/projects", headers=self.headers)

    @task(1)
    def search_tasks(self):
        """Search for tasks"""
        search_terms = ["bug", "feature", "fix", "update", "test"]
        query = random.choice(search_terms)

        self.client.get(
            f"/api/v1/tasks/search?q={query}",
            headers=self.headers
        )

    @task(1)
    def get_user_profile(self):
        """Get current user profile"""
        self.client.get("/api/v1/users/me", headers=self.headers)

class AdminUser(HttpUser):
    wait_time = between(2, 5)
    weight = 1  # Lower weight - fewer admin users

    def on_start(self):
        """Login as admin user"""
        login_data = {
            "username": "admin",
            "password": "adminpassword123"
        }

        response = self.client.post("/api/v1/auth/login", json=login_data)

        if response.status_code == 200:
            token_data = response.json()
            self.token = token_data["access_token"]
            self.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            raise RescheduleTask()

    @task(2)
    def get_all_users(self):
        """Admin operation - get all users"""
        self.client.get("/api/v1/users", headers=self.headers)

    @task(1)
    def get_system_stats(self):
        """Admin operation - get system statistics"""
        # This would be a custom admin endpoint
        self.client.get("/api/v1/admin/stats", headers=self.headers)

class WebSocketUser(HttpUser):
    wait_time = between(5, 10)
    weight = 1  # Lower weight for WebSocket users

    def on_start(self):
        """Setup WebSocket connection"""
        # Note: Locust doesn't natively support WebSocket
        # This is a placeholder for WebSocket load testing
        # You would need to use a different tool like Artillery or custom script
        pass

    @task
    def websocket_connection(self):
        """Simulate WebSocket connection and message exchange"""
        # Placeholder for WebSocket testing
        # In practice, you'd use a WebSocket client library
        pass
```

### Load Testing Scenarios
```python
# tests/load/scenarios.py
from locust import HttpUser, task, between, events
import time
import logging

# Configure logging for load test results
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ReadHeavyUser(HttpUser):
    """Simulates users who primarily read data"""
    wait_time = between(1, 2)
    weight = 7  # 70% of users are read-heavy

    @task(5)
    def browse_tasks(self):
        """Browse through tasks with pagination"""
        for page in range(3):
            offset = page * 20
            self.client.get(
                f"/api/v1/tasks?limit=20&offset={offset}",
                headers=self.headers
            )
            time.sleep(0.5)  # Simulate reading time

    @task(3)
    def view_task_details(self):
        """View individual task details"""
        response = self.client.get("/api/v1/tasks", headers=self.headers)
        if response.status_code == 200:
            tasks = response.json()
            if tasks["items"]:
                for task in tasks["items"][:3]:  # View first 3 tasks
                    self.client.get(
                        f"/api/v1/tasks/{task['id']}",
                        headers=self.headers
                    )
                    time.sleep(0.3)

    @task(2)
    def search_and_filter(self):
        """Search and filter tasks"""
        # Search
        self.client.get("/api/v1/tasks/search?q=bug", headers=self.headers)

        # Filter by status
        self.client.get("/api/v1/tasks?status=todo", headers=self.headers)

        # Filter by priority
        self.client.get("/api/v1/tasks?priority=high", headers=self.headers)

class WriteHeavyUser(HttpUser):
    """Simulates users who frequently create/update data"""
    wait_time = between(2, 4)
    weight = 2  # 20% of users are write-heavy

    @task(3)
    def create_and_update_tasks(self):
        """Create tasks and immediately update them"""
        # Create task
        task_data = {
            "title": f"Performance Test Task {time.time()}",
            "description": "Created during performance testing",
            "status": "todo",
            "priority": "medium"
        }

        response = self.client.post(
            "/api/v1/tasks",
            json=task_data,
            headers=self.headers
        )

        if response.status_code == 201:
            task = response.json()

            # Update the task
            update_data = {
                "status": "in_progress",
                "description": "Updated during performance testing"
            }

            self.client.patch(
                f"/api/v1/tasks/{task['id']}",
                json=update_data,
                headers=self.headers
            )

    @task(2)
    def manage_projects(self):
        """Create and manage projects"""
        project_data = {
            "name": f"Test Project {time.time()}",
            "description": "Project created during load testing"
        }

        response = self.client.post(
            "/api/v1/projects",
            json=project_data,
            headers=self.headers
        )

        if response.status_code == 201:
            project = response.json()

            # Update project
            update_data = {
                "description": "Updated project description"
            }

            self.client.patch(
                f"/api/v1/projects/{project['id']}",
                json=update_data,
                headers=self.headers
            )

class BurstUser(HttpUser):
    """Simulates users with bursty traffic patterns"""
    wait_time = between(0.1, 0.5)  # Very short wait times
    weight = 1  # 10% of users create burst traffic

    @task
    def rapid_requests(self):
        """Make rapid successive requests"""
        endpoints = [
            "/api/v1/tasks",
            "/api/v1/projects",
            "/api/v1/users/me"
        ]

        for endpoint in endpoints:
            self.client.get(endpoint, headers=self.headers)

# Event handlers for collecting custom metrics
@events.request.add_listener
def record_request_metrics(request_type, name, response_time, response_length, exception, **kwargs):
    """Record custom metrics for requests"""
    if exception:
        logger.error(f"Request failed: {name} - {exception}")
    else:
        logger.info(f"Request: {name} - {response_time}ms")

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when load test starts"""
    logger.info("Load test starting...")

@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Called when load test stops"""
    logger.info("Load test completed")

    # Print summary statistics
    stats = environment.stats
    logger.info(f"Total requests: {stats.total.num_requests}")
    logger.info(f"Total failures: {stats.total.num_failures}")
    logger.info(f"Average response time: {stats.total.avg_response_time}ms")
    logger.info(f"95th percentile: {stats.total.get_response_time_percentile(0.95)}ms")
```

### Security Testing Scripts
```python
# tests/security/security_tests.py
import requests
import json
import time
from typing import Dict, List

class SecurityTester:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = requests.Session()
        self.vulnerabilities = []

    def test_sql_injection(self):
        """Test for SQL injection vulnerabilities"""
        print("Testing SQL injection...")

        # Common SQL injection payloads
        payloads = [
            "' OR '1'='1",
            "'; DROP TABLE users; --",
            "' UNION SELECT * FROM users --",
            "admin'--",
            "' OR 1=1 --"
        ]

        # Test login endpoint
        for payload in payloads:
            login_data = {
                "username": payload,
                "password": "password"
            }

            response = self.session.post(
                f"{self.base_url}/api/v1/auth/login",
                json=login_data
            )

            # Check for signs of SQL injection success
            if response.status_code == 200:
                self.vulnerabilities.append({
                    "type": "SQL Injection",
                    "endpoint": "/api/v1/auth/login",
                    "payload": payload,
                    "severity": "CRITICAL"
                })

    def test_xss_prevention(self):
        """Test XSS prevention in API responses"""
        print("Testing XSS prevention...")

        # XSS payloads
        payloads = [
            "<script>alert('XSS')</script>",
            "javascript:alert('XSS')",
            "<img src=x onerror=alert('XSS')>",
            "';alert('XSS');//"
        ]

        # Test task creation with XSS payloads
        auth_token = self._get_auth_token()
        if not auth_token:
            return

        headers = {"Authorization": f"Bearer {auth_token}"}

        for payload in payloads:
            task_data = {
                "title": payload,
                "description": payload,
                "status": "todo",
                "priority": "low"
            }

            response = self.session.post(
                f"{self.base_url}/api/v1/tasks",
                json=task_data,
                headers=headers
            )

            if response.status_code == 201:
                task = response.json()

                # Check if payload is returned unescaped
                if payload in task.get("title", "") or payload in task.get("description", ""):
                    self.vulnerabilities.append({
                        "type": "XSS",
                        "endpoint": "/api/v1/tasks",
                        "payload": payload,
                        "severity": "HIGH"
                    })

    def test_authentication_bypass(self):
        """Test authentication bypass attempts"""
        print("Testing authentication bypass...")

        # Test accessing protected endpoints without token
        protected_endpoints = [
            "/api/v1/tasks",
            "/api/v1/projects",
            "/api/v1/users/me"
        ]

        for endpoint in protected_endpoints:
            response = self.session.get(f"{self.base_url}{endpoint}")

            if response.status_code != 401:
                self.vulnerabilities.append({
                    "type": "Authentication Bypass",
                    "endpoint": endpoint,
                    "severity": "CRITICAL",
                    "details": f"Expected 401, got {response.status_code}"
                })

    def test_authorization_escalation(self):
        """Test authorization escalation attempts"""
        print("Testing authorization escalation...")

        # Create regular user token
        user_token = self._get_auth_token("user")
        if not user_token:
            return

        headers = {"Authorization": f"Bearer {user_token}"}

        # Try to access admin-only endpoints
        admin_endpoints = [
            "/api/v1/users",  # List all users (admin only)
            "/api/v1/admin/stats"  # Admin statistics
        ]

        for endpoint in admin_endpoints:
            response = self.session.get(
                f"{self.base_url}{endpoint}",
                headers=headers
            )

            if response.status_code == 200:
                self.vulnerabilities.append({
                    "type": "Authorization Escalation",
                    "endpoint": endpoint,
                    "severity": "HIGH",
                    "details": "Regular user accessed admin endpoint"
                })

    def test_rate_limiting(self):
        """Test rate limiting effectiveness"""
        print("Testing rate limiting...")

        # Test login rate limiting
        login_data = {
            "username": "nonexistent",
            "password": "password"
        }

        responses = []
        for i in range(20):  # Make 20 rapid requests
            response = self.session.post(
                f"{self.base_url}/api/v1/auth/login",
                json=login_data
            )
            responses.append(response.status_code)
            time.sleep(0.1)

        # Check if rate limiting kicked in
        rate_limited = [r for r in responses if r == 429]
        if len(rate_limited) == 0:
            self.vulnerabilities.append({
                "type": "Rate Limiting",
                "endpoint": "/api/v1/auth/login",
                "severity": "MEDIUM",
                "details": "No rate limiting detected after 20 requests"
            })

    def test_file_upload_security(self):
        """Test file upload security"""
        print("Testing file upload security...")

        auth_token = self._get_auth_token()
        if not auth_token:
            return

        headers = {"Authorization": f"Bearer {auth_token}"}

        # Create a task first
        task_data = {
            "title": "Security Test Task",
            "status": "todo",
            "priority": "low"
        }

        response = self.session.post(
            f"{self.base_url}/api/v1/tasks",
            json=task_data,
            headers=headers
        )

        if response.status_code != 201:
            return

        task_id = response.json()["id"]

        # Test malicious file uploads
        malicious_files = [
            ("malicious.php", b"<?php system($_GET['cmd']); ?>", "application/x-php"),
            ("script.js", b"alert('XSS')", "application/javascript"),
            ("large_file.txt", b"A" * (50 * 1024 * 1024), "text/plain")  # 50MB file
        ]

        for filename, content, content_type in malicious_files:
            files = {
                'file': (filename, content, content_type)
            }

            response = self.session.post(
                f"{self.base_url}/api/v1/tasks/{task_id}/attachments",
                files=files,
                headers=headers
            )

            if response.status_code == 201:
                self.vulnerabilities.append({
                    "type": "File Upload Security",
                    "endpoint": f"/api/v1/tasks/{task_id}/attachments",
                    "severity": "HIGH",
                    "details": f"Malicious file {filename} was accepted"
                })

    def _get_auth_token(self, role: str = "user") -> str:
        """Get authentication token for testing"""
        # Register and login a test user
        register_data = {
            "email": f"sectest_{role}@test.com",
            "username": f"sectest_{role}",
            "password": "testpassword123",
            "role": role
        }

        # Try to register (might fail if user exists)
        self.session.post(f"{self.base_url}/api/v1/auth/register", json=register_data)

        # Login
        login_data = {
            "username": register_data["username"],
            "password": register_data["password"]
        }

        response = self.session.post(f"{self.base_url}/api/v1/auth/login", json=login_data)

        if response.status_code == 200:
            return response.json()["access_token"]

        return None

    def run_all_tests(self):
        """Run all security tests"""
        print("Starting security audit...")

        self.test_sql_injection()
        self.test_xss_prevention()
        self.test_authentication_bypass()
        self.test_authorization_escalation()
        self.test_rate_limiting()
        self.test_file_upload_security()

        return self.vulnerabilities

    def generate_report(self) -> str:
        """Generate security audit report"""
        report = "# Security Audit Report\n\n"

        if not self.vulnerabilities:
            report += "✅ No vulnerabilities found!\n"
            return report

        # Group by severity
        critical = [v for v in self.vulnerabilities if v["severity"] == "CRITICAL"]
        high = [v for v in self.vulnerabilities if v["severity"] == "HIGH"]
        medium = [v for v in self.vulnerabilities if v["severity"] == "MEDIUM"]

        report += f"## Summary\n"
        report += f"- Critical: {len(critical)}\n"
        report += f"- High: {len(high)}\n"
        report += f"- Medium: {len(medium)}\n\n"

        for severity, vulns in [("CRITICAL", critical), ("HIGH", high), ("MEDIUM", medium)]:
            if vulns:
                report += f"## {severity} Vulnerabilities\n\n"
                for vuln in vulns:
                    report += f"### {vuln['type']}\n"
                    report += f"- **Endpoint**: {vuln['endpoint']}\n"
                    if 'payload' in vuln:
                        report += f"- **Payload**: `{vuln['payload']}`\n"
                    if 'details' in vuln:
                        report += f"- **Details**: {vuln['details']}\n"
                    report += "\n"

        return report

# Usage example
if __name__ == "__main__":
    tester = SecurityTester("http://localhost:8000")
    vulnerabilities = tester.run_all_tests()

    report = tester.generate_report()
    print(report)

    # Save report to file
    with open("security_audit_report.md", "w") as f:
        f.write(report)
```

## Definition of Done
- [ ] Load testing framework implemented with Locust
- [ ] Load tests simulate 100+ concurrent users
- [ ] Performance benchmarks documented
- [ ] Response time percentiles measured
- [ ] Throughput metrics collected
- [ ] Security audit completed
- [ ] Vulnerability assessment performed
- [ ] Security report generated
- [ ] Performance optimization recommendations
- [ ] Security remediation plan created

## Files to Create
- `tests/load/locustfile.py`
- `tests/load/scenarios.py`
- `tests/security/security_tests.py`
- `tests/load/run_load_tests.sh`
- `docs/PERFORMANCE_BENCHMARKS.md`
- `docs/SECURITY_AUDIT_REPORT.md`

## Load Testing Metrics
### Response Time Targets
- **50th percentile**: < 200ms
- **95th percentile**: < 500ms
- **99th percentile**: < 1000ms

### Throughput Targets
- **Read operations**: > 1000 RPS
- **Write operations**: > 200 RPS
- **Authentication**: > 100 RPS

### Concurrency Targets
- **100 concurrent users**: No degradation
- **500 concurrent users**: < 10% degradation
- **1000 concurrent users**: < 25% degradation

## Security Testing Areas
### Authentication Security
- Password strength requirements
- JWT token security
- Session management
- Brute force protection

### Authorization Security
- Role-based access control
- Resource ownership validation
- Admin privilege escalation
- Cross-user data access

### Input Validation Security
- SQL injection prevention
- XSS prevention
- File upload validation
- Parameter tampering

### Infrastructure Security
- HTTPS enforcement
- CORS configuration
- Rate limiting
- Error message disclosure
