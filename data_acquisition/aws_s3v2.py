import os
import json
import boto3

# --------------------------------------------------
# ENV LOADER
# --------------------------------------------------
def load_env(env_path):
    env_vars = {}
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
    return env_vars


# --------------------------------------------------
# LOAD EXCLUDED IMAGES FROM JSONL
# --------------------------------------------------
def load_excluded_images(jsonl_path):
    excluded = set()

    if not os.path.exists(jsonl_path):
        print(f"⚠️ Exclusion file not found: {jsonl_path}")
        return excluded

    with open(jsonl_path, "r") as f:
        for line in f:
            try:
                data = json.loads(line)

                # 🔽 CHANGE THIS KEY IF NEEDED
                name = (
                    data.get("image_name")
                    or data.get("filename")
                    or os.path.basename(data.get("image_path", ""))
                )

                if name:
                    excluded.add(name)

            except json.JSONDecodeError:
                continue

    print(f"Loaded {len(excluded)} excluded images from {jsonl_path}")
    return excluded


# --------------------------------------------------
# DOWNLOAD FROM S3 (WITH EXCLUSION)
# --------------------------------------------------
def download_from_s3(s3_client, bucket, prefix, output_dir, excluded_images):
    os.makedirs(output_dir, exist_ok=True)

    print(f"Listing objects in {bucket}/{prefix} ...")
    paginator = s3_client.get_paginator('list_objects_v2')
    pages = paginator.paginate(Bucket=bucket, Prefix=prefix)

    downloaded = 0
    skipped = 0

    for page in pages:
        if 'Contents' not in page:
            continue

        for obj in page['Contents']:
            key = obj['Key']
            filename = os.path.basename(key)

            if not filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                continue

            if filename in excluded_images:
                skipped += 1
                continue

            local_path = os.path.join(output_dir, filename)

            if os.path.exists(local_path):
                skipped += 1
                continue

            try:
                s3_client.download_file(bucket, key, local_path)
                downloaded += 1

                if downloaded % 50 == 0:
                    print(f"Downloaded {downloaded} images...")

            except Exception as e:
                print(f"❌ Failed: {key} | {e}")

    print(f"✅ Done | Downloaded: {downloaded} | Skipped: {skipped}")


# --------------------------------------------------
# MAIN
# --------------------------------------------------
def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    env_path = os.path.join(base_dir, ".env")

    env = load_env(env_path)
    aws_access_key = env.get('AWS_ACCESS_KEY_ID')
    aws_secret_key = env.get('AWS_SECRET_ACCESS_KEY')

    if not aws_access_key or not aws_secret_key:
        print("❌ AWS credentials not found")
        return

    s3 = boto3.client(
        's3',
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key
    )

    bucket_name = "wi-dataset"

    # --------------------------------------------------
    # LOAD EXCLUSIONS
    # --------------------------------------------------
    exclude_1 = load_excluded_images("Umbergaum_1/Umbergaum_1.jsonl")
    exclude_2 = load_excluded_images("Umbergaum_2/Umbergaum_2.jsonl")

    excluded_images = exclude_1.union(exclude_2)
    print(f"Total excluded images: {len(excluded_images)}")

    # --------------------------------------------------
    # TASK 1
    # --------------------------------------------------
    prefix1 = "IN-UMBERGAUM-LP-24-09-2025-VU0001/images/"
    dir1 = os.path.join(base_dir, "Umbergaum_1")
    print(f"\n--- Task 1 ---")
    download_from_s3(s3, bucket_name, prefix1, dir1, excluded_images)

    # --------------------------------------------------
    # TASK 2
    # --------------------------------------------------
    prefix2 = "IN-UMBERGAUM-LP-24-09-2025-VU0002/images/"
    dir2 = os.path.join(base_dir, "Umbergaum_2")
    print(f"\n--- Task 2 ---")
    download_from_s3(s3, bucket_name, prefix2, dir2, excluded_images)


if __name__ == "__main__":
    main()
