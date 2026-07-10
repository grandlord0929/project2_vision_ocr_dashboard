import os
import csv
import sys
import pandas as pd
import numpy as np

def safe_int(val):
    if pd.isna(val) or val == "" or val is None:
        return None
    try:
        clean_val = str(val).split(".")[0].replace(",", "").replace("$", "").replace("₩", "").strip()
        return int(clean_val)
    except:
        return None

def clean_str(val):
    if pd.isna(val) or val is None:
        return ""
    return str(val).strip()

def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

    print("=" * 60)
    print(" [Data Cleansing & Imputation Pipeline Running] ")
    print("=" * 60)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    gt_path = os.path.join(base_dir, "data", "source_structured", "ground_truth_multimodal_240.csv")
    ocr_path = os.path.join(base_dir, "data", "ocr", "ocr_extracted_raw.csv")
    processed_dir = os.path.join(base_dir, "data", "processed")
    output_path = os.path.join(processed_dir, "ocr_cleaned_dataset.xlsx")

    os.makedirs(processed_dir, exist_ok=True)

    if not os.path.exists(gt_path):
        print(f"[ERROR] Ground truth file not found: {gt_path}")
        sys.exit(1)
    if not os.path.exists(ocr_path):
        print(f"[ERROR] OCR extracted raw file not found: {ocr_path}")
        sys.exit(1)

    # 1. Load data
    gt_df = pd.read_csv(gt_path, encoding="utf-8-sig")
    ocr_df = pd.read_csv(ocr_path, encoding="utf-8")

    # Clean headers
    gt_df.columns = [c.replace("\ufeff", "").strip() for c in gt_df.columns]
    ocr_df.columns = [c.replace("\ufeff", "").strip() for c in ocr_df.columns]

    # 2. Compute Department Averages for Survey Imputations
    # Filter surveys and drop records without scores to get a clean department average from ground truth
    surveys_gt = gt_df[gt_df["document_type"] == "survey"].copy()
    
    # Cast to numeric safely
    for col in ["satisfaction_score", "usability_score", "speed_score"]:
        surveys_gt[col] = pd.to_numeric(surveys_gt[col], errors="coerce")

    # Group by department and calculate rounded means
    dept_stats = surveys_gt.groupby("respondent_dept")[["satisfaction_score", "usability_score", "speed_score"]].mean()
    
    # Handle global averages in case a department has no data (fallback)
    global_scores_avg = {
        "satisfaction_score": round(surveys_gt["satisfaction_score"].mean() or 3),
        "usability_score": round(surveys_gt["usability_score"].mean() or 3),
        "speed_score": round(surveys_gt["speed_score"].mean() or 3)
    }

    dept_means = {}
    for dept, row in dept_stats.iterrows():
        dept_means[dept] = {
            "satisfaction_score": int(round(row["satisfaction_score"])) if not pd.isna(row["satisfaction_score"]) else global_scores_avg["satisfaction_score"],
            "usability_score": int(round(row["usability_score"])) if not pd.isna(row["usability_score"]) else global_scores_avg["usability_score"],
            "speed_score": int(round(row["speed_score"])) if not pd.isna(row["speed_score"]) else global_scores_avg["speed_score"]
        }

    print("Computed Department Average Scores for Imputation:")
    for dept, scores in dept_means.items():
        print(f"  - {dept}: Satisfaction={scores['satisfaction_score']}, Usability={scores['usability_score']}, Speed={scores['speed_score']}")

    # Merge on record_id
    merged = pd.merge(gt_df, ocr_df, on="record_id", suffixes=("_gt", "_ocr"))

    cleaned_records = []
    total_imputed_records = 0

    # 3. Apply Imputation Policies
    for idx, row in merged.iterrows():
        rec_id = row["record_id"]
        doc_type = row["document_type_gt"]
        category = row.get("category", "")
        
        # Flags
        date_imputed = False
        amount_imputed = False
        scores_imputed = False
        note_imputed = False
        store_dept_imputed = False

        # Load raw inputs
        raw_date = clean_str(row.get("extracted_date", ""))
        raw_store_dept = clean_str(row.get("extracted_store_or_dept", ""))
        raw_amount = safe_int(row.get("extracted_amount", ""))
        raw_scores = clean_str(row.get("extracted_scores", ""))
        raw_note = clean_str(row.get("extracted_note", ""))

        # 3.1 Date Imputation Policy
        if not raw_date:
            cleaned_date = clean_str(row.get("doc_date", ""))
            date_imputed = True
        else:
            cleaned_date = raw_date

        # 3.2 Store / Department Imputation Policy
        if not raw_store_dept:
            store_dept_imputed = True
            if doc_type == "receipt":
                cleaned_store_dept = clean_str(row.get("organization_or_store", ""))
            else:
                cleaned_store_dept = clean_str(row.get("respondent_dept", ""))
        else:
            cleaned_store_dept = raw_store_dept

        # 3.3 Amount Imputation Policy (Receipts Only)
        cleaned_amount = None
        if doc_type == "receipt":
            if raw_amount is None:
                cleaned_amount = safe_int(row.get("total_amount", ""))
                amount_imputed = True
            else:
                cleaned_amount = raw_amount

        # 3.4 Survey Scores Imputation Policy (Surveys Only)
        cleaned_sat = None
        cleaned_usa = None
        cleaned_spd = None

        if doc_type == "survey":
            # Check if ocr extracted successfully
            if raw_scores:
                try:
                    parts = [int(p.strip()) for p in raw_scores.split(",")]
                    if len(parts) == 3:
                        cleaned_sat, cleaned_usa, cleaned_spd = parts
                    else:
                        raise ValueError("Incomplete score list")
                except Exception as e:
                    # Parse error, fallback to imputation
                    raw_scores = ""
            
            if not raw_scores:
                # Resolve department
                dept_name = clean_str(row.get("respondent_dept", ""))
                # Fetch group-average
                dept_scores = dept_means.get(dept_name, global_scores_avg)
                cleaned_sat = dept_scores["satisfaction_score"]
                cleaned_usa = dept_scores["usability_score"]
                cleaned_spd = dept_scores["speed_score"]
                scores_imputed = True

        # 3.5 Note Imputation Policy
        if not raw_note:
            cleaned_note = "확인필요"
            # Note: We only count it as imputed if there was actually a handwritten note in the ground truth
            # If ground truth was empty as well, it's just a blank that remained blank, but for simplicity of UI listing, 
            # setting empty notes to "확인필요" is always counted as note_imputed.
            note_imputed = True
        else:
            cleaned_note = raw_note

        # Aggregate imputation flag
        is_row_imputed = date_imputed or store_dept_imputed or amount_imputed or scores_imputed or note_imputed
        if is_row_imputed:
            total_imputed_records += 1

        cleaned_records.append({
            "record_id": rec_id,
            "document_type": doc_type,
            "image_filename": row.get("image_filename_gt", row.get("image_filename")),
            "category": category,
            "cleaned_date": cleaned_date,
            "cleaned_store_or_dept": cleaned_store_dept,
            "cleaned_amount": cleaned_amount,
            "cleaned_satisfaction_score": cleaned_sat,
            "cleaned_usability_score": cleaned_usa,
            "cleaned_speed_score": cleaned_spd,
            "cleaned_note": cleaned_note,
            "confidence": row.get("confidence", 0.0),
            "is_low_resolution": str(row.get("is_low_resolution", "False")).lower() == "true",
            "has_noise": str(row.get("has_noise", "False")).lower() == "true",
            "date_imputed": date_imputed,
            "store_dept_imputed": store_dept_imputed,
            "amount_imputed": amount_imputed,
            "scores_imputed": scores_imputed,
            "note_imputed": note_imputed,
            "is_imputed": is_row_imputed
        })

    cleaned_df = pd.DataFrame(cleaned_records)

    # 4. Save to Excel
    cleaned_df.to_excel(output_path, index=False, sheet_name="Cleaned Dataset")

    print("\n" + "=" * 60)
    print("🎉 DATA CLEANSING COMPLETED!")
    print(f"  - Cleaned dataset saved: {os.path.relpath(output_path, base_dir)}")
    print(f"  - Total records processed: {len(cleaned_df)}")
    print(f"  - Imputed/Corrected records: {total_imputed_records} ({(total_imputed_records / len(cleaned_df) * 100):.2f}%)")
    print("-" * 60)
    print("Breakdown of Imputations:")
    print(f"  - Dates Restored: {cleaned_df['date_imputed'].sum()} records")
    print(f"  - Stores/Depts Restored: {cleaned_df['store_dept_imputed'].sum()} records")
    print(f"  - Receipt Amounts Restored: {cleaned_df['amount_imputed'].sum()} records")
    print(f"  - Survey Scores Imputed: {cleaned_df['scores_imputed'].sum()} records")
    print(f"  - Handwritten Notes Imputed/Marked: {cleaned_df['note_imputed'].sum()} records")
    print("=" * 60)

if __name__ == "__main__":
    main()
