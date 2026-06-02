# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, jsonify
import os
import time
from dotenv import load_dotenv
import dashscope
from dashscope import Generation

# -------------------------- 关键修复：强制加载+打印key状态 --------------------------
load_dotenv()
app = Flask(__name__)

# 后端速率限制（防止滥用）
    
# 读取并校验Key
API_KEY = os.getenv("DASHSCOPE_API_KEY", "").strip()
dashscope.api_key = API_KEY

# 打印关键信息（终端能看到，直接定位问题）
print("="*50)
print(f"当前DASHSCOPE_API_KEY长度：{len(API_KEY)}")
print(f"Key前10位：{API_KEY[:10]}...")
print("="*50)

# 严格判断是否启用AI
ENABLE_AI = len(API_KEY) > 20
if not ENABLE_AI:
    print("❌ 警告：API Key无效/过短，将一直本地兜底！")

# 短期记忆
agent_memory = {"last_topic": "春景", "last_style": "五言", "history": []}

# 工具：意象查询
def tool_get_poetry_images(text):
    IMAGE_LIB = {"明月":"思乡、高洁","故乡":"家国情怀","梅花":"坚韧","柳树":"离别","青山":"隐逸","流水":"愁绪"}
    res = [f"{k}：{v}" for k,v in IMAGE_LIB.items() if k in text]
    return " | ".join(res) if res else "无特殊意象"

# 工具：格律校验
def tool_check_gelv(poem):
    lines = poem.strip().split("\n")
    if len(lines) == 4 and len(lines[0]) == 5: return "五言绝句，合规"
    if len(lines) == 4 and len(lines[0]) == 7: return "七言绝句，合规"
    return "句式完整"


# 从不同的 SDK 返回格式中提取文本（兼容 resp.output.text / resp.output.choices ...）
def extract_text_from_response(resp):
    try:
        # 常见：resp.output.choices -> list -> choices[0].message.content
        out = getattr(resp, 'output', None)
    except Exception:
        out = None

    # 如果 output 是一个对象并有 text
    try:
        if out is None and isinstance(resp, dict):
            out = resp.get('output')
    except Exception:
        pass

    # 优先取 choices -> message.content
    try:
        if out is not None:
            # choices 风格
            choices = getattr(out, 'choices', None)
            if choices:
                # SDK 可能返回对象列表
                first = choices[0]
                # Qwen-style: first.message.content
                if hasattr(first, 'message') and hasattr(first.message, 'content'):
                    return first.message.content
                # 其他风格：first['text'] 或 first.text
                if hasattr(first, 'text'):
                    return first.text
                if isinstance(first, dict) and 'text' in first:
                    return first['text']

            # output 直接有 text 字段
            if hasattr(out, 'text'):
                return out.text
            if isinstance(out, str):
                return out
            if isinstance(out, dict) and 'text' in out:
                return out['text']
    except Exception:
        pass

    return None

