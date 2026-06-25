import os
import json
import time
import secrets
from datetime import datetime
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

# ========== إعدادات ==========
SERVICES = {
    # محادثة
    "chat": {
        "wormgpt": {
            "name": "WormGPT",
            "url": "https://wormgpt2-u2rn.vercel.app/chat",
            "method": "GET",
            "params": {"q": "{text}"},
            "response_key": "reply"
        },
        "gpt5nano": {
            "name": "GPT-5 Nano",
            "url": "https://gpt5nano.vercel.app/chat",
            "method": "GET",
            "params": {"text": "{text}"},
            "response_key": "reply"
        },
        "deepseek": {
            "name": "DeepSeek",
            "url": "https://deepseek-nor.vercel.app/deepseek",
            "method": "GET",
            "params": {"text": "{text}", "uid": "{uid}"},
            "response_key": "reply"
        },
        "gemini": {
            "name": "Gemini 2.5 Flash",
            "url": "https://gemini-nor.vercel.app/gemini",
            "method": "GET",
            "params": {"text": "{text}"},
            "response_key": "reply"
        },
        "chatgpt": {
            "name": "ChatGPT الرسمي",
            "url": "http://93.115.101.109:12131/chat",
            "method": "GET",
            "params": {"text": "{text}", "model": "gpt-4o"},
            "response_key": "reply"
        },
        "deeppro": {
            "name": "DeepSeek Pro",
            "url": "https://deepseek-norpro.vercel.app/deeppro",
            "method": "POST",
            "params": {"model": "1", "message": "{text}"},
            "response_key": "response"
        },
        "blackbox": {
            "name": "Blackbox AI",
            "url": "https://black-box-by-nour-w7nv.vercel.app/chat",
            "method": "GET",
            "params": {"q": "{text}"},
            "response_key": "reply"
        },
        "k_gemini": {
            "name": "KILWA Gemini",
            "url": "http://de3.bot-hosting.net:21007/kilwa-chat",
            "method": "GET",
            "params": {"text": "{text}"},
            "response_key": "reply"
        },
        "k_gpt5nano": {
            "name": "KILWA GPT-5 Nano",
            "url": "http://de3.bot-hosting.net:21007/kilwa-chatgpt",
            "method": "GET",
            "params": {"text": "{text}"},
            "response_key": "reply"
        },
        "deepseek_free": {
            "name": "DeepSeek Free",
            "url": "https://deep-seek-inmn.vercel.app/chat",
            "method": "GET",
            "params": {"q": "{text}"},
            "response_key": "reply"
        },
        "multimodel": {
            "name": "Multi-Model (GPT, Grok, Gemini)",
            "url": "https://full-stack-api-seven.vercel.app/v1/chat/completions",
            "method": "POST",
            "params": {"message": "{text}", "model_choice": "1"},
            "response_key": "choices[0].Message.content"
        }
    },
    # صور
    "image": {
        "photo_gen": {
            "name": "AI Photo Generator",
            "url": "http://93.115.101.144:15504/generate",
            "method": "GET",
            "params": {"prompt": "{text}"},
            "response_key": "images"
        }
    },
    # صوت
    "voice": {
        "tts_devil": {
            "name": "TTS Devil (عربي)",
            "url": "http://93.115.101.179:9155/tts",
            "method": "GET",
            "params": {"text": "{text}", "lang": "ar"},
            "response_key": "audio_url"
        },
        "tts_google": {
            "name": "TTS Google",
            "url": "https://text-to-speech-noor.vercel.app/tts",
            "method": "GET",
            "params": {"text": "{text}"},
            "response_key": None  # binary audio
        }
    }
}

OWNER = "@E4_NQ"
CHANNEL = "https://t.me/R4_QX"
DEVELOPER = "Noor"

# ========== دوال مساعدة ==========
def get_nested_value(data, key_path):
    keys = key_path.replace('[', '.').replace(']', '').split('.')
    val = data
    for k in keys:
        if isinstance(val, dict):
            val = val.get(k)
        elif isinstance(val, list) and k.isdigit():
            val = val[int(k)]
        else:
            return None
    return val

def call_service(service, text, uid=None):
    cfg = SERVICES.get(service["category"], {}).get(service["model"])
    if not cfg:
        return None, "Service not found"

    url = cfg["url"]
    method = cfg["method"]
    params = {}
    for k, v in cfg["params"].items():
        if v == "{text}":
            params[k] = text
        elif v == "{uid}":
            params[k] = uid or "default"
        else:
            params[k] = v

    try:
        if method == "GET":
            resp = requests.get(url, params=params, timeout=30)
        else:
            resp = requests.post(url, data=params, timeout=30)
        resp.raise_for_status()

        # إذا كانت خدمة صوتية binary
        if service["category"] == "voice" and cfg["response_key"] is None:
            return resp.content, None

        data = resp.json()
        if cfg["response_key"]:
            result = get_nested_value(data, cfg["response_key"])
            return result, None
        return data, None
    except Exception as e:
        return None, str(e)

# ========== صفحة رئيسية (اختيار بسيط) ==========
@app.route('/')
def index():
    html = '''
    <html dir="rtl">
    <head><meta charset="UTF-8"><title>Noor API Hub</title>
    <style>body{font-family:sans-serif;background:#0a0a0a;color:#fff;padding:20px} h1{color:#c084fc} .service{margin:10px 0} a{color:#a855f7}</style>
    </head>
    <body>
    <h1>🚀 Noor API Hub</h1>
    <p>جميع خدمات نور تحت سقف واحد</p>
    <h2>📚 التوثيق</h2>
    <ul>
    <li><a href="/docs">/docs</a> - OpenAPI JSON</li>
    <li><a href="/v1/models">/v1/models</a> - قائمة النماذج</li>
    <li><a href="/v1/health">/v1/health</a> - فحص الصحة</li>
    </ul>
    <h2>🛠️ تجربة سريعة</h2>
    <p>GET /v1/chat?model=wormgpt&text=مرحباً</p>
    <p>POST /v1/chat/completions (OpenAI style)</p>
    </body>
    </html>
    '''
    return html

