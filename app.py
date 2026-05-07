import os
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

import boto3
from botocore.client import Config
from werkzeug.utils import secure_filename

# ---------------------------------------------------
# Flask Config
# ---------------------------------------------------

app = Flask(__name__)
app.secret_key = "secret-key"


# ---------------------------------------------------
# MinIO Config
# ---------------------------------------------------

MINIO_ENDPOINT = "http://localhost:9000"
MINIO_ACCESS_KEY = "minioadmin"
MINIO_SECRET_KEY = "minioadmin"

s3 = boto3.client(
    "s3",
    endpoint_url=MINIO_ENDPOINT,
    aws_access_key_id=MINIO_ACCESS_KEY,
    aws_secret_access_key=MINIO_SECRET_KEY,
    config=Config(signature_version="s3v4"),
    region_name="us-east-1"
)


# ---------------------------------------------------
# Helper Functions
# ---------------------------------------------------

def list_objects(bucket_name, prefix=""):
    """
    List folders and files separately.
    """

    folders = set()
    files = []

    response = s3.list_objects_v2(
        Bucket=bucket_name,
        Prefix=prefix,
        Delimiter="/"
    )

    # folders
    for folder in response.get("CommonPrefixes", []):
        folder_name = folder["Prefix"].replace(prefix, "")
        folder_name = folder_name.rstrip("/")
        folders.add(folder_name)

    # files
    for obj in response.get("Contents", []):
        key = obj["Key"]

        if key != prefix and not key.endswith("/"):
            file_name = key.replace(prefix, "")
            files.append(file_name)

    return sorted(list(folders)), files


# ---------------------------------------------------
# Home Page
# ---------------------------------------------------

@app.route("/")
def index():

    buckets_response = s3.list_buckets()

    buckets = [
        bucket["Name"]
        for bucket in buckets_response["Buckets"]
    ]

    return render_template(
        "index.html",
        buckets=buckets
    )


# ---------------------------------------------------
# Create Bucket
# ---------------------------------------------------

@app.route("/create_bucket", methods=["POST"])
def create_bucket():

    bucket_name = request.form.get("bucket_name")

    if not bucket_name:
        flash("Bucket name required", "danger")
        return redirect(url_for("index"))

    try:
        s3.create_bucket(Bucket=bucket_name)
        flash("Bucket created successfully", "success")

    except Exception as e:
        flash(str(e), "danger")

    return redirect(url_for("index"))


# ---------------------------------------------------
# Delete Bucket
# ---------------------------------------------------

@app.route("/delete_bucket/<bucket_name>", methods=["POST"])
def delete_bucket(bucket_name):

    try:
        # bucket must be empty
        response = s3.list_objects_v2(Bucket=bucket_name)

        if "Contents" in response:
            for obj in response["Contents"]:
                s3.delete_object(
                    Bucket=bucket_name,
                    Key=obj["Key"]
                )

        s3.delete_bucket(Bucket=bucket_name)

        flash("Bucket deleted successfully", "success")

    except Exception as e:
        flash(str(e), "danger")

    return redirect(url_for("index"))


# ---------------------------------------------------
# Bucket View
# ---------------------------------------------------

@app.route("/bucket/<bucket_name>")
def bucket_view(bucket_name):

    prefix = request.args.get("prefix", "")

    folders, files = list_objects(
        bucket_name,
        prefix
    )

    return render_template(
        "bucket.html",
        bucket_name=bucket_name,
        folders=folders,
        files=files,
        prefix=prefix
    )


# ---------------------------------------------------
# Create Folder
# ---------------------------------------------------

@app.route("/create_folder/<bucket_name>", methods=["POST"])
def create_folder(bucket_name):

    folder_name = request.form.get("folder_name")
    prefix = request.form.get("prefix", "")

    folder_key = f"{prefix}{folder_name}/"

    try:
        s3.put_object(
            Bucket=bucket_name,
            Key=folder_key,
            Body=b""
        )

        flash("Folder created successfully", "success")

    except Exception as e:
        flash(str(e), "danger")

    return redirect(
        url_for(
            "bucket_view",
            bucket_name=bucket_name,
            prefix=prefix
        )
    )


