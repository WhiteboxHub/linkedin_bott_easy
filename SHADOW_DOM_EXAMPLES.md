# Shadow DOM Implementation Examples

Complete copy-paste examples for common scenarios in your LinkedIn bot.

---

## Example 1: Basic Button Clicking

### Problem
You want to click the "Easy Apply" button, but it's in shadow DOM.

### ❌ OLD CODE (Fails)
```python
# From modules/clickers_and_finders.py
def wait_span_click(driver, text, time=5.0):
    button = WebDriverWait(driver, time).until(
        EC.presence_of_element_located((By.XPATH, f'.//span[normalize-space(.)="{text}"]'))
    )
    button.click()  # ❌ Fails for shadow DOM elements!
    return button

# In runAiBot.py
wait_span_click(driver, "Easy Apply")  # ❌ May crash
```

### ✅ NEW CODE (Works)
```python
# From modules/clickers_and_finders.py
def wait_span_click_enhanced(driver, text, time=5.0):
    # Implementation handles both light DOM and shadow DOM
    # Try light DOM first, then shadow DOM, then robust click
    ...

# In runAiBot.py
result = wait_span_click_enhanced(driver, "Easy Apply")
if result:
    print("✓ Successfully clicked Easy Apply")
else:
    print("✗ Failed to find/click Easy Apply")
```

---

## Example 2: Application Form Navigation

### Problem
You need to click through multiple pages of an application form. Buttons are in shadow DOM.

### ✅ SOLUTION
```python
from modules.clickers_and_finders import wait_span_click_enhanced
from modules.helpers import print_lg

def submit_application_form(driver):
    '''
    Navigates through a multi-page application form,
    handling shadow DOM buttons.
    '''
    
    page = 1
    while True:
        print_lg(f"Processing application page {page}")
        
        # Answer questions on current page
        # ... your form-filling logic here ...
        
        # Try to click "Next" button
        next_button = wait_span_click_enhanced(driver, "Next", time=5.0)
        if not next_button:
            # No more pages or error occurred
            print_lg("No 'Next' button found. Trying 'Submit'...")
            
            submit_button = wait_span_click_enhanced(driver, "Submit", time=5.0)
            if submit_button:
                print_lg("✓ Application submitted!")
                return True
            else:
                print_lg("✗ Could not find Submit button")
                return False
        
        page += 1
        
        # Safety check - don't loop forever
        if page > 10:
            print_lg("⚠️  Too many pages, aborting")
            return False
```

---

## Example 3: Clicking Multiple Buttons in Sequence

### Problem
You need to click several buttons in order, and some are in shadow DOM.

### ✅ SOLUTION
```python
from modules.clickers_and_finders import wait_span_click_enhanced
from modules.shadow_dom_handler import find_and_click_robust
from modules.helpers import print_lg, buffer

def start_easy_apply(driver):
    '''
    Start an Easy Apply application by clicking through initial buttons.
    '''
    
    buttons_to_click = [
        "Easy Apply",
        "Continue",
        "Next",
    ]
    
    for i, button_text in enumerate(buttons_to_click, 1):
        print_lg(f"Step {i}/{len(buttons_to_click)}: Clicking '{button_text}'")
        
        if not wait_span_click_enhanced(driver, button_text, time=5.0):
            print_lg(f"✗ Failed to click '{button_text}'")
            return False
        
        buffer(2)  # Wait between clicks
    
    print_lg("✓ All buttons clicked successfully!")
    return True
```

---

## Example 4: Handling Buttons That Are Sometimes Hidden

### Problem
A button exists but might be hidden/disabled. You need to try multiple strategies.

### ✅ SOLUTION
```python
from modules.shadow_dom_handler import robust_click, find_in_shadow_root, is_element_visible
from modules.helpers import print_lg
from time import sleep

def click_with_retry(driver, button_text, max_retries=3):
    '''
    Tries to click a button, retrying if it fails.
    Useful for buttons that appear/disappear.
    '''
    
    for attempt in range(1, max_retries + 1):
        print_lg(f"Attempt {attempt}/{max_retries}: Looking for '{button_text}'")
        
        # Try light DOM first, then shadow DOM
        from modules.clickers_and_finders import wait_span_click_enhanced
        element = wait_span_click_enhanced(driver, button_text, time=3.0, click=False)
        
        if element:
            # Check if visible
            if is_element_visible(driver, element):
                print_lg(f"Element is visible, clicking...")
                if robust_click(driver, element, button_text):
                    return True
            else:
                print_lg(f"Element found but not visible, waiting...")
                sleep(1)
                continue
        
        # Element not found yet
        if attempt < max_retries:
            print_lg(f"Not found yet, retrying in 2 seconds...")
            sleep(2)
    
    print_lg(f"✗ Failed to click '{button_text}' after {max_retries} attempts")
    return False
```

---

## Example 5: Debugging a Button Click Failure

### Problem
A button isn't being clicked and you need to debug why.

