# Very simple categorization + priority logic.
# If OPENAI_API_KEY is set, we optionally use LangChain with OpenAI for categorization.
import os, re

CATEGORY_KEYWORDS = {
    "Plumbing": ["leak", "pipe", "toilet", "sink", "tap", "water heater", "clog", "drain"],
    "Electrical": ["power", "socket", "plug", "light", "switch", "breaker", "short", "wiring"],
    "HVAC": ["aircon", "air conditioner", "ac", "hvac", "cool", "heat", "thermostat", "vent"],
    "Cleaning": ["clean", "mold", "smell", "odor", "stain"],
    "General": ["door", "window", "floor", "paint", "lock", "key", "wall", "ceiling"]
}

def rule_based_category(text: str):
    t = text.lower()
    for cat, kws in CATEGORY_KEYWORDS.items():
        for k in kws:
            if k in t:
                return cat
    return "General"

def rule_based_priority(text: str):
    t = text.lower()
    high_terms = ["flood", "sparks", "fire", "smoke", "electrocute", "no power", "burst"]
    for k in high_terms:
        if k in t:
            return "High"
    if any(k in t for k in ["leak", "no water", "aircon not working", "no aircon", "toilet not flushing"]):
        return "Medium"
    return "Low"

def categorize_and_prioritize(text: str):
    use_llm = bool(os.environ.get("OPENAI_API_KEY"))
    if use_llm:
        try:
            from langchain.chat_models import ChatOpenAI
            from langchain.prompts import ChatPromptTemplate
            llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
            prompt = ChatPromptTemplate.from_template(
                "Classify the maintenance issue into one of: Plumbing, Electrical, HVAC, Cleaning, General. "
                "Also return a priority (High, Medium, Low). "
                "Respond as JSON with keys category and priority.\n\nIssue: {issue}"
            )
            chain = prompt | llm
            resp = chain.invoke({"issue": text})
            print(f"LLM response: {resp.content}")
            import json
            data = {}
            try:
                data = json.loads(resp.content)
            except Exception:
                m1 = re.search(r"category\W+(Plumbing|Electrical|HVAC|Cleaning|General)", resp.content, re.I)
                m2 = re.search(r"priority\W+(High|Medium|Low)", resp.content, re.I)
                data = {
                    "category": m1.group(1).title() if m1 else rule_based_category(text),
                    "priority": m2.group(1).title() if m2 else rule_based_priority(text)
                }
            return data["category"], data["priority"]
        except Exception:
            pass
    return rule_based_category(text), rule_based_priority(text)


# === 改过的地方：增加测试入口 ===
if __name__ == "__main__":   # ### 改动：增加测试入口
    test_issues = [
        "Water is leaking under the sink",
        "Power socket sparks when used",
        "The air conditioner is not cooling",
        "There is a strange odor in the bathroom",
        "The door lock is broken",
        "The ceiling is stained and needs repainting"
    ]

    print("=== AI Agent Test Run ===")
    if os.environ.get("OPENAI_API_KEY"):
        print("🔑 Using OpenAI API (LLM mode)")
    else:
        print("⚡ Using Rule-based logic (no API key detected)")

    for issue in test_issues:
        cat, pri = categorize_and_prioritize(issue)
        print(f"Issue: {issue}\n → Category: {cat}, Priority: {pri}\n")
