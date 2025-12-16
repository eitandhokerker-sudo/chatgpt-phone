import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from twilio.twiml.voice_response import VoiceResponse, Gather
import requests
import json

load_dotenv()
NGROK_URL = os.getenv("NGROK_URL", "your-ngrok-url.ngrok.io")

app = FastAPI()

@app.get("/")
async def root():
    return PlainTextResponse("AI Phone Bot running perfectly!")

@app.post("/incoming-call", response_class=PlainTextResponse)
async def incoming_call():
    response = VoiceResponse()
    response.say("Hi Eitan! Your Dragon Ball AI is ready! Talk to me!", language="en-US")
    gather = Gather(
        input='speech',
        action=f"https://{NGROK_URL}/ai-response",
        method='POST',
        speechTimeout='auto'
    )
    response.append(gather)
    return str(response)

conversation_history = []

@app.post("/ai-response", response_class=PlainTextResponse)
async def ai_response(request: Request):
    form = await request.form()
    speech_result = form.get('SpeechResult')
    print("🎤 You said:", speech_result)

    if not speech_result:
        twiml_response = VoiceResponse()
        twiml_response.say("Sorry, I didn't hear you. Try again!", language="en-US")
        gather = Gather(input='speech', action=f"https://{NGROK_URL}/ai-response", method='POST', speechTimeout='auto')
        twiml_response.append(gather)
        return str(twiml_response)

    # Add to memory (last 10 messages)
    conversation_history.append({"role": "user", "content": speech_result})
    if len(conversation_history) > 20:
        conversation_history = conversation_history[-20:]

    # Call your AI API (replace with your actual AI endpoint)
    try:
        ai_response = requests.post
