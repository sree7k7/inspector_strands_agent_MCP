# server.py
from mcp.server.fastmcp import FastMCP
import boto3

# Initialize the Server
mcp = FastMCP("AWS S3 Inspector")

@mcp.tool()
def list_s3_buckets() -> str:
    """List all S3 buckets in the AWS account."""
    s3 = boto3.client("s3")
    try:
        response = s3.list_buckets()
        buckets = [b['Name'] for b in response['Buckets']]
        if not buckets:
            return "No buckets found."
        return "Found these buckets: " + ", ".join(buckets)
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()