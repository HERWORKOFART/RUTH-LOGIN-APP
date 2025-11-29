from flask import Flask, render_template, request
import boto3
from botocore.exceptions import NoCredentialsError, PartialCredentialsError

app = Flask(__name__)

# --- AWS CONFIGURATION ---
S3_BUCKET = "ruthie-login-photos"  # your S3 bucket name
REGION = "us-east-1"
DYNAMO_TABLE = "Users"  # your DynamoDB table name

# --- ROUTES ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['POST'])
def register():
    try:
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        photo = request.files['photo']

        # ---- S3 UPLOAD ----
        s3 = boto3.client('s3', region_name=REGION)
        s3.upload_fileobj(
            photo,
            S3_BUCKET,
            photo.filename,
            ExtraArgs={'ContentType': photo.content_type}
        )

        # Create public photo URL (even without ACLs, you can use presigned URLs or public access if allowed)
        photo_url = f"https://{S3_BUCKET}.s3.{REGION}.amazonaws.com/{photo.filename}"

        # ---- DYNAMODB SAVE ----
        dynamodb = boto3.resource('dynamodb', region_name=REGION)
        table = dynamodb.Table(DYNAMO_TABLE)

        table.put_item(
            Item={
                'email': email,
                'name': name,
                'password': password,  # you can hash this later for security
                'photo_url': photo_url
            }
        )

        return render_template('success.html', name=name, photo_filename=photo_url)

    except (NoCredentialsError, PartialCredentialsError):
        return "❌ AWS credentials not configured properly."
    except Exception as e:
        print("❌ Error:", e)
        return f"Something went wrong: {e}"

if __name__ == '__main__':
    app.run(debug=True)
