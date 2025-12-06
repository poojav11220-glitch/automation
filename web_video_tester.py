#!/usr/bin/env python3
"""
Web-based Video Testing Automation using Selenium
"""
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.chrome.options import Options
import time
import json


class WebVideoTester:
    def __init__(self, headless=False):
        self.setup_driver(headless)
        self.test_results = []

    def setup_driver(self, headless):
        """Setup Chrome driver with media permissions"""
        chrome_options = Options()

        if headless:
            chrome_options.add_argument('--headless')

        # Media permissions
        chrome_options.add_argument('--use-fake-ui-for-media-stream')
        chrome_options.add_argument('--autoplay-policy=no-user-gesture-required')
        chrome_options.add_argument('--disable-web-security')

        self.driver = webdriver.Chrome(options=chrome_options)
        self.wait = WebDriverWait(self.driver, 10)

    def test_video_element(self, video_url, test_name="Video Test"):
        """Test HTML5 video element functionality"""
        print(f"Testing: {test_name}")

        # Create test page with video element
        test_html = f"""
        <html>
        <body>
            <video id='video' width='640' controls autoplay>
                <source src='{video_url}' type='video/mp4'>
            </video>
        </body>
        </html>
        """

        # Save temporary test HTML file
        with open("video_test.html", "w") as file:
            file.write(test_html)

        self.driver.get("file://" + os.path.abspath("video_test.html"))

        video = self.driver.find_element(By.ID, "video")
        time.sleep(2)

        # Check if playing
        is_paused = self.driver.execute_script("return arguments[0].paused;", video)

        result = {
            "test_name": test_name,
            "video_url": video_url,
            "is_playing": not is_paused,
            "timestamp": time.time()
        }

        self.test_results.append(result)
        print("Result:", result)
        return result
