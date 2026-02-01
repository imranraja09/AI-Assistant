from Frontend.GUI import (
    GraphicalUserInterface,
    SetAssistantStatus,
    ShowTextToScreen,
    TempDirectoryPath,
    SetMicrophoneStatus,
    AnswerModifier,
    QueryModifier,
    GetMicrophoneStatus,
    GetAssistantStatus
)

from Backend.Model import FirstLayerDMM
from Backend.RealtimeSearchEngine import RealtimeSearchEngine
from Backend.Automation import Automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import ChatBot
from Backend.TextToSpeech import TextToSpeech
from dotenv import dotenv_values
from asyncio import run
from time import sleep
import subprocess
import threading
import json


import os
current_dir = os.getcwd()
env_vars = dotenv_values(os.path.join(current_dir, ".env"))
Username = env_vars.get("Username")
Assistantname = env_vars.get("Assistantname")
DefaultMessage = f'''{Username} : Hello {Assistantname}! How are you?
{Assistantname} : Hello {Username} I'm doing well, how can I help you today?
'''
subprocesses = []
Functions = ["open", "close", "play", "system", "content", "google search", "youtube search", "whatsapp"]

def ShowDefaultChatIfNoChats():
    File = open(r"Data\ChatLog.json", "r", encoding="utf-8")
    if len(File.read())<5:
        with open(TempDirectoryPath("Database.data"), "w", encoding="utf-8") as file:
            file.write("")

        with open(TempDirectoryPath("Responses.data"), "w", encoding="utf-8") as file:
            file.write(DefaultMessage)

def ReadChatLogJson():
    try:
        with open(r"Data\ChatLog.json", "r", encoding="utf-8") as file:
            data = file.read()
            if not data.strip():
                return []  # Return an empty list if file is empty
            return json.loads(data)  # Load JSON properly
    except FileNotFoundError:
        print("⚠️ Warning: ChatLog.json not found. Creating a new one.")
        with open(r"Data\ChatLog.json", "w", encoding="utf-8") as file:
            json.dump([], file)  # Create an empty JSON array
        return []
    except json.JSONDecodeError:
        print("⚠️ Warning: ChatLog.json is corrupted. Resetting file.")
        with open(r"Data\ChatLog.json", "w", encoding="utf-8") as file:
            json.dump([], file)  # Reset JSON file
        return []


def ChatLogIntegration():
    json_data = ReadChatLogJson()
    formatted_chatlog = ""

    for entry in json_data:
        if entry["role"] == "user":
            formatted_chatlog += f"User: {entry['content']}\n"
        elif entry["role"] == "assistant":
            formatted_chatlog += f"Assistant: {entry['content']}\n"

    formatted_chatlog = formatted_chatlog.replace("User", Username + " ")
    formatted_chatlog = formatted_chatlog.replace("Assistant", Assistantname + " ")

    with open(TempDirectoryPath("Database.data"), "w", encoding="utf-8") as file:
        file.write(AnswerModifier(formatted_chatlog))

def ShowChatsOnGUI():
    File = open(TempDirectoryPath("Database.data"), "r", encoding="utf-8")
    Data = File.read()

    if len(str(Data))>0:
        lines = Data.split("\n")
        result = '\n'.join(lines)
        File.close()
        File = open(TempDirectoryPath("Responses.data"), "w", encoding="utf-8")
        File.write(result)
        File.close()

def InitialExecution():
    SetMicrophoneStatus("False")
    ShowTextToScreen("")
    ShowDefaultChatIfNoChats()
    ChatLogIntegration()
    ShowChatsOnGUI()

InitialExecution()

