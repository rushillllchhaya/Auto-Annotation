import subprocess
import sys
from pathlib import Path

# --------------------------------------------------
# CONFIG
# --------------------------------------------------
SCRIPT_1 = "auto_yolo_polygon.py"
SCRIPT_2 = "Portfolio.py"
SCRIPT_3 = "mapping.py"
SCRIPT_4 = "final_annotation_mapping.py"
# SCRIPT_5 = "final_mapping_v3.py"

PYTHON = sys.executable  # uses current venv python

# --------------------------------------------------
# RUNNER
# --------------------------------------------------
def run_script(script_name):
    script_path = Path(script_name)

    if not script_path.exists():
        raise FileNotFoundError(f"❌ Script not found: {script_name}")

    print(f"\n🚀 Running: {script_name}")
    result = subprocess.run(
        [PYTHON, script_name],
        check=True
    )

    if result.returncode != 0:
        raise RuntimeError(f"❌ Failed: {script_name}")

    print(f"✅ Completed: {script_name}")


# --------------------------------------------------
# MAIN
# --------------------------------------------------
if __name__ == "__main__":

    print("====================================")
    print(" AUTO ANNOTATION PIPELINE STARTED")
    print("====================================")

    # Step 1: S3 → YOLO → COCO → Crop
    run_script(SCRIPT_1)

    # Step 2: Portfolio inference
    run_script(SCRIPT_2)



    # # Step 3: Label mapping
    # run_script(SCRIPT_3)

    # # Step 4: Final official category mapping
    # run_script(SCRIPT_4)
    # # Step 5: Final normalization
    # run_script(SCRIPT_5)
    

    print("\n====================================")
    print(" PIPELINE COMPLETED SUCCESSFULLY")
    print("====================================")
