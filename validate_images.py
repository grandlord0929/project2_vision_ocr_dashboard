import os
import csv
import sys

def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

    print("=" * 60)
    print(" [OCR Data & Image Validation Running] ")
    print("=" * 60)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "data", "source_structured", "ground_truth_multimodal_240.csv")
    report_dir = os.path.join(base_dir, "reports")
    report_path = os.path.join(report_dir, "data_image_validation_report.txt")

    # Ensure report folder exists
    os.makedirs(report_dir, exist_ok=True)

    if not os.path.exists(csv_path):
        print(f"[ERROR] Ground truth CSV not found at: {csv_path}")
        sys.exit(1)

    # Variables for validation
    record_ids = []
    seen_ids = set()
    duplicate_ids = []
    
    missing_files = []
    invalid_extensions = []
    
    total_records = 0
    valid_records_count = 0

    valid_extensions = {".jpg", ".jpeg", ".png"}

    # Read and validate
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            total_records += 1
            rec_id = row.get("record_id") or row.get("\ufeffrecord_id")
            image_filename = row.get("image_filename")

            # 1. Uniqueness check
            if rec_id:
                if rec_id in seen_ids:
                    duplicate_ids.append({
                        "line": idx + 1,
                        "record_id": rec_id,
                        "image_filename": image_filename
                    })
                else:
                    seen_ids.add(rec_id)
                record_ids.append(rec_id)
            else:
                duplicate_ids.append({
                    "line": idx + 1,
                    "record_id": "MISSING_ID",
                    "image_filename": image_filename
                })

            # 2. File existence check
            is_valid_file = True
            if image_filename:
                # Resolve relative path
                full_image_path = os.path.join(base_dir, image_filename.replace("/", os.sep))
                if not os.path.exists(full_image_path):
                    missing_files.append({
                        "line": idx + 1,
                        "record_id": rec_id,
                        "image_filename": image_filename,
                        "expected_path": full_image_path
                    })
                    is_valid_file = False
                
                # 3. Extension check
                _, ext = os.path.splitext(image_filename.lower())
                if ext not in valid_extensions:
                    invalid_extensions.append({
                        "line": idx + 1,
                        "record_id": rec_id,
                        "image_filename": image_filename,
                        "extension": ext
                    })
                    is_valid_file = False
            else:
                missing_files.append({
                    "line": idx + 1,
                    "record_id": rec_id,
                    "image_filename": "EMPTY",
                    "expected_path": "EMPTY"
                })
                is_valid_file = False

            if is_valid_file and rec_id not in [d["record_id"] for d in duplicate_ids]:
                valid_records_count += 1

    # Format the report
    report_content = []
    report_content.append("=" * 80)
    report_content.append("         DATA & IMAGE VALIDATION INTEGRITY REPORT")
    report_content.append("=" * 80)
    report_content.append(f"Date of Validation: 2026-07-10")
    report_content.append(f"CSV Path: {os.path.relpath(csv_path, base_dir)}")
    report_content.append(f"Total CSV Records Analyzed: {total_records}")
    report_content.append(f"Valid and Matched Records: {valid_records_count}")
    report_content.append(f"Integrity Pass Rate: {(valid_records_count / total_records * 100):.2f}%")
    report_content.append("\n" + "-" * 50)
    report_content.append("SUMMARY OF ISSUES")
    report_content.append("-" * 50)
    report_content.append(f"1. Duplicate record_id Count: {len(duplicate_ids)}")
    report_content.append(f"2. Missing Image Files Count: {len(missing_files)}")
    report_content.append(f"3. Invalid/Unsupported Extensions Count: {len(invalid_extensions)}")
    report_content.append("\n" + "=" * 80)

    # Duplicate IDs Section
    report_content.append("DETAIL: DUPLICATE RECORD IDs")
    report_content.append("=" * 80)
    if duplicate_ids:
        report_content.append(f"{'Line':<8} | {'Record ID':<15} | {'Image Filename':<50}")
        report_content.append("-" * 80)
        for d in duplicate_ids:
            report_content.append(f"{d['line']:<8} | {d['record_id']:<15} | {d['image_filename']:<50}")
    else:
        report_content.append("No duplicate record_id values found. Perfect!")
    report_content.append("\n" + "=" * 80)

    # Missing Image Files Section
    report_content.append("DETAIL: MISSING IMAGE FILES")
    report_content.append("=" * 80)
    if missing_files:
        report_content.append(f"{'Line':<8} | {'Record ID':<15} | {'Expected Image Path':<50}")
        report_content.append("-" * 80)
        for m in missing_files:
            report_content.append(f"{m['line']:<8} | {m['record_id']:<15} | {m['image_filename']:<50}")
    else:
        report_content.append("All referenced image files exist locally. Perfect!")
    report_content.append("\n" + "=" * 80)

    # Invalid Extensions Section
    report_content.append("DETAIL: INVALID EXTENSIONS")
    report_content.append("=" * 80)
    if invalid_extensions:
        report_content.append(f"{'Line':<8} | {'Record ID':<15} | {'Extension':<10} | {'Image Filename':<40}")
        report_content.append("-" * 80)
        for i in invalid_extensions:
            report_content.append(f"{i['line']:<8} | {i['record_id']:<15} | {i['extension']:<10} | {i['image_filename']:<40}")
    else:
        report_content.append("All image files have valid and supported extensions. Perfect!")
    report_content.append("\n" + "=" * 80)

    # Write report file
    with open(report_path, "w", encoding="utf-8") as f_out:
        f_out.write("\n".join(report_content))

    print(f"[OK] Validation finished! Report saved to {os.path.relpath(report_path, base_dir)}")
    print(f"  - Total processed: {total_records}")
    print(f"  - Duplicates: {len(duplicate_ids)}")
    print(f"  - Missing files: {len(missing_files)}")
    print(f"  - Invalid extensions: {len(invalid_extensions)}")

if __name__ == "__main__":
    main()