# ========== OpenAPI Docs ==========
@app.route('/docs')
def docs():
    doc = {
        "openapi": "3.0.0",
        "info": {
            "title": "Noor API Hub",
            "version": "1.0.0",
            "description": "بوابة موحدة لجميع خدمات نور (محادثة، صور، صوت)"
        },
        "paths": {
            "/v1/chat": {
                "get": {
                    "summary": "إرسال سؤال لنموذج محادثة",
                    "parameters": [
                        {"name": "model", "in": "query", "required": True, "schema": {"type": "string"}},
                        {"name": "text", "in": "query", "required": True, "schema": {"type": "string"}},
                        {"name": "uid", "in": "query", "schema": {"type": "string"}}
                    ],
                    "responses": {"200": {"description": "رد النموذج"}}
                }
            },
            "/v1/chat/completions": {
                "post": {
                    "summary": "واجهة OpenAI style",
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "model": {"type": "string"},
                                        "messages": {"type": "array"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {"200": {"description": "رد بصيغة OpenAI"}}
                }
            },
            "/v1/image": {
                "get": {
                    "summary": "توليد صورة",
                    "parameters": [
                        {"name": "prompt", "in": "query", "required": True, "schema": {"type": "string"}}
                    ],
                    "responses": {"200": {"description": "روابط الصور"}}
                }
            },
            "/v1/tts": {
                "get": {
                    "summary": "تحويل نص إلى كلام",
                    "parameters": [
                        {"name": "text", "in": "query", "required": True, "schema": {"type": "string"}},
                        {"name": "service", "in": "query", "schema": {"type": "string", "default": "tts_devil"}}
                    ],
                    "responses": {"200": {"description": "رابط الصوت أو ملف audio/mpeg"}}
                }
            },
            "/v1/models": {
                "get": {
                    "summary": "قائمة جميع النماذج المتاحة"
                }
            },
            "/v1/health": {
                "get": {
                    "summary": "فحص صحة الخدمة"
                }
            }
        }
    }
    return jsonify(doc)

# ========== قائمة النماذج ==========
@app.route('/v1/models')
def list_models():
    all_models = {}
    for category, models in SERVICES.items():
        for key, cfg in models.items():
            all_models[f"{category}/{key}"] = {
                "name": cfg["name"],
                "category": category,
                "method": cfg["method"],
                "url": cfg["url"]
            }
    return jsonify({"models": all_models})

# ========== Health ==========
@app.route('/v1/health')
def health():
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})

# ========== محادثة (GET) ==========
@app.route('/v1/chat', methods=['GET'])
def chat_get():
    model = request.args.get('model', 'wormgpt')
    text = request.args.get('text', '')
    uid = request.args.get('uid', '')
    if not text:
        return jsonify({"error": "Parameter 'text' is required"}), 400

    # حدد الفئة
    category = 'chat'
    if model in SERVICES.get('chat', {}):
        category = 'chat'
    elif model in SERVICES.get('image', {}):
        category = 'image'
    elif model in SERVICES.get('voice', {}):
        category = 'voice'
    else:
        return jsonify({"error": f"Unknown model: {model}"}), 400

    result, error = call_service({"category": category, "model": model}, text, uid)
    if error:
        return jsonify({"error": error}), 500

    return jsonify({
        "status": "success",
        "model": model,
        "result": result,
        "owner": OWNER,
        "channel": CHANNEL,
        "developer": DEVELOPER
    })

# ========== واجهة OpenAI style ==========
@app.route('/v1/chat/completions', methods=['POST'])
def chat_completions():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400

    model = data.get('model', 'wormgpt')
    messages = data.get('messages', [])
    # استخراج آخر رسالة user
    text = ''
    for msg in reversed(messages):
        if msg.get('role') == 'user':
            text = msg.get('content', '')
            break
    if not text:
        return jsonify({"error": "No user message found"}), 400

    result, error = call_service({"category": "chat", "model": model}, text)
    if error:
        return jsonify({"error": error}), 500

    return jsonify({
        "id": "chatcmpl-" + secrets.token_hex(12),
        "object": "chat.completion",
        "created": int(time.time()),
        "model": model,
        "choices": [{
            "index": 0,
            "message": {"role": "assistant", "content": result},
            "finish_reason": "stop"
        }],
        "owner": OWNER,
        "channel": CHANNEL,
        "developer": DEVELOPER
    })

# ========== توليد صورة ==========
@app.route('/v1/image', methods=['GET'])
def generate_image():
    prompt = request.args.get('prompt', '')
    if not prompt:
        return jsonify({"error": "Parameter 'prompt' is required"}), 400
    result, error = call_service({"category": "image", "model": "photo_gen"}, prompt)
    if error:
        return jsonify({"error": error}), 500
    return jsonify({"status": "success", "images": result, "owner": OWNER})

# ========== TTS ==========
@app.route('/v1/tts', methods=['GET'])
def tts():
    text = request.args.get('text', '')
    service_name = request.args.get('service', 'tts_devil')
    if not text:
        return jsonify({"error": "Parameter 'text' is required"}), 400
    result, error = call_service({"category": "voice", "model": service_name}, text)
    if error:
        return jsonify({"error": error}), 500
    if isinstance(result, bytes):
        from flask import Response
        return Response(result, mimetype='audio/mpeg')
    else:
        return jsonify({"status": "success", "audio_url": result, "owner": OWNER})

# ========== تشغيل ==========
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
