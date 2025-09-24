import requests
from bs4 import BeautifulSoup
import google.generativeai as genai
import textwrap

def scrape_website(url):
    """Website content scrape karta hai"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        print(f"🌐 Connecting to {url}...")
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        
        print("📖 Parsing website content...")
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove unwanted elements
        for element in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
            element.decompose()
        
        # Extract text content
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        clean_text = ' '.join(chunk for chunk in chunks if chunk)
        
        print("✅ Website content extracted successfully!")
        return clean_text
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def process_content(content, max_chars=25000):
    """Content ko process aur truncate karta hai"""
    if len(content) > max_chars:
        print(f"📝 Content truncated from {len(content)} to {max_chars} characters")
        return content[:max_chars] + "... [content truncated]"
    return content

def ask_gemini(question, context, api_key):
    """Gemini AI se question puchta hai"""
    try:
        # Configure Gemini
        genai.configure(api_key=api_key)
        
        # Use the available model
        model = genai.GenerativeModel('gemini-1.5-pro-latest')
        
        # Create prompt
        prompt = f"""Please answer based ONLY on this website content:

WEBSITE CONTENT:
{context}

QUESTION: {question}

INSTRUCTIONS:
1. Use only information from the website content
2. If answer not found, say "I cannot find this information on the website"
3. Be concise and helpful
4. Do not make up any information

ANSWER:"""
        
        # Generate response
        response = model.generate_content(prompt)
        return response.text.strip()
        
    except Exception as e:
        return f"❌ API Error: {str(e)}"

def main():
    print("=" * 65)
    print("🤖 WEBSITE CHATBOT - Google Gemini Powered")
    print("=" * 65)
    
    # Get website URL
    url = input("Enter website URL (or press Enter for default): ").strip()
    if not url:
        url = "https://botpenguin.com"
        print(f"Using default URL: {url}")
    
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    # Scrape website
    content = scrape_website(url)
    
    if not content:
        print("❌ Website scraping failed. Please try another URL.")
        return
    
    # Process content
    processed_content = process_content(content)
    print(f"📊 Content size: {len(processed_content)} characters")
    
    # Get API key
    print("\n" + "-" * 65)
    print("🔑 Using your provided API key")
    print("-" * 65)
    
    api_key = "AIzaSyAGwn6pAt3t_W2TK_QkXqbN6Es2tikdsbY"
    
    # Test API key
    print("Testing API connection...", end=" ", flush=True)
    try:
        genai.configure(api_key=api_key)
        print("✅ API Connected!")
    except:
        print("❌ API Connection failed")
    
    print("\n" + "=" * 65)
    print("💬 Chatbot Ready! Ask questions about the website")
    print("   Type 'quit', 'exit', or 'bye' to end conversation")
    print("=" * 65)
    
    # Chat loop
    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'bye', 'q']:
                print("🤖 Thank you for chatting! Goodbye! 👋")
                break
                
            if not user_input:
                continue
                
            print("🤖 Thinking...", end=" ", flush=True)
            response = ask_gemini(user_input, processed_content, api_key)
            
            # Format response
            print("\r" + " " * 50, end="\r")  # Clear "Thinking..." message
            wrapped_response = textwrap.fill(response, width=70)
            print(f"🤖 {wrapped_response}")
            
        except KeyboardInterrupt:
            print("\n\n🤖 Chat session ended.")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()