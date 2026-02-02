import os
import threading
import customtkinter as ctk
from dotenv import load_dotenv
from openai import OpenAI

# --- Logic Setup ---
load_dotenv()
client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url="https://api.groq.com/openai/v1")

# 1. Researcher Agent: Focuses on raw data gathering
def researcher_agent(topic, feedback=""):
    prompt = f"Role: Senior Research Analyst. Topic: {topic}. "
    if feedback:
        prompt += f"Previous attempt was rejected. Feedback: {feedback}. Provide 3 better/different facts."
    else:
        prompt += "Provide 3 important, recent facts."
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "system", "content": "You are a factual researcher."},
                  {"role": "user", "content": prompt}],
        temperature=0.4,
    )
    return response.choices[0].message.content

# 2. Critic Agent: Autonomous decision maker (Pass/Fail)
def critic_agent(research):
    prompt = f"""
    Role: Quality Assurance Critic.
    Analyze this research:
    {research}
    
    If the research is detailed and factual, reply with: 'PASSED'.
    If the research is vague or repetitive, reply with 'REJECTED: ' followed by your specific criticism.
    """
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1, # Low temperature for consistent logic
    )
    return response.choices[0].message.content

# 3. Writer Agent: Final creative output
def writer_agent(topic, research):
    prompt = f"Role: Tech Writer. Topic: {topic}. Research: {research}. Create a short Markdown blog post."
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
    )
    return response.choices[0].message.content

# --- UI Setup ---
class AIAgentApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Multi-Agent Autonomous System")
        self.geometry("800x700")
        ctk.set_appearance_mode("dark")

        self.label = ctk.CTkLabel(self, text="Project Domain: Autonomous Blog Research", font=("Arial", 18, "bold"))
        self.label.pack(pady=10)

        self.entry = ctk.CTkEntry(self, width=500, placeholder_text="Enter research topic...")
        self.entry.pack(pady=10)

        self.btn = ctk.CTkButton(self, text="Initialize Agents", command=self.start_thread, fg_color="#2c3e50")
        self.btn.pack(pady=20)

        self.output_text = ctk.CTkTextbox(self, width=750, height=450, font=("Courier New", 12))
        self.output_text.pack(pady=10, padx=20)

    def start_thread(self):
        self.btn.configure(state="disabled", text="Agents Interacting...")
        self.output_text.delete("1.0", "end")
        threading.Thread(target=self.run_autonomous_loop, daemon=True).start()

    def run_autonomous_loop(self):
        topic = self.entry.get()
        if not topic:
            self.update_output("SYSTEM: No topic provided.")
            self.btn.configure(state="normal", text="Initialize Agents")
            return

        research = ""
        feedback = ""
        max_retries = 3
        
        # --- THE AGENTIC LOOP ---
        for attempt in range(max_retries):
            self.update_output(f"🔍 [Researcher] (Attempt {attempt+1}): Gathering data...")
            research = researcher_agent(topic, feedback)
            self.update_output(f"   Data found: {research[:100]}...")

            self.update_output(f"⚖️ [Critic]: Evaluating research quality...")
            critic_response = critic_agent(research)

            if "PASSED" in critic_response.upper():
                self.update_output("✅ [Critic]: Research approved.")
                break
            else:
                feedback = critic_response
                self.update_output(f"❌ [Critic]: {feedback}")
                if attempt == max_retries - 1:
                    self.update_output("⚠️ [System]: Max retries reached. Proceeding with best available data.")

        self.update_output("✍️ [Writer]: Compiling final report...")
        final_post = writer_agent(topic, research)
        self.update_output(f"\n--- FINAL AGENT OUTPUT ---\n\n{final_post}")
        
        self.btn.configure(state="normal", text="Initialize Agents")

    def update_output(self, text):
        self.output_text.insert("end", f"{text}\n\n")
        self.output_text.see("end")

if __name__ == "__main__":
    app = AIAgentApp()
    app.mainloop()