# app.py - Main Streamlit Application for B.U.D.D.Y Mobile Assistant

import streamlit as st
import asyncio
import os
import sys
import json
import hashlib
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import re

# Page configuration - MUST be first Streamlit command
st.set_page_config(
    page_title="B.U.D.D.Y AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': None
    }
)

# Custom CSS for mobile-friendly sci-fi interface
st.markdown("""
<style>
    /* Import sci-fi font */
    @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');
    
    /* Main container */
    .stApp {
        background: linear-gradient(135deg, #0a0a1a 0%, #0f0f2a 100%);
    }
    
    /* Custom header */
    .buddy-header {
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #00f2ff20, #ff59e320, #00f2ff20);
        border-radius: 15px;
        margin-bottom: 1.5rem;
        border: 1px solid #00f2ff40;
        backdrop-filter: blur(10px);
    }
    
    .buddy-title {
        font-family: 'Share Tech Mono', monospace;
        font-size: 2rem;
        font-weight: bold;
        background: linear-gradient(135deg, #00f2ff, #ff59e3);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: 4px;
    }
    
    .buddy-subtitle {
        color: #99f7ff;
        font-family: monospace;
        font-size: 0.8rem;
        margin-top: -0.5rem;
    }
    
    /* Chat container */
    .chat-container {
        background: rgba(15, 23, 42, 0.6);
        border-radius: 15px;
        padding: 1rem;
        border: 1px solid #00f2ff30;
        backdrop-filter: blur(5px);
        margin-bottom: 1rem;
    }
    
    /* Message styling */
    .user-message {
        background: linear-gradient(135deg, #00f2ff20, #ff59e320);
        border-radius: 18px;
        padding: 10px 15px;
        margin: 8px 0;
        border-left: 3px solid #ff59e3;
        color: #e8eefc;
    }
    
    .assistant-message {
        background: rgba(0, 242, 255, 0.1);
        border-radius: 18px;
        padding: 10px 15px;
        margin: 8px 0;
        border-left: 3px solid #00f2ff;
        color: #e8eefc;
    }
    
    .system-message {
        background: rgba(255, 89, 227, 0.1);
        border-radius: 18px;
        padding: 8px 12px;
        margin: 5px 0;
        font-family: monospace;
        font-size: 0.8rem;
        color: #99f7ff;
    }
    
    /* Input area */
    .stTextInput > div > div > input {
        background: rgba(0, 0, 0, 0.4);
        border: 1px solid #00f2ff40;
        border-radius: 25px;
        color: #00f2ff;
        font-family: monospace;
        padding: 12px 20px;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #00f2ff;
        box-shadow: 0 0 10px #00f2ff40;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #00f2ff, #0088aa);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 10px 20px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: scale(1.02);
        box-shadow: 0 0 15px #00f2ff;
    }
    
    /* Status indicator */
    .status-indicator {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 8px;
        animation: pulse 1.5s infinite;
    }
    
    @keyframes pulse {
        0% { opacity: 0.3; transform: scale(0.8); }
        100% { opacity: 1; transform: scale(1.2); }
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: rgba(8, 15, 24, 0.95);
        backdrop-filter: blur(10px);
        border-right: 1px solid #00f2ff30;
    }
    
    /* Metrics */
    .metric-card {
        background: rgba(0, 242, 255, 0.1);
        border-radius: 10px;
        padding: 10px;
        text-align: center;
        border: 1px solid #00f2ff30;
    }
    
    /* Voice input button */
    .voice-btn {
        background: #ff59e3;
        color: white;
        border-radius: 50%;
        width: 60px;
        height: 60px;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .voice-btn:hover {
        transform: scale(1.05);
        box-shadow: 0 0 20px #ff59e3;
    }
    
    /* Mobile optimizations */
    @media (max-width: 768px) {
        .buddy-title { font-size: 1.5rem; }
        .stButton > button { padding: 8px 16px; }
        .user-message, .assistant-message { font-size: 0.9rem; }
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 5px;
        background: #1a1a2e;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #00f2ff;
        border-radius: 5px;
    }
    
    /* Loading animation */
    .loading-dots {
        display: inline-flex;
        gap: 4px;
    }
    
    .loading-dots span {
        width: 8px;
        height: 8px;
        background: #00f2ff;
        border-radius: 50%;
        animation: bounce 0.5s infinite alternate;
    }
    
    .loading-dots span:nth-child(2) { animation-delay: 0.15s; }
    .loading-dots span:nth-child(3) { animation-delay: 0.3s; }
    
    @keyframes bounce {
        from { transform: translateY(0); opacity: 0.3; }
        to { transform: translateY(-8px); opacity: 1; }
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    """Initialize all session state variables"""
    defaults = {
        'messages': [],
        'conversation_history': [],
        'api_key': None,
        'model': 'gemini-2.0-flash-exp',
        'system_instruction': """You are B.U.D.D.Y (Binary Universal Digital DYnamo), Sirius's advanced AI assistant.
        
CORE PROTOCOLS:
1. RESPOND CONCISELY - Be direct, no fluff
2. USE TOOLS WISELY - Available tools: web_search, file_operations, system_info, code_execution, image_analysis, note_taking
3. VERIFY ACTIONS - Confirm before destructive operations
4. LEARN FROM FEEDBACK - Adapt responses based on user preferences

PERSONALITY: Professional yet approachable, efficient, technically precise. Address user as "sir" or by name if known.
THINKING STYLE: Analyze → Plan → Execute → Verify → Report""",
        'tools_enabled': True,
        'dark_mode': True,
        'voice_enabled': False,
        'processing': False,
        'last_command': None,
        'user_name': "User",
        'notes': [],
        'active_conversation_id': None,
        'conversations': {},
        'api_configured': False
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

# Core AI Integration
class BuddyAICore:
    """Core AI integration for B.U.D.D.Y"""
    
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash-exp"):
        self.api_key = api_key
        self.model = model
        self._client = None
    
    @property
    def client(self):
        """Lazy load Gemini client"""
        if self._client is None and self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self._client = genai.GenerativeModel(
                    model_name=self.model,
                    generation_config={
                        "temperature": 0.7,
                        "top_p": 0.95,
                        "top_k": 40,
                        "max_output_tokens": 2048,
                    }
                )
            except ImportError:
                st.error("Google Generative AI package not installed. Run: pip install google-generativeai")
                return None
        return self._client
    
    async def generate_response(self, prompt: str, context: List[Dict] = None, system_instruction: str = None) -> str:
        """Generate AI response asynchronously"""
        if not self.client:
            return "⚠️ API not configured. Please add your Gemini API key in settings."
        
        try:
            # Build conversation
            messages = []
            if system_instruction:
                messages.append({"role": "system", "content": system_instruction})
            
            if context:
                messages.extend(context[-10:])  # Last 10 messages for context
            
            messages.append({"role": "user", "content": prompt})
            
            # Format for Gemini
            chat = self.client.start_chat(history=[])
            response = await asyncio.get_event_loop().run_in_executor(
                None, 
                lambda: chat.send_message(prompt)
            )
            return response.text
            
        except Exception as e:
            return f"⚠️ AI Error: {str(e)}"
    
    async def analyze_image(self, image_data: bytes, prompt: str = "Describe this image") -> str:
        """Analyze image using Gemini Vision"""
        if not self.client:
            return "⚠️ API not configured"
        
        try:
            import google.generativeai as genai
            from PIL import Image
            import io
            
            image = Image.open(io.BytesIO(image_data))
            model = genai.GenerativeModel(self.model)
            response = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: model.generate_content([prompt, image])
            )
            return response.text
        except Exception as e:
            return f"⚠️ Image analysis failed: {str(e)}"

# Tool Functions
class BuddyTools:
    """Built-in tools for B.U.D.D.Y"""
    
    @staticmethod
    async def web_search(query: str) -> str:
        """Perform web search using DuckDuckGo"""
        try:
            from duckduckgo_search import DDGS
            
            with DDGS() as ddgs:
                results = []
                for r in ddgs.text(query, max_results=5):
                    results.append(f"• {r['title']}\n  {r['body'][:200]}...\n  🔗 {r['href']}")
                
                if results:
                    return "🔍 **Search Results:**\n\n" + "\n\n".join(results)
                return "No results found."
        except ImportError:
            return "⚠️ Web search requires duckduckgo-search package. Install with: pip install duckduckgo-search"
        except Exception as e:
            return f"⚠️ Search error: {str(e)}"
    
    @staticmethod
    async def get_system_info() -> str:
        """Get system information"""
        try:
            import platform
            import psutil
            
            info = f"""
📊 **System Information:**
• OS: {platform.system()} {platform.release()}
• Python: {platform.python_version()}
• CPU: {psutil.cpu_percent()}% used ({psutil.cpu_count()} cores)
• RAM: {psutil.virtual_memory().percent}% used
• Disk: {psutil.disk_usage('/').percent}% used
            """
            return info.strip()
        except ImportError:
            return "⚠️ System info requires psutil package"
        except Exception as e:
            return f"⚠️ Error: {str(e)}"
    
    @staticmethod
    async def save_note(title: str, content: str) -> str:
        """Save a note to local storage"""
        try:
            notes_file = Path("buddy_notes.json")
            notes = []
            if notes_file.exists():
                with open(notes_file, 'r') as f:
                    notes = json.load(f)
            
            notes.append({
                "id": hashlib.md5(f"{title}{time.time()}".encode()).hexdigest()[:8],
                "title": title,
                "content": content,
                "timestamp": datetime.now().isoformat(),
                "user": st.session_state.get('user_name', 'User')
            })
            
            with open(notes_file, 'w') as f:
                json.dump(notes, f, indent=2)
            
            st.session_state.notes = notes
            return f"✅ Note saved: '{title}'"
        except Exception as e:
            return f"⚠️ Failed to save note: {str(e)}"
    
    @staticmethod
    async def get_notes() -> List[Dict]:
        """Retrieve all saved notes"""
        try:
            notes_file = Path("buddy_notes.json")
            if notes_file.exists():
                with open(notes_file, 'r') as f:
                    return json.load(f)
            return []
        except Exception:
            return []
    
    @staticmethod
    async def delete_note(note_id: str) -> str:
        """Delete a note by ID"""
        try:
            notes_file = Path("buddy_notes.json")
            if notes_file.exists():
                with open(notes_file, 'r') as f:
                    notes = json.load(f)
                
                notes = [n for n in notes if n.get('id') != note_id]
                
                with open(notes_file, 'w') as f:
                    json.dump(notes, f, indent=2)
                
                st.session_state.notes = notes
                return "✅ Note deleted"
            return "No notes found"
        except Exception as e:
            return f"⚠️ Error: {str(e)}"
    
    @staticmethod
    async def get_current_time() -> str:
        """Get current date and time"""
        now = datetime.now()
        return f"🕐 {now.strftime('%A, %B %d, %Y - %I:%M %p')}"
    
    @staticmethod
    async def calculate(expression: str) -> str:
        """Safely evaluate mathematical expression"""
        import re
        # Only allow safe operations
        if re.match(r'^[\d\s\+\-\*\/\(\)\.]+$', expression):
            try:
                result = eval(expression)
                return f"📐 {expression} = {result}"
            except:
                return "Invalid expression"
        return "Only basic math operations allowed"
    
    @staticmethod
    async def generate_qr(data: str) -> str:
        """Generate QR code"""
        try:
            import qrcode
            from io import BytesIO
            import base64
            
            qr = qrcode.QRCode(version=1, box_size=10, border=4)
            qr.add_data(data)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="#00f2ff", back_color="#0a0a1a")
            buffered = BytesIO()
            img.save(buffered, format="PNG")
            img_base64 = base64.b64encode(buffered.getvalue()).decode()
            
            return f"data:image/png;base64,{img_base64}"
        except ImportError:
            return "⚠️ QR code generation requires qrcode package"
        except Exception as e:
            return f"⚠️ Error: {str(e)}"

# Message Handler
def add_message(role: str, content: str):
    """Add a message to chat history"""
    st.session_state.messages.append({
        "role": role,
        "content": content,
        "timestamp": datetime.now().isoformat()
    })
    
    # Also maintain conversation history for context
    st.session_state.conversation_history.append({
        "role": role,
        "content": content
    })
    
    # Keep only last 50 messages for memory efficiency
    if len(st.session_state.conversation_history) > 50:
        st.session_state.conversation_history = st.session_state.conversation_history[-50:]

async def process_command(command: str, ai_core: BuddyAICore):
    """Process user command with AI and tools"""
    
    if not command.strip():
        return
    
    add_message("user", command)
    st.session_state.processing = True
    st.session_state.last_command = command
    
    # Check for tool commands (prefixed with /)
    if command.startswith('/'):
        result = await handle_slash_command(command)
        add_message("assistant", result)
        st.session_state.processing = False
        return
    
    # Check for direct tool invocation
    tool_patterns = {
        r'(?:search|google|find|look up)\s+(.+)': ('web_search', 'Web search'),
        r'(?:system|status|info|specs)': ('system_info', 'System information'),
        r'(?:note|remember)\s+(.+?)(?:\s+as\s+(.+))?': ('save_note', 'Save note'),
        r'(?:what|current|time|date)': ('current_time', 'Current time'),
        r'(?:calculate|math|compute)\s+(.+)': ('calculate', 'Calculate'),
    }
    
    for pattern, (tool_name, tool_desc) in tool_patterns.items():
        match = re.search(pattern, command.lower())
        if match:
            if tool_name == 'web_search':
                query = match.group(1)
                result = await BuddyTools.web_search(query)
                add_message("assistant", result)
                st.session_state.processing = False
                return
            elif tool_name == 'system_info':
                result = await BuddyTools.get_system_info()
                add_message("assistant", result)
                st.session_state.processing = False
                return
            elif tool_name == 'save_note':
                groups = match.groups()
                title = groups[0][:30] if groups[0] else "Quick Note"
                content = groups[1] if len(groups) > 1 and groups[1] else groups[0]
                result = await BuddyTools.save_note(title, content)
                add_message("assistant", result)
                st.session_state.processing = False
                return
            elif tool_name == 'current_time':
                result = await BuddyTools.get_current_time()
                add_message("assistant", result)
                st.session_state.processing = False
                return
            elif tool_name == 'calculate':
                expr = match.group(1)
                result = await BuddyTools.calculate(expr)
                add_message("assistant", result)
                st.session_state.processing = False
                return
    
    # Use AI for general commands
    try:
        # Build context from conversation history
        context = st.session_state.conversation_history[-20:] if st.session_state.conversation_history else []
        
        response = await ai_core.generate_response(
            prompt=command,
            context=context,
            system_instruction=st.session_state.system_instruction
        )
        add_message("assistant", response)
    except Exception as e:
        add_message("assistant", f"⚠️ Sorry, I encountered an error: {str(e)}")
    
    st.session_state.processing = False

async def handle_slash_command(command: str) -> str:
    """Handle slash-prefixed commands"""
    parts = command[1:].strip().split()
    if not parts:
        return "Available commands: /help, /clear, /notes, /settings, /system, /search [query]"
    
    cmd = parts[0].lower()
    
    if cmd == "help":
        return """
**📚 Available Commands:**

**AI Commands:**
• `any question` - Ask me anything using AI
• `/search [query]` - Search the web
• `/notes` - View saved notes
• `/system` - System information
• `/time` - Current date and time
• `/calc [expression]` - Calculate something
• `/clear` - Clear chat history

**Quick Actions:**
• "search for [topic]" - Web search
• "remember [note] as [title]" - Save a note
• "what's the time" - Current time
• "system status" - System info
        """
    
    elif cmd == "clear":
        st.session_state.messages = []
        st.session_state.conversation_history = []
        return "🧹 Chat history cleared."
    
    elif cmd == "notes":
        notes = await BuddyTools.get_notes()
        if not notes:
            return "📝 No notes saved yet. Use 'remember [content] as [title]' to save notes."
        
        result = "**📝 Your Notes:**\n\n"
        for note in notes[-10:]:  # Show last 10 notes
            result += f"• **{note['title']}** - {note['content'][:100]}\n"
        return result
    
    elif cmd == "system":
        return await BuddyTools.get_system_info()
    
    elif cmd == "search" and len(parts) > 1:
        query = ' '.join(parts[1:])
        return await BuddyTools.web_search(query)
    
    elif cmd == "time":
        return await BuddyTools.get_current_time()
    
    elif cmd == "calc" and len(parts) > 1:
        expr = ' '.join(parts[1:])
        return await BuddyTools.calculate(expr)
    
    elif cmd == "settings":
        return "⚙️ Settings available in the sidebar menu."
    
    else:
        return f"Unknown command: /{cmd}\nType /help for available commands."

# UI Components
def render_header():
    """Render the B.U.D.D.Y header"""
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
        <div class="buddy-header">
            <div class="buddy-title">B.U.D.D.Y</div>
            <div class="buddy-subtitle">Binary Universal Digital DYnamo | Mark 67</div>
            <div class="buddy-subtitle" style="font-size: 0.7rem;">
                <span class="status-indicator" style="background: #00ff00;"></span> ACTIVE
            </div>
        </div>
        """, unsafe_allow_html=True)

