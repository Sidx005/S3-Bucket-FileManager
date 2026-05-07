# S3 File Manager using Flask + MinIO

## Overview

This project is a simple S3-compatible File Manager built using:

* Python
* Flask
* MinIO
* boto3
* Bootstrap

The application provides a basic web UI to manage buckets, folders, and files using S3 APIs.

Instead of AWS S3, this project uses MinIO, which is a self-hosted S3-compatible object storage server.

---

# Features

## Bucket Operations

* Create bucket
* Delete bucket
* List all buckets

## Folder Operations

* Create folder
* Delete folder
* Navigate folders

## File Operations

* Upload file
* Delete file
* Copy file
* Move file
* List files

## UI

* Bootstrap-based responsive UI
* Flash success/error messages
* Folder navigation support

---

# Tech Stack

| Technology | Purpose                      |
| ---------- | ---------------------------- |
| Flask      | Backend Web Framework        |
| MinIO      | S3-Compatible Object Storage |
| boto3      | Python S3 SDK                |
| Bootstrap  | Frontend Styling             |
| HTML/CSS   | UI Templates                 |

---

# Project Structure

```txt
s3-file-manager/
│
├── app.py
├── requirements.txt
├── templates/
│   ├── index.html
│   └── bucket.html
│
└── static/
    └── style.css
```

---

# How S3 Storage Works

Unlike traditional file systems, S3 storage uses:

* Buckets
* Objects
* Object Keys

Example:

```txt
Bucket: photos
Object Key: trip/image.jpg
```

Folders are virtual and are represented using `/` in object keys.

---

# Prerequisites

Before running the project, install:

* Python 3.10+
* MinIO
* pip

---

# Installing MinIO

## Download MinIO

```bash
curl -L https://dl.min.io/server/minio/release/linux-amd64/minio -o minio
```

## Make Executable

```bash
chmod +x minio
```

## Move to Global Path

```bash
sudo mv minio /usr/local/bin/
```

## Create Storage Directory

```bash
mkdir -p ~/minio-data
```

## Start MinIO Server

```bash
minio server ~/minio-data --console-address ":9001"
```

---

# MinIO Console

Open:

```txt
http://127.0.0.1:9001
```

Default Credentials:

```txt
Username: minioadmin
Password: minioadmin
```

---

# Installing Python Dependencies

Create virtual environment:

```bash
python -m venv venv
```

Activate virtual environment:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install flask boto3 werkzeug
```

---

# Running the Flask Application

Open a new terminal and run:

```bash
python app.py
```

Open browser:

```txt
http://127.0.0.1:5000
```

---

# Application Workflow

```txt
Browser UI
   ↓
Flask Routes
   ↓
boto3 SDK
   ↓
MinIO S3 Server
   ↓
Object Storage
```

---

# Implemented Routes

| Route                          | Method | Description          |
| ------------------------------ | ------ | -------------------- |
| `/`                            | GET    | Home page            |
| `/create_bucket`               | POST   | Create bucket        |
| `/delete_bucket/<bucket_name>` | POST   | Delete bucket        |
| `/bucket/<bucket_name>`        | GET    | View bucket contents |
| `/create_folder/<bucket_name>` | POST   | Create folder        |
| `/delete_folder/<bucket_name>` | POST   | Delete folder        |
| `/upload/<bucket_name>`        | POST   | Upload file          |
| `/delete_file/<bucket_name>`   | POST   | Delete file          |
| `/copy_file/<bucket_name>`     | POST   | Copy file            |
| `/move_file/<bucket_name>`     | POST   | Move file            |

---

# Key Concepts Used

## 1. S3-Compatible APIs

The project uses boto3 to communicate with MinIO using S3 APIs.

## 2. Object Storage

Files are stored as objects instead of traditional filesystem files.

## 3. Virtual Folders

Folders are simulated using object prefixes.

Example:

```txt
photos/trip/image.jpg
```

---

# Assignment Requirements Covered

| Requirement          | Status    |
| -------------------- | --------- |
| List contents of S3  | Completed |
| Create/Delete bucket | Completed |
| Create/Delete folder | Completed |
| Upload/Delete file   | Completed |
| Copy/Move file       | Completed |
| Basic UI             | Completed |
| Readable code        | Completed |
| Working application  | Completed |

---

# Future Improvements

Possible enhancements:

* File download support
* Drag & drop uploads
* Authentication system
* File preview
* REST API support
* Docker support
* Multi-user support
* Presigned URLs
* Pagination
* Search functionality

---

# Conclusion

This project demonstrates how to build a cloud-style S3 file manager using Flask and MinIO.

It covers:

* Object storage concepts
* S3 APIs
* Flask backend development
* File management operations
* Bucket and object handling

The application behaves similarly to a simplified AWS S3 Console.
