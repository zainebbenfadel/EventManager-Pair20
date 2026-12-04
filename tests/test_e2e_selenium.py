from datetime import date, timedelta

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    driver = webdriver.Chrome(options=options)
    yield driver
    driver.quit()


def test_index_page(driver):
    driver.get('http://localhost/index.html')
    assert 'Event Manager' in driver.title
    assert 'Catalog' in driver.find_element(By.TAG_NAME, 'h1').text


def test_create_event_workflow(driver):
    future_date = (date.today() + timedelta(days=30)).isoformat()  # API rejects past dates

    driver.get('http://localhost/create-event.html')
    driver.find_element(By.ID, 'title').send_keys('DevOps Summit 2026')
    driver.find_element(By.ID, 'location').send_keys('Constantine')
    driver.find_element(By.ID, 'capacity').send_keys('150')
    # set the date by JS so it works for both type="text" and type="date" inputs
    driver.execute_script(
        "document.getElementById('date').value = arguments[0];", future_date)
    driver.find_element(By.ID, 'submit-btn').click()

    try:
        WebDriverWait(driver, 10).until(EC.url_contains('event-details'))
    except Exception:
        shown = driver.execute_script(
            "const e = document.getElementById('error-msg'); return e ? e.textContent : 'no #error-msg element on page';")
        pytest.fail(f"No redirect. URL={driver.current_url} | page message={shown!r}")
    assert 'event-details' in driver.current_url