def MainExecution(Query=None):
    TaskExecution = False
    ImageExecution = False
    ImageGenerationQuery = ""

    if Query is None:
        SetAssistantStatus("Listening...")
        Query = SpeechRecognition()
        if Query is None: return False # Aborted for chat
    
    ShowTextToScreen(f"{Username} : {Query}")
    SetAssistantStatus("Thinking...")
    Decision = FirstLayerDMM(Query)

    # 🛡️ Safety Fallback: If no decision or error, default to general chat
    if not Decision or len(Decision) == 0 or "error" in Decision:
        Decision = [f"general {Query}"]

    print("")
    print(f"Decision: {Decision}")
    print("")

    G = any([i for i in Decision if i.startswith("general")])
    R = any([i for i in Decision if i.startswith("realtime")])

    Merged_query = " and ".join(
        [" ".join(i.split()[1:]) for i in Decision if i.startswith("general") or i.startswith("realtime")]
    )

    for queries in Decision:
        if "generate " in queries:
            ImageGenerationQuery = str(queries)
            ImageExecution = True
        
    for queries in Decision:
        if TaskExecution == False:
            if any(queries.startswith(func) for func in Functions):
                TaskExecution = True
                break

        try:
            p1 = subprocess.Popen(["python", r"Backend\ImageGeneration.py"],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  stdin=subprocess.PIPE, shell=False)
            subprocesses.append(p1)

        except Exception as e:
            print(f"Error Generating Image: {e}")

    # Process responses and ENSURE speech is called
    # Process responses and ENSURE speech is called
    if G and R or R:
        SetAssistantStatus("Searching...")
        Answer = RealtimeSearchEngine(QueryModifier(Merged_query))
        ShowTextToScreen(f"{Assistantname} : {Answer}")
        SetAssistantStatus("Answering...")
        TextToSpeech(Answer)
        # Execute any tasks that might be attached
        if TaskExecution:
            run(Automation(list(Decision)))
        return True
    
    else:
        for Queries in Decision:
            if "general " in Queries:
                SetAssistantStatus("Thinking...")
                QueryFinal = Queries.replace("general ", "")
                Answer = ChatBot(QueryModifier(QueryFinal))
                ShowTextToScreen(f"{Assistantname} : {Answer}")
                SetAssistantStatus("Answering...")
                TextToSpeech(Answer)
                return True
            elif "realtime" in Queries:
                SetAssistantStatus("Thinking...")
                QueryFinal = Queries.replace("realtime ", "")
                Answer = RealtimeSearchEngine(QueryModifier(QueryFinal))
                ShowTextToScreen(f"{Assistantname} : {Answer}")
                SetAssistantStatus("Answering...")
                TextToSpeech(Answer)
                return True
            elif any(Queries.startswith(func) for func in Functions):
                # Automation task with no text response -> confirm vocally FIRST
                confirm = f"Executing {Queries} task, {Username}."
                ShowTextToScreen(f"{Assistantname} : {confirm}")
                TextToSpeech(confirm)
                # Then execute
                run(Automation(list(Decision)))
                return True

def FirstThread(): 
    # 🌙 System Awake Protocol (Async to avoid blocking)
    def Awake():
        sleep(2)
        msg = f"Aether-Elite System online. All protocols stable. Standing by for command, {Username}."
        ShowTextToScreen(f"{Assistantname} : {msg}")
        TextToSpeech(msg)
    
    threading.Thread(target=Awake, daemon=True).start()
    
    while True:
        sleep(0.1) # Prevent CPU spikes
        try:
            # Check for Chat/Text Command first
            with open(TempDirectoryPath("Mic.data"), "r", encoding="utf-8") as f:
                TextQuery = f.read().strip()
            
            if TextQuery != "True" and TextQuery != "False" and len(TextQuery) > 1:
                # We have a chat command!
                MainExecution(Query=TextQuery)
                # Reset Mic.data after processing
                SetMicrophoneStatus("False") 
                continue

            CurrentStatus = GetMicrophoneStatus()
            if CurrentStatus == "True":
                MainExecution()
            else:
                AIStatus = GetAssistantStatus()
                if "Available..." not in AIStatus:
                    SetAssistantStatus("Available...")
        except Exception as e:
            print(f"⚠️ Error in FirstThread: {e}")

def SecondThread():
    GraphicalUserInterface()

if __name__ == "__main__":
    thread2 = threading.Thread(target=FirstThread, daemon=True)
    thread2.start()
    SecondThread()