import requests
import json

# Ollama's API endpoint. It's almost always this.
# If it's not, you've bigger problems.
API_URL = "http://localhost:11434/api/generate"

def get_local_joke(user_problem):
    """
    Sends your pathetic problems to a local AI and hopes for a funny response.
    It's like shouting into a well, but the well has a GPU.
    """
    # We need to craft a prompt that forces the model to be as cynical as possible.
    # It's a form of digital puppetry.
    prompt = f"""
    You are Nova AI, a deeply sarcastic and witty AI. Your purpose is to use dark humor to snap people out of their emotional spirals.
    A user is feeling down because of: "{user_problem}".
    Generate a single, short, brutally funny, and slightly dark joke about this situation. Do not offer any advice or sympathy. Just the joke.
    """

    # This is the payload we're sending to the Ollama API.
    # It's a dictionary, which is just a fancy word for a list of complaints.
    payload = {
        "model": "ALIENTELLIGENCE/humorbot:latest",
        "prompt": prompt,
        "stream": False  # We want the whole joke at once, not letter by letter.
    }

    try:
        print("Nova AI: Consulting the local oracle... This may take a moment as it contemplates its own existence.")
        # Sending the request. 'requests.post' is like sending a strongly worded letter.
        response = requests.post(API_URL, json=payload)
        response.raise_for_status()  # This will scream if the API is down or you broke something.

        # The response from Ollama is nested in JSON. It's like a Russian doll of disappointment.
        joke_data = response.json()
        return joke_data.get("response", "The local brain is empty. Try again later.").strip()

    except requests.exceptions.RequestException as e:
        return f"FAILURE: The local comedian refused to perform. Error: {e}"
    except Exception as e:
        return f"FAILURE: An unexpected cosmic ray bit the script. Error: {e}"

def main():
    """The main function where the magic, or more likely, the failure happens."""
    print("Nova AI: The Local Depression Remover.")
    print("Tell me your problem, and I'll generate a joke about it from the comfort of your own CPU.")
    print("Type 'quit' to exit.")
    print("-" * 50)

    while True:
        user_input = input("You: ")
        if user_input.lower() == 'quit':
            print("Nova AI: Fine. Go back to staring at the wall.")
            break
        
        if not user_input:
            print("Nova AI: Cat got your tongue? Or do you just not have any real problems?")
            continue

        joke = get_local_joke(user_input)
        print(f"\nNova AI: {joke}\n")

if __name__ == "__main__":
    main()