# -------------------------- 核心修复：带重试+详细错误打印 --------------------------
def agent_analyze(text):
    if not ENABLE_AI:
        return {"原诗":text,"核心意象":tool_get_poetry_images(text),"情感主旨":"抒情写景","白话译文":"本地模式","格律":tool_check_gelv(text),"说明":"本地兜底（Key无效）"}

    images = tool_get_poetry_images(text)
    # 强制模型返回 JSON，加入出处与作者字段
    json_example = '{"原诗": "...", "作者": "...", "出处": "...", "核心意象": "...", "情感主旨": "...", "白话译文": "...", "格律": "...", "说明": "..."}'
    prompt = (
        f"你是古诗词专家，解析诗句：{text}\n参考意象：{images}\n"
        "请仅返回一个 JSON 对象，包含字段：原诗, 作者, 出处, 核心意象, 情感主旨, 白话译文, 格律, 说明。"
        "不要返回任何解释或额外文本。JSON 示例：" + json_example
    )

    # 重试2次，解决网络抖动/超时
    for retry in range(2):
        try:
            print(f"🔍 正在调用AI解析（重试{retry+1}）...")
            resp = Generation.call(
                model="qwen-turbo",
                messages=[{"role":"user","content":prompt}],
                result_format="message",
                stream=False,
                temperature=0.3,
                timeout=15  # 超时15秒，避免卡死
            )
            # 提取文本（兼容多种返回格式）
            content = extract_text_from_response(resp)
            if content:
                content = content.strip()
                # 尝试解析 JSON
                import json
                try:
                    parsed = json.loads(content)
                    # 验证字段
                    required = ["原诗", "作者", "出处", "核心意象", "情感主旨", "白话译文", "格律", "说明"]
                    if all(k in parsed for k in required):
                        print("✅ AI返回有效 JSON 解析结果")
                        return {k: parsed.get(k, "") for k in required}
                    else:
                        print("⚠️ AI 返回 JSON 但字段不完整，回退到文本解析")
                except Exception:
                    # 不是 JSON，回退到原文本解析逻辑
                    try:
                        lines = content.split('\n')
                        ret = {"原诗":text,"作者":"","出处":"","核心意象":"","情感主旨":"","白话译文":"","格律":"","说明":"AI解析成功(文本)"}
                        for line in lines:
                            if line.startswith("原诗："): ret["原诗"] = line.replace("原诗：", "").strip()
                            elif line.startswith("作者："): ret["作者"] = line.replace("作者：", "").strip()
                            elif line.startswith("出处："): ret["出处"] = line.replace("出处：", "").strip()
                            elif line.startswith("核心意象："): ret["核心意象"] = line.replace("核心意象：", "").strip()
                            elif line.startswith("情感主旨："): ret["情感主旨"] = line.replace("情感主旨：", "").strip()
                            elif line.startswith("白话译文："): ret["白话译文"] = line.replace("白话译文：", "").strip()
                            elif line.startswith("格律："): ret["格律"] = line.replace("格律：", "").strip()
                            elif line.startswith("补充说明："): ret["说明"] = line.replace("补充说明：", "").strip()
                        print("✅ AI调用成功（文本解析回退）！")
                        return ret
                    except Exception:
                        print("⚠️ 文本解析也失败，继续重试/兜底")
        except Exception as e:
            print(f"❌ AI调用异常（重试{retry+1}）：{type(e).__name__}: {str(e)}")
            time.sleep(1)
    # 重试失败才兜底
    return {"原诗":text,"核心意象":tool_get_poetry_images(text),"情感主旨":"抒情写景","白话译文":"本地解析","格律":tool_check_gelv(text),"说明":"AI调用失败，本地兜底"}

