import os
from google import genai
from google.genai.errors import APIError

def check_gemini_api():
    """
    Initializes the Gemini client and makes a simple request
    to check API key and connectivity.
    """
    try:
        # Client automatically looks for the GEMINI_API_KEY environment variable
        client = genai.Client()
        print("✅ Gemini Client initialized successfully.")

        # Make a simple, quick request to a stable model
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents="Say 'API Check Successful' in one word.",
        )
        
        # Check if the response contains text
        if response.text:
            print("\n✅ API check successful! Received response:")
            print(f"Model Response: **{response.text.strip()}**")
        else:
            print("\n❌ API check failed: Received an empty or unexpected response.")
            print(f"Full response object: {response}")

    except APIError as e:
        print(f"\n❌ API Error: Your key or setup is likely incorrect.")
        print(f"Error Details: {e}")
        print("Troubleshooting: Check that your GEMINI_API_KEY is valid and has not expired.")

    except Exception as e:
        print(f"\n❌ General Error: An unexpected error occurred.")
        print(f"Error Details: {e}")

if __name__ == "__main__":
    if "GEMINI_API_KEY" not in os.environ:
        print("⚠️ Please set the 'GEMINI_API_KEY' environment variable before running.")
    else:
        check_gemini_api()