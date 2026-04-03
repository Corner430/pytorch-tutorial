"""Tests for start.sh script behavior"""
import os
import subprocess
import time
import signal
import pytest


class TestStartScriptExists:
    """Test that start.sh script exists and is executable"""
    
    def test_script_exists(self):
        """Test that start.sh exists in project root"""
        script_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'start.sh')
        assert os.path.exists(script_path), "start.sh should exist in project root"
    
    def test_script_is_executable(self):
        """Test that start.sh has execute permission"""
        script_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'start.sh')
        assert os.access(script_path, os.X_OK), "start.sh should be executable"


class TestStartScriptPortCheck:
    """Test port checking functionality"""
    
    def test_script_detects_port_in_use(self):
        """Test that script detects when port 5000 is already in use"""
        script_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'start.sh')
        
        # Start a dummy process on port 5000
        dummy_process = subprocess.Popen(
            ['python3', '-m', 'http.server', '5000'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        time.sleep(1)  # Wait for server to start
        
        try:
            # Run start.sh, should fail with port in use error
            result = subprocess.run(
                ['bash', script_path],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            assert result.returncode != 0, "Script should fail when port is in use"
            assert "5000" in result.stderr or "5000" in result.stdout, \
                "Error message should mention port 5000"
            assert "in use" in result.stderr.lower() or "in use" in result.stdout.lower() or \
                   "already" in result.stderr.lower() or "already" in result.stdout.lower(), \
                "Error message should indicate port is in use"
        finally:
            # Clean up dummy process
            dummy_process.terminate()
            dummy_process.wait(timeout=5)


class TestStartScriptDependencyCheck:
    """Test dependency checking functionality"""
    
    def test_script_checks_flask_dependency(self):
        """Test that script checks for Flask installation"""
        script_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'start.sh')
        
        # Read script content
        with open(script_path, 'r') as f:
            content = f.read()
        
        # Verify script contains Flask dependency check
        assert 'flask' in content.lower(), "Script should check for Flask dependency"
        assert 'import' in content or 'Flask' in content, \
            "Script should have Python import check"


class TestStartScriptStartup:
    """Test server startup functionality"""
    
    def test_script_starts_server_successfully(self):
        """Test that script starts the server and it responds"""
        script_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'start.sh')
        
        # Start the server using start.sh
        server_process = subprocess.Popen(
            ['bash', script_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            preexec_fn=os.setsid
        )
        
        try:
            # Wait for server to start
            time.sleep(3)
            
            # Check if server is responding
            import urllib.request
            import urllib.error
            
            max_retries = 5
            for i in range(max_retries):
                try:
                    response = urllib.request.urlopen('http://localhost:5000/api/health', timeout=2)
                    assert response.status == 200
                    data = response.read().decode('utf-8')
                    assert '"status":"ok"' in data or '"status": "ok"' in data, \
                        "Health endpoint should return ok status"
                    break
                except urllib.error.URLError:
                    if i < max_retries - 1:
                        time.sleep(1)
                    else:
                        raise AssertionError("Server did not respond to health check")
        finally:
            # Clean up: kill the server process group
            os.killpg(os.getpgid(server_process.pid), signal.SIGTERM)
            server_process.wait(timeout=5)


class TestStartScriptContent:
    """Test script content requirements"""
    
    def test_script_has_shebang(self):
        """Test that script has proper shebang"""
        script_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'start.sh')
        
        with open(script_path, 'r') as f:
            first_line = f.readline().strip()
        
        assert first_line == '#!/bin/bash', "Script should start with #!/bin/bash"
    
    def test_script_uses_set_e(self):
        """Test that script uses set -e for error handling"""
        script_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'start.sh')
        
        with open(script_path, 'r') as f:
            content = f.read()
        
        assert 'set -e' in content, "Script should use 'set -e' for error handling"
    
    def test_script_starts_server_module(self):
        """Test that script starts server.app module"""
        script_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'start.sh')
        
        with open(script_path, 'r') as f:
            content = f.read()
        
        assert 'server.app' in content or 'server' in content, \
            "Script should start the server module"
