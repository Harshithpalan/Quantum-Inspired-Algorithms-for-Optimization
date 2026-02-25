from backend.core.config import settings

def test_config():
    print("Testing configuration loading...")
    print(f"OpenRouter Key Loaded: {bool(settings.OPENROUTER_API_KEY)}")
    print(f"Gemini Key Loaded: {bool(settings.GEMINI_API_KEY)}")
    
    if settings.OPENROUTER_API_KEY and settings.GEMINI_API_KEY:
        print("SUCCESS: All keys loaded correctly.")
    else:
        print("FAILURE: Some keys are missing.")

if __name__ == "__main__":
    test_config()
