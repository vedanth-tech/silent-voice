"""
SILENTVOICE - Automated Responsive Layout Verification Test
Executes scripts/test_responsive.mjs using headless browser CDP
across the 6 required resolutions:
1. 360x800 (Small Android Mobile)
2. 390x844 (Standard Mobile)
3. 412x915 (Large Android Mobile)
4. 768x1024 (Tablet Portrait)
5. 1366x768 (Laptop)
6. 1920x1080 (Full HD Desktop)
"""

import unittest
import subprocess
import os
import sys

class TestResponsiveLayouts(unittest.TestCase):
    def test_all_screen_resolutions(self):
        script_path = os.path.join(os.path.dirname(__file__), "scripts", "test_responsive.mjs")
        self.assertTrue(os.path.exists(script_path), "test_responsive.mjs script must exist")

        result = subprocess.run(["node", script_path], capture_output=True, text=True, cwd=os.path.dirname(__file__))
        print(result.stdout)
        if result.stderr:
            print("STDERR:\n", result.stderr)

        self.assertEqual(result.returncode, 0, f"Responsive test failed with return code {result.returncode}")
        self.assertIn("ALL 6/6 SCREEN RESOLUTIONS TESTED AND PASSED CLEANLY!", result.stdout)

if __name__ == "__main__":
    unittest.main()
