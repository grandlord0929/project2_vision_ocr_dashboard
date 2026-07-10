import os
import csv
import sys

def main():
    # Force output encoding if possible, or use safe ASCII characters
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

    print("=" * 60)
    print(" [OCR Dashboard Practice Project Setup] ")
    print("=" * 60)

    # 1. Define paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    csv_path = os.path.join(base_dir, "data", "source_structured", "ground_truth_multimodal_240.csv")
    receipts_dir = os.path.join(base_dir, "data", "input_images", "receipts")
    surveys_dir = os.path.join(base_dir, "data", "input_images", "surveys")

    required_folders = [
        os.path.join(base_dir, "data", "ocr"),
        os.path.join(base_dir, "data", "processed"),
        os.path.join(base_dir, "reports"),
        os.path.join(base_dir, "app")
    ]

    errors = []

    # 2. Verify source data
    print("\n[Step 1] Verifying source data...")
    if os.path.exists(csv_path):
        print(f"[OK] Found ground truth CSV: {csv_path}")
        try:
            with open(csv_path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                header = next(reader)
                rows = list(reader)
                print(f"  - CSV Header: {header}")
                print(f"  - Total records in CSV: {len(rows)}")
        except Exception as e:
            errors.append(f"Failed to read CSV file: {e}")
    else:
        errors.append(f"Missing ground truth CSV at: {csv_path}")

    # 3. Verify images
    print("\n[Step 2] Verifying input images...")
    if os.path.exists(receipts_dir):
        receipt_images = [f for f in os.listdir(receipts_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        print(f"[OK] Found receipts folder: {receipts_dir}")
        print(f"  - Found {len(receipt_images)} receipt images (Expected: 120)")
    else:
        errors.append(f"Missing receipts folder at: {receipts_dir}")

    if os.path.exists(surveys_dir):
        survey_images = [f for f in os.listdir(surveys_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        print(f"[OK] Found surveys folder: {surveys_dir}")
        print(f"  - Found {len(survey_images)} survey images (Expected: 120)")
    else:
        errors.append(f"Missing surveys folder at: {surveys_dir}")

    # 4. Create target folders
    print("\n[Step 3] Creating target folders...")
    for folder in required_folders:
        folder_rel = os.path.relpath(folder, base_dir)
        if not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)
            print(f"[OK] Created folder: {folder_rel}/")
        else:
            print(f"[OK] Folder already exists: {folder_rel}/")

    # 5. Summary
    print("\n" + "=" * 60)
    if errors:
        print("[ERROR] SETUP FAILED WITH ERRORS:")
        for err in errors:
            print(f"  - {err}")
    else:
        print("[SUCCESS] SETUP COMPLETED SUCCESSFULLY!")
        print("All required folders are created and ready for Project 2!")
    print("=" * 60)

if __name__ == "__main__":
    main()
