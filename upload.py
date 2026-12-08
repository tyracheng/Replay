import base64 # turns picture file into plain text. That text can sit inside html so the page can carry its own charts
import boto3 # library that talks to aws

BUCKET = "tyra-replay-2026-12"
SOURCE = "report_static.html"
OUTPUT = "report_embedded.html"
KEY = "report.html"

def embed_image(html, filename):
    with open(filename, "rb") as f: # opens the picture as raw bytes
        data = base64.b64encode(f.read()).decode("ascii") # converts those bytes into text
    return html.replace(f'src="{filename}"', f'src="data:image/png;base64,{data}"') 
    # swaps src="firstPCB.png" for a version that contains the picture's data. 
    # Purpose: a presigned link unlocks only one file, so the charts must be inside it.

with open(SOURCE) as f: # reads page into a variable called html
    html = f.read()

html = embed_image(html, "firstPCB.png") # run the recipe for each chart
html = embed_image(html, "secondPCB.png")

with open(OUTPUT, "w") as f:
    f.write(html)

    # get a new one-file page

s3 = boto3.client("s3") # opens the connection, signed in as replay-uploader with your saved key.
s3.upload_file(OUTPUT, BUCKET, KEY, ExtraArgs={"ContentType": "text/html"}) # sends it. 
# ContentType tells the browser to show it as a web page instead of downloading it.

# generate link 
url = s3.generate_presigned_url(
    "get_object",
    Params={"Bucket": BUCKET, "Key": KEY},
    ExpiresIn=604800, # seconds
)
print(url)