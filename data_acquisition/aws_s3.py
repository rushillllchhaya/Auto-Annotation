import os
import boto3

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

def download_from_s3(s3_client, bucket, prefix, output_dir, limit=500):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Created directory: {output_dir}")
        
    print(f"Listing objects in {bucket}/{prefix}...")
    try:
        paginator = s3_client.get_paginator('list_objects_v2')
        pages = paginator.paginate(Bucket=bucket, Prefix=prefix)
        
        count = 0
        for page in pages:
            if 'Contents' not in page:
                continue
                
            for obj in page['Contents']:
                if count >= limit:
                    print(f"Reached limit of {limit} images.")
                    return
                
                key = obj['Key']
                filename = os.path.basename(key)
                
                if not filename or not filename.lower().endswith(('.jpg', '.jpeg', '.png')):
                    continue
                    
                local_path = os.path.join(output_dir, filename)
                
                if os.path.exists(local_path):
                    count += 1
                    continue
                    
                # print(f"Downloading {filename}...")
                try:
                    s3_client.download_file(bucket, key, local_path)
                    count += 1
                    if count % 10 == 0:
                        print(f"Downloaded {count} images...")
                except Exception as e:
                    print(f"Failed to download {key}: {e}")
                    
        print(f"Finished. Total downloaded/checked: {count}")
        
    except Exception as e:
        print(f"Error: {e}")

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    env_path = os.path.join(base_dir, ".env")
    
    # Load credentials
    env = load_env(env_path)
    aws_access_key = env.get('AWS_ACCESS_KEY_ID')
    aws_secret_key = env.get('AWS_SECRET_ACCESS_KEY')
    
    if not aws_access_key or not aws_secret_key:
        print("Error: AWS credentials not found in .env")
        return

    s3 = boto3.client(
        's3',
        aws_access_key_id=aws_access_key,
        aws_secret_access_key=aws_secret_key
    )
    
    bucket_name = "wi-dataset"
    
    # Task 1
    prefix1 = "IN-UMBERGAUM-LP-24-09-2025-VU0001/images/"
    dir1 = os.path.join(base_dir, "Umbergaum_1")
    print(f"--- Starting Task 1: {prefix1} -> {dir1} ---")
    download_from_s3(s3, bucket_name, prefix1, dir1, limit=1000)
    
    # Task 2
    prefix2 = "IN-UMBERGAUM-LP-24-09-2025-VU0002/images/"
    dir2 = os.path.join(base_dir, "Umbergaum_2")
    print(f"\n--- Starting Task 2: {prefix2} -> {dir2} ---")
    download_from_s3(s3, bucket_name, prefix2, dir2, limit=1000)

if __name__ == "__main__":
    main()