# ---------------------------------------------------
# Delete Folder
# ---------------------------------------------------

@app.route("/delete_folder/<bucket_name>", methods=["POST"])
def delete_folder(bucket_name):

    folder_key = request.form.get("folder_key")

    try:
        response = s3.list_objects_v2(
            Bucket=bucket_name,
            Prefix=folder_key
        )

        if "Contents" in response:
            for obj in response["Contents"]:
                s3.delete_object(
                    Bucket=bucket_name,
                    Key=obj["Key"]
                )

        flash("Folder deleted successfully", "success")

    except Exception as e:
        flash(str(e), "danger")

    parent_prefix = "/".join(
        folder_key.strip("/").split("/")[:-1]
    )

    if parent_prefix:
        parent_prefix += "/"

    return redirect(
        url_for(
            "bucket_view",
            bucket_name=bucket_name,
            prefix=parent_prefix
        )
    )


# ---------------------------------------------------
# Upload File
# ---------------------------------------------------

@app.route("/upload/<bucket_name>", methods=["POST"])
def upload_file(bucket_name):

    prefix = request.form.get("prefix", "")

    file = request.files.get("file")

    if not file:
        flash("No file selected", "danger")
        return redirect(request.url)

    filename = secure_filename(file.filename)

    object_key = f"{prefix}{filename}"

    try:
        s3.upload_fileobj(
            file,
            bucket_name,
            object_key
        )

        flash("File uploaded successfully", "success")

    except Exception as e:
        flash(str(e), "danger")

    return redirect(
        url_for(
            "bucket_view",
            bucket_name=bucket_name,
            prefix=prefix
        )
    )


# ---------------------------------------------------
# Delete File
# ---------------------------------------------------

@app.route("/delete_file/<bucket_name>", methods=["POST"])
def delete_file(bucket_name):

    object_key = request.form.get("object_key")

    try:
        s3.delete_object(
            Bucket=bucket_name,
            Key=object_key
        )

        flash("File deleted successfully", "success")

    except Exception as e:
        flash(str(e), "danger")

    parent_prefix = "/".join(
        object_key.split("/")[:-1]
    )

    if parent_prefix:
        parent_prefix += "/"

    return redirect(
        url_for(
            "bucket_view",
            bucket_name=bucket_name,
            prefix=parent_prefix
        )
    )


# ---------------------------------------------------
# Copy File
# ---------------------------------------------------

@app.route("/copy_file/<bucket_name>", methods=["POST"])
def copy_file(bucket_name):

    source_key = request.form.get("source_key")
    destination_key = request.form.get("destination_key")

    try:
        copy_source = {
            "Bucket": bucket_name,
            "Key": source_key
        }

        s3.copy_object(
            Bucket=bucket_name,
            CopySource=copy_source,
            Key=destination_key
        )

        flash("File copied successfully", "success")

    except Exception as e:
        flash(str(e), "danger")

    parent_prefix = "/".join(
        source_key.split("/")[:-1]
    )

    if parent_prefix:
        parent_prefix += "/"

    return redirect(
        url_for(
            "bucket_view",
            bucket_name=bucket_name,
            prefix=parent_prefix
        )
    )


# ---------------------------------------------------
# Move File
# ---------------------------------------------------

@app.route("/move_file/<bucket_name>", methods=["POST"])
def move_file(bucket_name):

    source_key = request.form.get("source_key")
    destination_key = request.form.get("destination_key")

    try:
        copy_source = {
            "Bucket": bucket_name,
            "Key": source_key
        }

        # copy
        s3.copy_object(
            Bucket=bucket_name,
            CopySource=copy_source,
            Key=destination_key
        )

        # delete original
        s3.delete_object(
            Bucket=bucket_name,
            Key=source_key
        )

        flash("File moved successfully", "success")

    except Exception as e:
        flash(str(e), "danger")

    parent_prefix = "/".join(
        source_key.split("/")[:-1]
    )

    if parent_prefix:
        parent_prefix += "/"

    return redirect(
        url_for(
            "bucket_view",
            bucket_name=bucket_name,
            prefix=parent_prefix
        )
    )


# ---------------------------------------------------
# Run App
# ---------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)