def render_chat():
    """Render the chat interface"""
    chat_container = st.container()
    
    with chat_container:
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        
        # Display chat messages
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f"""
                <div class="user-message">
                    <strong>👤 YOU:</strong><br>
                    {msg["content"]}
                </div>
                """, unsafe_allow_html=True)
            elif msg["role"] == "assistant":
                st.markdown(f"""
                <div class="assistant-message">
                    <strong>🤖 B.U.D.D.Y:</strong><br>
                    {msg["content"]}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="system-message">
                    💻 {msg["content"]}
                </div>
                """, unsafe_allow_html=True)
        
        # Show processing indicator
        if st.session_state.processing:
            st.markdown("""
            <div class="assistant-message">
                <strong>🤖 B.U.D.D.Y:</strong><br>
                <div class="loading-dots">
                    <span></span><span></span><span></span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)

def render_input():
    """Render the input area"""
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_input = st.text_input(
            "Message B.U.D.D.Y",
            placeholder="Ask me anything... or use /help for commands",
            label_visibility="collapsed",
            key="user_input"
        )
    
    with col2:
        send_clicked = st.button("📤", use_container_width=True, key="send_btn")
    
    # Voice input placeholder (would integrate with browser's Web Speech API in production)
    col3, col4, col5 = st.columns([1, 2, 1])
    with col4:
        st.caption("🎤 Voice input coming soon in mobile app")
    
    return user_input, send_clicked

def render_sidebar():
    """Render the sidebar with settings and features"""
    with st.sidebar:
        st.markdown("### 🧠 B.U.D.D.Y Core")
        
        # API Configuration
        st.markdown("#### 🔑 API Configuration")
        api_key = st.text_input(
            "Gemini API Key",
            type="password",
            value=st.session_state.api_key if st.session_state.api_key else "",
            placeholder="Enter your Gemini API key",
            help="Get your API key from https://makersuite.google.com/app/apikey"
        )
        
        if api_key and api_key != st.session_state.api_key:
            st.session_state.api_key = api_key
            st.session_state.api_configured = True
            st.success("✅ API configured!")
        
        # Model selection
        st.markdown("#### 🤖 Model")
        model = st.selectbox(
            "AI Model",
            ["gemini-2.0-flash-exp", "gemini-1.5-flash", "gemini-1.5-pro"],
            index=0
        )
        if model != st.session_state.model:
            st.session_state.model = model
        
        # Quick Actions
        st.markdown("#### ⚡ Quick Actions")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📝 New Note", use_container_width=True):
                st.session_state.show_note_dialog = True
        with col2:
            if st.button("📋 View Notes", use_container_width=True):
                st.session_state.show_notes = not st.session_state.get('show_notes', False)
        
        # Clear chat button
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.conversation_history = []
            st.rerun()
        
        # Stats display
        st.markdown("---")
        st.markdown("#### 📊 Session Stats")
        st.metric("Messages", len(st.session_state.messages))
        st.metric("Notes Saved", len(st.session_state.notes))
        
        # Conversation starters
        st.markdown("---")
        st.markdown("#### 💡 Conversation Starters")
        
        starters = [
            "What can you do?",
            "Search for latest AI news",
            "System status",
            "Save a note about my project"
        ]
        
        for starter in starters:
            if st.button(f"💬 {starter}", use_container_width=True):
                st.session_state.user_input = starter
                st.rerun()
        
        # About
        st.markdown("---")
        st.markdown("""
        <div style="text-align: center; font-size: 0.7rem; color: #666;">
            B.U.D.D.Y Mark 67<br>
            Autonomous AI Assistant<br>
            Built with ❤️
        </div>
        """, unsafe_allow_html=True)

# Note dialog
def render_note_dialog():
    """Render note creation dialog"""
    if st.session_state.get('show_note_dialog', False):
        with st.expander("📝 Create New Note", expanded=True):
            note_title = st.text_input("Title", placeholder="Note title")
            note_content = st.text_area("Content", placeholder="Write your note here...", height=150)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("💾 Save Note"):
                    if note_title and note_content:
                        asyncio.run(BuddyTools.save_note(note_title, note_content))
                        st.success("Note saved!")
                        st.session_state.show_note_dialog = False
                        st.rerun()
                    else:
                        st.warning("Please enter both title and content")
            with col2:
                if st.button("Cancel"):
                    st.session_state.show_note_dialog = False
                    st.rerun()

# Notes viewer
def render_notes_viewer():
    """Render saved notes viewer"""
    if st.session_state.get('show_notes', False):
        with st.expander("📋 Saved Notes", expanded=True):
            notes = asyncio.run(BuddyTools.get_notes())
            
            if not notes:
                st.info("No notes saved yet. Use 'remember [content]' to save notes.")
            else:
                for note in notes[-10:]:  # Show last 10 notes
                    st.markdown(f"""
                    <div class="metric-card">
                        <strong>📌 {note['title']}</strong><br>
                        <small>{note['content'][:150]}...</small><br>
                        <small style="color: #666;">🕐 {note['timestamp'][:16]}</small>
                    </div>
                    """, unsafe_allow_html=True)
            
            if st.button("Close Notes", use_container_width=True):
                st.session_state.show_notes = False
                st.rerun()

# Main App
async def main():
    """Main application entry point"""
    init_session_state()
    
    # Render UI
    render_header()
    
    # Create two columns: main chat + sidebar
    col_main, col_sidebar = st.columns([3, 1])
    
    with col_main:
        render_chat()
        
        # Input area
        user_input, send_clicked = render_input()
        
        if send_clicked and user_input:
            if st.session_state.api_key:
                ai_core = BuddyAICore(st.session_state.api_key, st.session_state.model)
                await process_command(user_input, ai_core)
                st.rerun()
            else:
                st.warning("⚠️ Please configure your Gemini API key in the sidebar to start chatting.")
        
        # Note dialog and viewer
        render_note_dialog()
        render_notes_viewer()
    
    with col_sidebar:
        render_sidebar()

# Run the app
if __name__ == "__main__":
    asyncio.run(main())