### ✅ SOLUTION
```python
from modules.shadow_dom_handler import (
    find_in_shadow_root,
    get_element_info,
    is_element_visible,
    is_in_shadow_dom
)
from modules.helpers import print_lg
import json

def debug_button(driver, button_text):
    '''
    Get detailed diagnostics for a button that won't click.
    '''
    
    print_lg(f"\n{'='*60}")
    print_lg(f"DEBUGGING: '{button_text}'")
    print_lg(f"{'='*60}\n")
    
    # Step 1: Try finding in light DOM
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    
    try:
        element = WebDriverWait(driver, 2).until(
            EC.presence_of_element_located(
                (By.XPATH, f'.//span[normalize-space(.)="{button_text}"]')
            )
        )
        print_lg("✓ Found in LIGHT DOM")
    except:
        print_lg("✗ Not in light DOM")
        element = None
    
    # Step 2: Try finding in shadow DOM
    if not element:
        element = find_in_shadow_root(driver, button_text, time=5.0)
        if element:
            print_lg("✓ Found in SHADOW DOM")
        else:
            print_lg("✗ Not in shadow DOM")
            print_lg(f"ERROR: Button '{button_text}' not found anywhere!")
            return False
    
    # Step 3: Get element info
    print_lg("\n[ELEMENT INFO]")
    info = get_element_info(driver, element)
    for key, value in info.items():
        if isinstance(value, dict):
            print_lg(f"  {key}:")
            for k, v in value.items():
                print_lg(f"    {k}: {v}")
        else:
            print_lg(f"  {key}: {value}")
    
    # Step 4: Check if visible
    print_lg("\n[VISIBILITY]")
    visible = is_element_visible(driver, element)
    print_lg(f"  Is visible: {visible}")
    
    if not visible:
        style = info.get('style', {})
        print_lg(f"  Display: {style.get('display')}")
        print_lg(f"  Opacity: {style.get('opacity')}")
        print_lg(f"  Visibility: {style.get('visibility')}")
    
    # Step 5: Check if in shadow DOM
    print_lg("\n[SHADOW DOM]")
    in_shadow = is_in_shadow_dom(driver, element)
    print_lg(f"  In shadow DOM: {in_shadow}")
    
    # Step 6: Try clicking
    print_lg("\n[CLICKING]")
    from modules.shadow_dom_handler import robust_click
    success = robust_click(driver, element, button_text)
    print_lg(f"  Result: {'✓ SUCCESS' if success else '✗ FAILED'}")
    
    print_lg(f"\n{'='*60}\n")
    return success
```

---

## Example 6: Form Field Handling in Shadow DOM

### Problem
Input fields are inside shadow DOM and you can't fill them.

### ✅ SOLUTION
```python
from modules.shadow_dom_handler import find_and_fill_input
from modules.helpers import print_lg

def fill_application_form(driver):
    '''
    Fills common form fields that might be in shadow DOM.
    '''
    
    fields = [
        {
            'placeholder': 'First Name',
            'value': 'John'
        },
        {
            'placeholder': 'Last Name',
            'value': 'Doe'
        },
        {
            'placeholder': 'Email',
            'value': 'john@example.com'
        },
        {
            'placeholder': 'Phone',
            'value': '123-456-7890'
        },
    ]
    
    for field in fields:
        print_lg(f"Filling: {field['placeholder']}")
        
        success = find_and_fill_input(
            driver,
            placeholder=field['placeholder'],
            value=field['value']
        )
        
        if not success:
            print_lg(f"✗ Failed to fill {field['placeholder']}")
            # Decide whether to continue or abort
            # return False
    
    print_lg("✓ Form fields completed")
    return True
```

---

## Example 7: Real-World Application Loop

### Problem
Full application workflow with shadow DOM button handling.

### ✅ SOLUTION
```python
from modules.clickers_and_finders import wait_span_click_enhanced
from modules.shadow_dom_handler import find_and_fill_input, find_and_click_robust
from modules.helpers import print_lg, buffer
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By

def apply_to_job(driver, job_url):
    '''
    Complete workflow for applying to a job with shadow DOM buttons.
    '''
    
    print_lg(f"\n{'='*60}")
    print_lg(f"APPLYING TO JOB: {job_url}")
    print_lg(f"{'='*60}\n")
    
    try:
        # Step 1: Navigate to job
        print_lg("Step 1: Navigating to job page...")
        driver.get(job_url)
        buffer(3)
        
        # Step 2: Click Easy Apply button
        print_lg("Step 2: Clicking 'Easy Apply' button...")
        if not wait_span_click_enhanced(driver, "Easy Apply", time=10.0):
            print_lg("✗ Easy Apply button not found!")
            return False
        buffer(2)
        
        # Step 3: Fill form fields
        print_lg("Step 3: Filling form fields...")
        find_and_fill_input(driver, "First Name", "John")
        find_and_fill_input(driver, "Last Name", "Doe")
        find_and_fill_input(driver, "Phone", "123-456-7890")
        buffer(1)
        
        # Step 4: Navigate through pages
        page = 1
        while page <= 5:  # Max 5 pages
            print_lg(f"Step 4.{page}: Processing page {page}...")
            
            # Look for Next button
            next_button = wait_span_click_enhanced(driver, "Next", time=5.0)
            if not next_button:
                # No Next button, maybe we're on the last page
                print_lg("No 'Next' button found, looking for 'Submit'...")
                break
            
            buffer(1)
            page += 1
        
        # Step 5: Submit application
        print_lg("Step 5: Submitting application...")
        if not wait_span_click_enhanced(driver, "Submit", time=5.0):
            print_lg("✗ Submit button not found!")
            return False
        
        buffer(2)
        
        # Step 6: Verify success
        print_lg("Step 6: Verifying application submitted...")
        try:
            # Look for success message
            WebDriverWait(driver, 5).until(
                EC.presence_of_element_located(
                    (By.XPATH, "//*[contains(text(), 'submitted')]")
                )
            )
            print_lg("✓ Application submitted successfully!")
            return True
        except:
            print_lg("⚠️  Could not verify submission, but continuing...")
            return True
    
    except Exception as e:
        print_lg(f"✗ Error during application: {str(e)}")
        return False
    
    finally:
        print_lg(f"{'='*60}\n")
```