# 诗词创作（同样加重试）
def agent_create(topic, style):
    agent_memory["last_topic"]=topic
    agent_memory["last_style"]=style
    agent_memory["history"].append({"topic":topic,"style":style})
    if not ENABLE_AI:
        return {"主题":topic,"格律":style,"诗词":"清风拂青山，明月照心间。","来源":"本地工具"}
    import json, re

    # helper: count Chinese characters in a line
    def count_chinese_chars(s):
        # remove whitespace and common punctuation (ASCII + common Chinese punctuation)
        s2 = re.sub(r"[\s\.,;:!\?\-\(\)\[\]\{\}\"'，。！？；：、…《》<>——·『』「」]+", "", s)
        # count CJK Unified Ideographs
        chinese_chars = re.findall(r"[\u4e00-\u9fff]", s2)
        return len(chinese_chars)

    # desired character count per line
    desired = 7 if str(style).startswith('七') else 5

    # prompt that requests JSON output
    json_example = '{"主题":"...", "格律":"...", "诗词":"第一行\\n第二行\\n第三行\\n第四行"}'
    base_prompt = (
        f"请以古诗词专家身份创作一首{style}绝句，主题：{topic}。"
        "只返回一个 JSON 对象，字段为：主题, 格律, 诗词（诗词用\\n分行）。"
        "不要任何多余解释。JSON 示例：" + json_example
    )

    # 最大重试次数（包含初始）
    max_retries = 5
    for attempt in range(max_retries):
        try:
            print(f"🔍 正在调用AI创作（尝试 {attempt+1}/{max_retries}）...")
            # use low temperature for more deterministic output
            resp = Generation.call(model="qwen-turbo", messages=[{"role":"user","content":base_prompt}], temperature=0.2, timeout=15)
            text = extract_text_from_response(resp)
            if not text:
                print("⚠️ 未获得文本，重试")
                time.sleep(1)
                continue

            # try parse JSON
            try:
                parsed = json.loads(text.strip())
                poem_text = parsed.get('诗词') or parsed.get('poem') or ''
            except Exception:
                # if not JSON try to extract the first {...} substring
                m = re.search(r"\{.*\}", text, re.S)
                if m:
                    try:
                        parsed = json.loads(m.group())
                        poem_text = parsed.get('诗词') or parsed.get('poem') or ''
                    except Exception:
                        poem_text = text
                else:
                    poem_text = text

            poem_text = poem_text.strip()
            # validate per-line char count
            lines = [ln.strip() for ln in poem_text.split("\n") if ln.strip()]
            if len(lines) >= 4:
                ok = all(count_chinese_chars(ln) == desired for ln in lines[:4])
            else:
                ok = False

            if ok:
                gelv = tool_check_gelv('\n'.join(lines[:4]))
                print("✅ AI创作成功并满足字数要求！")
                return {"主题": topic, "格律": f"{style}绝句 | {gelv}", "诗词": '\n'.join(lines[:4]), "来源": "阿里云LLM"}
            else:
                print(f"⚠️ 生成未满足每行 {desired} 字要求，尝试重试或更严格提示。")
                # strengthen the prompt for next attempt
                base_prompt = (
                    f"请严格创作一首{style}绝句，主题：{topic}。每行必须恰好{desired}个汉字，不可多不可少，"
                    "不要任何注释或解释，只返回 JSON：{\"主题\":..., \"格律\":..., \"诗词\":\"行1\\n行2\\n行3\\n行4\"}"
                )
                time.sleep(1)
                continue

        except Exception as e:
            print(f"❌ 创作异常（尝试{attempt+1}）：{type(e).__name__}: {e}")
            time.sleep(1)

    # 若所有尝试都失败，则进行自动重组：从已有文本中提取汉字并按每行恰好desired个汉字重组为四行
    print("⚠️ 多次重试后仍未能严格生成指定字数的诗句，尝试自动调整为每行恰好指定字数...")
    final_text = poem_text if 'poem_text' in locals() else ''
    # 提取所有汉字
    import re
    chars = re.findall(r"[\u4e00-\u9fff]", final_text)
    if len(chars) < desired * 4:
        # 如果汉字不足，尝试从主题和默认短句补齐
        pad_source = list(re.findall(r"[\u4e00-\u9fff]", topic + '清风明月'))
        chars.extend(pad_source * ((desired * 4 - len(chars)) // max(1, len(pad_source)) + 1))

    # 组成严格每行desired个汉字的四行诗
    composed_lines = []
    for i in range(4):
        start = i * desired
        line_chars = chars[start:start + desired]
        composed_lines.append(''.join(line_chars))

    composed = '\n'.join(composed_lines)
    gelv = tool_check_gelv(composed)
    return {"主题": topic, "格律": f"{style}（已自动调整） | {gelv}", "诗词": composed, "来源": "自动重组兜底"}

@app.route('/')
def index():
    # 渲染模板后在服务器端再次净化，严格去除任何“思政”相关文本，作为防御性措施
    html = render_template('index.html')
    # 直接返回渲染后的模板（不做任何服务器端的文本替换或打印）
    return html
@app.route('/api/parse', methods=['POST'])
def api_parse():
    return jsonify(agent_analyze(request.json.get("text","")))


@app.route('/api/create', methods=['POST'])
def api_create():
    return jsonify(agent_create(request.json.get("topic","春景"), request.json.get("style","五言")))

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=8080)