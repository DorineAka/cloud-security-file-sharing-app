
from flask import Flask, render_template, request, redirect
import os
import boto3
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_REGION = os.getenv("AWS_REGION")
S3_BUCKET = os.getenv("S3_BUCKET")

s3 = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY,
    aws_secret_access_key=AWS_SECRET_KEY,
    region_name=AWS_REGION
)

@app.route("/")
def home():
    response = s3.list_objects_v2(Bucket=S3_BUCKET)
    files = []

    if "Contents" in response:
        files = [obj["Key"] for obj in response["Contents"]]

    return render_template("index.html", files=files)

@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return redirect("/")

    file = request.files["file"]

    if file.filename == "":
        return redirect("/")

    s3.upload_fileobj(file, S3_BUCKET, file.filename)

    return redirect("/")

@app.route('/download/<filename>')
def download_file(filename):
    try:
        url = s3.generate_presigned_url(
            'get_object',
            Params={
                'Bucket': S3_BUCKET,
                'Key': filename
            },
            ExpiresIn=3600
        )

        return redirect(url)

    except Exception as e:
        return f"Error downloading file: {str(e)}"

if __name__ == "__main__":
    app.run(debug=True)