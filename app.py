import glob
import os
import shutil
from flask import Flask, render_template, request, send_from_directory
import kagglehub

app = Flask(__name__)

# Kaggle Credentials Setup
os.environ["KAGGLE_USERNAME"] = "ravinkuma"
os.environ["KAGGLE_KEY"] = "1080e697d0f110f714be3031a6a7fed6"

# Downloaded files ko store karne ke liye folder
DOWNLOAD_DIR = os.path.join(os.getcwd(), "downloads")
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


@app.route("/", methods=["GET", "POST"])
def home():
    files = []
    message = ""
    status = ""

    if request.method == "POST":
        dataset_id = request.form.get("dataset_id", "").strip()

        if dataset_id:
            try:
                # 1. Kaggle se download
                cache_path = kagglehub.dataset_download(dataset_id)

                # 2. Subfolders ke andar bhi .csv search karna
                csv_files = glob.glob(
                    os.path.join(cache_path, "**", "*.csv"), recursive=True
                )

                if csv_files:
                    # Previous downloads ko clear karna (Optional)
                    for f in os.listdir(DOWNLOAD_DIR):
                        os.remove(os.path.join(DOWNLOAD_DIR, f))

                    # 3. Downloads folder me CSV files copy karna
                    for file_path in csv_files:
                        file_name = os.path.basename(file_path)
                        shutil.copy(
                            file_path, os.path.join(DOWNLOAD_DIR, file_name)
                        )
                        files.append(file_name)

                    message = f"Success! {len(files)} CSV file(s) extracted successfully."
                    status = "success"
                else:
                    message = "No CSV files found in this dataset."
                    status = "warning"

            except Exception as e:
                message = f"Error: {str(e)}"
                status = "danger"
        else:
            message = "Please enter a valid Kaggle Dataset Identifier."
            status = "warning"

    return render_template(
        "index.html", files=files, message=message, status=status
    )


# CSV File Ko Browser Se Direct Download Karne Ke Liye Route
@app.route("/download/<filename>")
def download_file(filename):
    return send_from_directory(DOWNLOAD_DIR, filename, as_attachment=True)


if __name__ == "__main__":
    app.run(debug=True, port=5000)