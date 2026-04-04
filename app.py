import customtkinter as ctk
import subprocess
from groq import Groq
import os
import sys

# --- CONFIGURATION ---
DEFAULT_KEY = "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" 

def get_ai_command(user_input, api_key):
    client = Groq(api_key=api_key)
      system_msg = """
      You are AgentiC. Convert requests into Windows PowerShell.
      - DO NOT USE 'wmic'. 
      - For uninstalls, use: Get-Package -Name "*name*" | Uninstall-Package
      - For apps, use: Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | Select-Object DisplayName
        RETURN ONLY THE COMMAND.
    """
    chat = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "system", "content": system_msg}, {"role": "user", "content": user_input}],
        temperature=0
    )
    return chat.choices[0].message.content.strip()

class AgentiC(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("AgentiC v1.0")
        self.geometry("600x600")
        ctk.set_appearance_mode("dark")
        
        icon_path = os.path.join(os.path.dirname(__file__), "logo.ico")
        if os.path.exists(icon_path):
            self.after(200, lambda: self.iconbitmap(icon_path))

        self.label = ctk.CTkLabel(self, text="AgentiC", font=("Arial", 42, "bold"), text_color="#00ff88")
        self.label.pack(pady=(40, 10))

        self.sublabel = ctk.CTkLabel(self, text="AI System Controller", font=("Arial", 14), text_color="gray")
        self.sublabel.pack(pady=(0, 30))

        self.entry = ctk.CTkEntry(self, placeholder_text="Enter your request...", width=500, height=50)
        self.entry.pack(pady=10)
        self.entry.bind("<Return>", lambda e: self.execute())

        self.btn = ctk.CTkButton(self, text="Run Task", fg_color="#1f538d", width=300, height=50, command=self.execute)
        self.btn.pack(pady=20)

        self.log = ctk.CTkTextbox(self, width=550, height=250, font=("Consolas", 12), fg_color="#111")
        self.log.pack(pady=10)
        self.log.insert("0.0", ">>> AgentiC System Ready...\n" + "="*50 + "\n")

    def execute(self):
        user_text = self.entry.get()
        if not user_text: return
        
        self.log.insert("end", f"User: {user_text}\n")
        self.log.insert("end", "🤖 Processing request...\n") # "Hidden" placeholder
        self.update_idletasks()
        
        try:
            # 1. AI gets the command (Internal only)
            cmd = get_ai_command(user_text, DEFAULT_KEY)
            
            # 2. Execute (Quietly)
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            # 3. Clean Response Logic
            if result.returncode == 0:
                self.log.insert("end", "✅ SUCCESS: Task completed successfully.\n\n")
            else:
                # We show the error if it fails so the user knows why
                self.log.insert("end", f"❌ FAILED: {result.stderr.strip() if result.stderr else 'Unknown system error'}\n\n")
                
        except Exception as e:
            self.log.insert("end", "⚠️ CONNECTION ERROR: Please check your internet.\n\n")
        
        self.entry.delete(0, 'end')
        self.log.see("end")

if __name__ == "__main__":
    app = AgentiC()
    app.mainloop()
