import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv() 
client = Anthropic() 
MODEL = "claude-sonnet-5" 

if __name__ == "__main__":
    resp = client.messages.create(
    model=MODEL,
    max_tokens=100,
    messages=[{"role": "user", "content": "Reply with the single word: ready"}],
    )
print(resp.content[0].text)