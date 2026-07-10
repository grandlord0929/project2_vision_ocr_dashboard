import os
import cv2
import sys
import numpy as np

def preprocess_image(input_path, output_path):
    # Read the image safely even if the path contains non-ASCII (Korean) characters
    try:
        img_array = np.fromfile(input_path, np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
    except Exception as e:
        raise ValueError(f"Failed to read image via numpy: {e}")
        
    if img is None:
        raise ValueError(f"cv2.imdecode returned None for: {input_path}")

    # 2. Grayscale conversion
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 3. Contrast enhancement using CLAHE
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)

    # 4. Noise removal using Gaussian Blur
    denoised = cv2.GaussianBlur(enhanced, (3, 3), 0)

    # 5. Adaptive Thresholding to binarize (Black & White)
    thresh = cv2.adaptiveThreshold(
        denoised,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,
        2
    )

    # Save the preprocessed image safely even with non-ASCII paths
    try:
        ext = os.path.splitext(output_path)[1]
        _, img_write_array = cv2.imencode(ext, thresh)
        img_write_array.tofile(output_path)
    except Exception as e:
        raise ValueError(f"Failed to write image via numpy: {e}")

def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

    print("=" * 60)
    print(" [OpenCV Document Image Preprocessing Running (Safe-Path Mode)] ")
    print("=" * 60)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    input_base_dir = os.path.join(base_dir, "data", "input_images")
    output_base_dir = os.path.join(base_dir, "data", "ocr", "preprocessed_images")

    categories = ["receipts", "surveys"]
    total_processed = 0

    for cat in categories:
        input_cat_dir = os.path.join(input_base_dir, cat)
        output_cat_dir = os.path.join(output_base_dir, cat)

        # Ensure output category directory exists
        os.makedirs(output_cat_dir, exist_ok=True)

        if not os.path.exists(input_cat_dir):
            print(f"[WARN] Input category directory not found: {input_cat_dir}")
            continue

        images = [f for f in os.listdir(input_cat_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        print(f"\nProcessing category '{cat}' ({len(images)} images)...")

        for img_name in images:
            input_img_path = os.path.join(input_cat_dir, img_name)
            output_img_path = os.path.join(output_cat_dir, img_name)

            try:
                preprocess_image(input_img_path, output_img_path)
                total_processed += 1
                if total_processed % 40 == 0:
                    print(f"  - Progress: {total_processed} / 240 images preprocessed")
            except Exception as e:
                print(f"  [ERROR] Failed processing {img_name}: {e}")

    print("\n" + "=" * 60)
    print("🎉 PREPROCESSING COMPLETED!")
    print(f"  - Successfully processed: {total_processed} / 240 images")
    print(f"  - Output folder: {os.path.relpath(output_base_dir, base_dir)}")
    print("=" * 60)

if __name__ == "__main__":
    main()