---

## Example 8: Error Recovery with Fallbacks

### Problem
You want robust error handling when buttons fail to click.

### ✅ SOLUTION
```python
from modules.clickers_and_finders import wait_span_click_enhanced
from modules.shadow_dom_handler import find_and_click_robust
from modules.helpers import print_lg, buffer

def click_with_fallback(driver, primary_text, fallback_text=None):
    '''
    Try clicking primary button, fall back to alternative if it fails.
    '''
    
    print_lg(f"Trying to click: '{primary_text}'")
    if wait_span_click_enhanced(driver, primary_text, time=5.0):
        print_lg(f"✓ Clicked '{primary_text}'")
        return True
    
    if fallback_text:
        print_lg(f"Primary button failed, trying fallback: '{fallback_text}'")
        buffer(1)
        
        if wait_span_click_enhanced(driver, fallback_text, time=5.0):
            print_lg(f"✓ Clicked fallback '{fallback_text}'")
            return True
    
    print_lg(f"✗ All button click attempts failed")
    return False

# Usage:
if not click_with_fallback(driver, "Next", "Continue"):
    print_lg("Could not proceed, application failed")
    return False
```

---

## Example 9: Batch Processing Multiple Jobs

### Problem
Apply to multiple jobs, handling shadow DOM buttons for each.

### ✅ SOLUTION
```python
from modules.clickers_and_finders import wait_span_click_enhanced
from modules.helpers import print_lg, buffer

def apply_to_jobs(driver, job_urls):
    '''
    Apply to multiple jobs, with shadow DOM button handling.
    '''
    
    success_count = 0
    failure_count = 0
    
    for i, job_url in enumerate(job_urls, 1):
        print_lg(f"\n{'='*60}")
        print_lg(f"Job {i}/{len(job_urls)}")
        print_lg(f"{'='*60}\n")
        
        try:
            # Navigate
            driver.get(job_url)
            buffer(3)
            
            # Click Easy Apply
            if wait_span_click_enhanced(driver, "Easy Apply", time=10.0):
                # Fill form
                # ... your form logic ...
                
                # Submit
                if wait_span_click_enhanced(driver, "Submit", time=10.0):
                    print_lg(f"✓ Application submitted")
                    success_count += 1
                else:
                    print_lg(f"✗ Failed to submit")
                    failure_count += 1
            else:
                print_lg(f"✗ No Easy Apply button")
                failure_count += 1
        
        except Exception as e:
            print_lg(f"✗ Error: {str(e)}")
            failure_count += 1
        
        buffer(2)
    
    print_lg(f"\n{'='*60}")
    print_lg(f"RESULTS: {success_count} success, {failure_count} failed")
    print_lg(f"{'='*60}\n")
```

---

## Example 10: Integration into Existing Code

### Problem
You want to add shadow DOM support to your existing runAiBot.py

### ✅ SOLUTION
```python
# In runAiBot.py, find and replace this pattern:

# OLD
from modules.clickers_and_finders import wait_span_click

# ... in your code ...
wait_span_click(driver, "Easy Apply")

# NEW
from modules.clickers_and_finders import wait_span_click_enhanced

# ... in your code ...
wait_span_click_enhanced(driver, "Easy Apply")  # Now handles shadow DOM!
```

That's it! Just rename the function calls.

---

## Troubleshooting Guide for Examples

If any example fails, try this debug workflow:

```python
from modules.shadow_dom_handler import debug_button

# Debug the specific button
debug_button(driver, "Easy Apply")

# This will print:
# - Where the button was found (light/shadow DOM)
# - Element properties
# - Visibility status
# - Which click strategy worked
```

---

**Last Updated:** November 18, 2025
**Status:** Ready to Copy-Paste
**Examples:** 10 complete scenarios
