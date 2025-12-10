# madison_client.py

def call_madison_agent(prompt: str,
                       goal: str,
                       audience: str,
                       tone: str) -> str:
    """
    暫時用 demo 內容模擬 Madison agent 的回應。
    之後你可以把這段換成真正的 API 呼叫。
    """
    demo_answer = f"""
**Persona Pulse · Madison 建議摘要**

**🎯 目標 (Goal)**  
- {goal}

**👥 目標受眾 (Audience)**  
- {audience}

**🎙 建議語氣 (Tone)**  
- {tone}

**📌 你描述的品牌挑戰**  
> {prompt}

**🧠 建議方向 (示意)**  
- 釐清核心價值主張，聚焦在「情緒上的承諾」而不是功能清單  
- 把訊息分成「現況痛點 → 解決方案 → 情緒結果」三層  
- 針對 {audience} 使用 {tone} 的語氣，降低技術門檻、提升信任感

（之後這一區會換成 Madison agent 的真實輸出）
"""
    return demo_answer.strip()

