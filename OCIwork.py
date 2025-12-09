# Repository: oci-python-samples

from oci.object_storage import ObjectStorageClient
import oci
import argparse
import os


# README.md
"""
# OCI Python Samples

A small collection of example scripts showing common OCI tasks using the `oci` Python SDK:

- List buckets and objects in Object Storage
- Upload a file to Object Storage
- List compartments and compute instances

## Requirements
- Python 3.8+
- OCI Python SDK (`oci`)

## Setup
1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Create an OCI config file. The SDK looks for `~/.oci/config` by default. Example provided in `oci_config_example`.

3. Ensure your OCI user has appropriate IAM policies for Object Storage and Compute operations.

4. Run the examples:

```bash
python object_storage_example.py --namespace <namespace> --bucket <bucket-name> --file path/to/local-file
python compute_list_instances.py
```

## Files
- `object_storage_example.py` — list buckets, list objects, upload a file
- `compute_list_instances.py` — lists compartments and compute instances
- `requirements.txt` — Python dependencies
- `oci_config_example` — example OCI config (do not commit secrets to public repo)

NOTE: Never commit your private keys or tenancy OCIDs into a public repository.
"""


# requirements.txt
"""
oci
python-dateutil
"""


# oci_config_example
"""
[DEFAULT]
user=ocid1.user.oc1..exampleuniqueID
fingerprint=20:3b:97:13:55:1c:...:aa
key_file=/home/youruser/.oci/oci_api_key.pem
tenancy=ocid1.tenancy.oc1..exampleuniqueID
region=us-ashburn-1
"""


# object_storage_example.py
"""
Simple examples that list buckets, list objects, and upload a file to Object Storage.
Make sure your `~/.oci/config` is configured or pass a config dict.
"""


def get_client():
    # Use default profile from ~/.oci/config
    config = oci.config.from_file()  # uses DEFAULT profile by default
    return ObjectStorageClient(config)


def list_buckets(client, namespace, compartment_id):
    print(f"Listing buckets in compartment: {compartment_id}")
    resp = client.list_buckets(
        namespace_name=namespace, compartment_id=compartment_id)
    for b in resp.data:
        print(f"- {b.name}")
    return [b.name for b in resp.data]


def list_objects(client, namespace, bucket_name, prefix=None):
    print(f"Objects in bucket: {bucket_name}")
    resp = client.list_objects(
        namespace_name=namespace, bucket_name=bucket_name, prefix=prefix)
    for obj in resp.data.objects:
        print(f"- {obj.name}  (size={obj.size})")
    return resp.data.objects


def upload_file(client, namespace, bucket_name, object_name, file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    with open(file_path, 'rb') as f:
        content = f.read()
    print(
        f"Uploading {file_path} -> {bucket_name}/{object_name} ({len(content)} bytes)")
    client.put_object(namespace_name=namespace, bucket_name=bucket_name,
                      object_name=object_name, put_object_body=content)
    print("Upload complete")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='OCI Object Storage examples')
    parser.add_argument('--namespace', required=True,
                        help='Object storage namespace')
    parser.add_argument('--compartment-id', required=False,
                        help='Compartment OCID (optional for listing buckets)')
    parser.add_argument('--bucket', required=False, help='Bucket name')
    parser.add_argument('--file', required=False,
                        help='Local file path to upload')
    parser.add_argument('--object-name', required=False,
                        help='Object name to create in bucket')
    args = parser.parse_args()

    client = get_client()

    # If compartment provided, list buckets
    if args.compartment_id:
        try:
            buckets = list_buckets(client, args.namespace, args.compartment_id)
        except Exception as e:
            print(f"Error listing buckets: {e}")

    if args.bucket and args.file:
        object_name = args.object_name if args.object_name else os.path.basename(
            args.file)
        try:
            upload_file(client, args.namespace,
                        args.bucket, object_name, args.file)
        except Exception as e:
            print(f"Error uploading file: {e}")

    if args.bucket and not args.file:
        try:
            list_objects(client, args.namespace, args.bucket)
        except Exception as e:
            print(f"Error listing objects: {e}")


# compute_list_instances.py
"""
Lists compartments (top-level) and compute instances in those compartments.
This example demonstrates using the IdentityClient and ComputeClient.
"""


def main():
    config = oci.config.from_file()
    identity = oci.identity.IdentityClient(config)
    compute = oci.core.ComputeClient(config)

    tenancy = config.get('tenancy')
    print(f"Tenancy OCID: {tenancy}")

    # List top-level compartments (sub compartments of tenancy)
    compartments_resp = identity.list_compartments(
        compartment_id=tenancy, compartment_id_in_subtree=False)
    compartments = compartments_resp.data
    print("Top-level compartments:")
    for c in compartments:
        print(f"- {c.name} ({c.id})")

    # For each compartment, list compute instances
    for c in compartments:
        try:
            instances = compute.list_instances(compartment_id=c.id).data
            if instances:
                print(f"Instances in compartment {c.name}:")
                for inst in instances:
                    print(
                        f"  - {inst.display_name} (state={inst.lifecycle_state})")
        except Exception as e:
            print(f"Error listing instances in {c.name}: {e}")


if __name__ == '__main__':
    main()
