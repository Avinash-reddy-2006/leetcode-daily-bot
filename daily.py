import json
import os
import re
import urllib.request

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.1-flash-lite")


def post_json(url, payload, headers=None, timeout=30):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=headers or {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def get_json(url, timeout=30):
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def fetch_daily():
    query = """
    query questionOfToday {
      activeDailyCodingChallengeQuestion {
        date
        link
        question {
          title
          titleSlug
          difficulty
          content
          codeSnippets { lang langSlug code }
        }
      }
    }
    """
    data = post_json(
        "https://leetcode.com/graphql",
        {"query": query, "operationName": "questionOfToday"},
        headers={"Content-Type": "application/json", "Referer": "https://leetcode.com"},
    )
    q = data["data"]["activeDailyCodingChallengeQuestion"]
    question = q["question"]
    content = re.sub(r"<[^>]+>", " ", question.get("content") or "")
    content = content.replace("&nbsp;", " ").replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    content = re.sub(r"\s+", " ", content).strip()
    snippets = question.get("codeSnippets") or []
    java = next((s["code"] for s in snippets if s.get("langSlug") == "java"), "class Solution {\n}\n")
    return {
        "title": question["title"],
        "difficulty": question["difficulty"],
        "link": "https://leetcode.com" + q["link"],
        "content": content,
        "javaStub": java,
    }


def generate_solution(problem):
    prompt = f"""Complete this LeetCode problem in Java.
Output ONLY the final Java code. Do NOT include markdown fences, explanations, or extra text.
Keep the exact class name and method signature from the given Java stub so it can be pasted directly into LeetCode.

Title: {problem['title']} ({problem['difficulty']})
Link: {problem['link']}

Problem:
{problem['content']}

Java stub (complete this):
{problem['javaStub']}"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    data = post_json(url, {"contents": [{"parts": [{"text": prompt}]}]})
    parts = data["candidates"][0]["content"]["parts"]
    text = "\n".join(p.get("text", "") for p in parts).strip()
    text = re.sub(r"^```[a-zA-Z]*\n?", "", text)
    text = re.sub(r"\n?```$", "", text).strip()
    return text


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def send_telegram(problem, solution):
    header = f"<b>LeetCode Daily:</b> {esc(problem['title'])} ({esc(problem['difficulty'])})\n{esc(problem['link'])}\n\n"
    code_block = f"<pre><code class=\"language-java\">{esc(solution)}</code></pre>"
    msg = header + code_block
    if len(msg) > 4000:
        max_code = 4000 - len(header) - len('<pre><code class="language-java"></code></pre>') - 20
        solution = solution[: max(0, max_code)] + "\n// ...(truncated)"
        msg = header + f"<pre><code class=\"language-java\">{esc(solution)}</code></pre>"

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    post_json(url, {"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "HTML"})


def main():
    problem = fetch_daily()
    solution = generate_solution(problem)
    send_telegram(problem, solution)
    print("Sent:", problem["title"])


if __name__ == "__main__":
    main()
