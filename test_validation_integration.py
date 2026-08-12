import requests
import json
import time

BASE_URL = "http://127.0.0.1:8000/api"

def run_integration_test():
    # 1. Test upload of a valid financial document (CSV)
    print("Testing upload of a valid financial document...")
    csv_content = "Transaction Date,Description,Amount\n2026-01-01,Revenue Sale,120000\n2026-01-02,Expenses Vendor,-95000\n"
    files = {"file": (f"test_financial_{int(time.time())}.csv", csv_content, "text/csv")}
    headers = {"Authorization": "Bearer test-session-token-12345"}
    try:
        response = requests.post(f"{BASE_URL}/upload", files=files, headers=headers)
        if response.status_code not in [200, 201]:
            print(f"FAILED to upload: {response.text}")
            return
        doc_id = response.json()["id"]
        print(f"Upload complete. Created Document ID: {doc_id}")
        
        # Check Report status / wait for completion
        completed = False
        for _ in range(10):
            status_resp = requests.get(f"{BASE_URL}/report/{doc_id}/status", headers=headers)
            status = status_resp.json().get("status")
            print(f"Status check: {status}")
            if status == "Completed":
                completed = True
                break
            time.sleep(1)
            
        if completed:
            report_resp = requests.get(f"{BASE_URL}/report/{doc_id}", headers=headers)
            report_data = report_resp.json().get("analysis_json", {})
            validation = report_data.get("validation", {})
            print(f"Validation Result: {json.dumps(validation)}")
            if validation.get("is_financial") is True:
                print("SUCCESS: Valid document accepted!")
            else:
                print("FAILED: Valid document rejected!")
        else:
            print("FAILED: Parser/analysis failed to complete.")
            
    except Exception as e:
        print(f"Error during valid document test: {e}")
        
    print("-" * 50)
    
    # 2. Test upload of a non-financial resume
    print("Testing upload of a non-financial document (Resume)...")
    resume_content = "Resume,John Doe Resume,Senior Full Stack Developer,Experience with programming in python and javascript."
    files = {"file": (f"my_resume_{int(time.time())}.csv", resume_content, "text/csv")}
    try:
        response = requests.post(f"{BASE_URL}/upload", files=files, headers=headers)
        if response.status_code not in [200, 201]:
            print(f"FAILED to upload resume: {response.text}")
            return
        doc_id = response.json()["id"]
        print(f"Upload complete. Created Document ID: {doc_id}")
        
        # Wait for completion
        completed = False
        for _ in range(10):
            status_resp = requests.get(f"{BASE_URL}/report/{doc_id}/status", headers=headers)
            status = status_resp.json().get("status")
            print(f"Status check: {status}")
            if status == "Completed":
                completed = True
                break
            time.sleep(1)
            
        if completed:
            report_resp = requests.get(f"{BASE_URL}/report/{doc_id}", headers=headers)
            report_data = report_resp.json().get("analysis_json", {})
            validation = report_data.get("validation", {})
            print(f"Validation Result: {json.dumps(validation)}")
            if validation.get("is_financial") is False:
                print("SUCCESS: Resume was correctly rejected!")
            else:
                print("FAILED: Resume was incorrectly accepted!")
        else:
            print("FAILED: Analysis failed to complete.")
            
    except Exception as e:
        print(f"Error during resume document test: {e}")

if __name__ == "__main__":
    run_integration_test()
