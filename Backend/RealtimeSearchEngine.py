from googlesearch import search
from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values
import pytz

import os
current_dir = os.getcwd()
env_vars = dotenv_values(os.path.join(current_dir, ".env"))

Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
GroqAPIKey = env_vars.get("GroqAPIKey")

client = Groq(api_key=GroqAPIKey)

System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {Assistantname} which has real-time up-to-date information from the internet.
* Provide Answers In a Professional Way, make sure to add full stops, commas, question marks, and use proper grammar.*
* Just answer the question from the provided data in a professional way. *"""

try:
    with open(r"Data\ChatLog.json", "r") as f:
        messages = load(f)
except:       
    with open(r"Data\ChatLog.json", "w") as f:
        dump([], f)

def GoogleSearch(query):
    try:
        results = list(search(query, advanced=True, num_results=5))
    except Exception:
        results = []

    if not results:
        return ""   # ⬅️ VERY IMPORTANT

    answer = f"The search results for '{query}' are:\n[start]\n"
    for i in results:
        answer += f"Title: {i.title}\nDescription: {i.description}\n\n"
    answer += "[end]"
    return answer


def AnswerModifier (Answer):
    lines = Answer.split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = '\n'.join(non_empty_lines)
    return modified_answer


SystemChatBot = [
    {"role": "system", "content": System},
    {"role": "user", "content": "Hi"},
    {"role": "assistant", "content": "Hello, how can I help you?"}
]    


def Information():
    data=""
    timezone = pytz.timezone("Asia/Kolkata")
    current_date_time =datetime.datetime.now()
    day = current_date_time.strftime("%A")
    date = current_date_time.strftime("%d")
    month = current_date_time.strftime("%B")
    year = current_date_time.strftime("%Y")
    hour = current_date_time.strftime("%I")
    minute = current_date_time.strftime("%M")
    second = current_date_time.strftime("%S")
    am_pm = current_date_time.strftime("%p")
    data += f"Use This Real-time Information if needed:\n"
    data += f"Day: {day}\n"
    data += f"Date: {date}\n"
    data += f"Month: {month}\n"
    data += f"Year: {year}\n"
    data += f"Time: {hour}:{minute}:{second} {am_pm} (IST)\n"
    return data


def RealtimeSearchEngine (prompt):
    global SystemChatBot, messages
    try:
        with open(r"Data\ChatLog.json", "r") as f:        
            messages = load(f)
        messages.append({"role": "user", "content": f"{prompt}"})

        search_data = GoogleSearch(prompt)

        if search_data:
            SystemChatBot.append({"role": "system", "content": search_data})


        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages = SystemChatBot + [{"role": "system", "content": Information()}] + messages,
            temperature=0.7,
            max_tokens=1024,
            top_p=1,
            stream=True,
            stop=None
        ) 
        
        
        Answer = ""
        
        for chunk in completion:
            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content
        
        Answer = Answer.strip().replace("</s>", "")
        # 🔴 ADD THIS RIGHT HERE
        if not Answer.strip():
            Answer = "Sorry, I couldn’t fetch live data. Here’s what I know from general knowledge."

        messages.append({"role": "assistant", "content": Answer})
        
        
        with open(r"Data\ChatLog.json", "w") as f:
            dump(messages, f, indent=4)
            
        if SystemChatBot:
            SystemChatBot.pop()
            
        return AnswerModifier(Answer)

    except Exception as e:
        print(f"❌ Realtime Search Error: {e}")
        import traceback
        traceback.print_exc()
        return "Sorry, I am having trouble accessing live data right now."

if __name__ == "__main__":
    while True:
        prompt = input("YOU: ")
        print(RealtimeSearchEngine(prompt))