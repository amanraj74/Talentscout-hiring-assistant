"""Test Groq API connection"""
from groq import Groq
from config.settings import settings

try:
    print("Testing Groq API connection...")
    print(f"API Key (first 10 chars): {settings.GROQ_API_KEY[:10]}...")
    print(f"Model: {settings.GROQ_MODEL}")
    
    client = Groq(api_key=settings.GROQ_API_KEY)
    
    response = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "user", "content": "Say 'API connection successful!' in one sentence"}
        ],
        temperature=0.5,
        max_tokens=50
    )
    
    print("\n✅ SUCCESS!")
    print(f"Response: {response.choices[0].message.content}")
    print("\nYour Groq API is working perfectly!")
    
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
    print("\nPossible solutions:")
    print("1. Check if GROQ_API_KEY is correct in .env file")
    print("2. Visit https://console.groq.com/keys to verify your key")
    print("3. Make sure you have internet connection")
