# ted.py — Day 2: Ted now REMEMBERS you between sessions

from google import genai
from dotenv import load_dotenv
import os
import json                        # NEW: lets us read/write the memory file

# 1. Load the secret key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# 2. Ted's personality
ted_personality = (
    "You are Ted, a friendly and loyal personal AI assistant. "
    "You are warm, a little witty, and you call the user 'boss'. "
    "Keep your replies short and natural."
)

# 3. NEW: the name of Ted's memory file
MEMORY_FILE = "memory.json"

# 4. NEW: a function to LOAD past memories when Ted wakes up
def load_memory():
    if os.path.exists(MEMORY_FILE):          # if the diary exists...
        with open(MEMORY_FILE, "r") as f:    # ...open and read it
            return json.load(f)
    return []                                # if no diary yet, start empty

# 5. NEW: a function to SAVE memories when Ted sleeps
def save_memory(history):
    with open(MEMORY_FILE, "w") as f:        # open the diary for writing
        json.dump(history, f, indent=2)      # write the conversation into it

# 6. Load whatever Ted already remembers
past_history = load_memory()

# 7. Start the chat, feeding in the old memories so he remembers
chat = client.chats.create(
    model="gemini-3.6-flash",
    config={"system_instruction": ted_personality},
    history=past_history                     # NEW: hand him his diary
)

# 8. The conversation loop
print("Ted is online. Type 'quit' to say goodbye.\n")
while True:
    you = input("You: ")
    if you.lower() in ("quit", "exit", "bye"):
        print("Ted: Goodnight, boss.")
        break
    reply = chat.send_message(you)
    print("Ted:", reply.text, "\n")

# 9. NEW: before shutting down, save the whole conversation to the diary
#    (we convert Ted's chat history into a saveable form)
new_history = []
for message in chat.get_history():
    new_history.append({
        "role": message.role,
        "parts": [{"text": part.text} for part in message.parts]
    })
save_memory(new_history)
print("(Ted saved his memory.)")