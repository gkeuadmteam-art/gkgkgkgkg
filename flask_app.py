import os
import hmac
import hashlib
import json
import time
import logging
from datetime import datetime
from urllib.parse import parse_qs
from flask import Flask, request, jsonify, Response
from werkzeug.utils import secure_filename
import requests
from pytz import timezone
import re  # --- NEW: Для проверки ключевых слов ---

# --- FIX: Try-except для импорта genai ---
try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    genai = None
    GENAI_AVAILABLE = False
    logging.warning("google-generativeai not installed. Install with: pip install google-generativeai")

# --- LOGGING SETUP ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- SETTINGS ---
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
BOT_TOKEN = os.environ.get('BOT_TOKEN', '8381071450:AAGZd-F3yP_l-qIXX-n6z-pvcbLE_CG8bq4')
# --- FIX: Правильный os.environ.get с дефолтным значением ---
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', 'AIzaSyAT5MNjxX5f4QUfhWIu9x_eNs3VLqViF-c')
ADMIN_TELEGRAM_IDS = [6091062218, 7497803451]
LOGGING_CHAT_ID = '-1003018803902'
LOGGING_TOPIC_ID = 5570  # Topic ID for LOGGING
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'temp_uploads')
DB_FILE = os.path.join(BASE_DIR, 'data.json')
MOSCOW_TZ = timezone('Europe/Moscow')

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if GEMINI_API_KEY and GENAI_AVAILABLE:
    genai.configure(api_key=GEMINI_API_KEY)
# --- MODERN HTML, CSS, JS TEMPLATE --- (Completely rewritten for modern interface, error-free functionality, and improved UX)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ru" class="sci-fi-theme">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <meta name="description" content="Violinni AI - Neural Interface">
    <meta name="theme-color" content="#000000">
    <title>Violinni AI</title>
    <script src="https://telegram.org/js/telegram-web-app.js"></script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;900&family=Exo+2:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/monokai-sublime.min.css">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>

    <script src="https://cdn.tailwindcss.com"></script>

    <script>

      tailwind.config = {

        darkMode: 'class',

        theme: {

          extend: {

            colors: {

              indigo: {

                50: '#eef2ff',

                100: '#e0e7ff',

                200: '#c7d2fe',

                300: '#a5b4fc',

                400: '#818cf8',

                500: '#6366f1',

                600: '#4f46e5',

                700: '#4338ca',

                800: '#3730a3',

                900: '#312e81',

              }

            }

          }

        }

      }

    </script>

    <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
    <style>
        :root {
            /* Cyberpunk Neural Interface Theme */
            --bg-primary: #000000;
            --bg-secondary: rgba(10, 10, 10, 0.9);
            --bg-tertiary: rgba(26, 10, 26, 0.95);
            --bg-glass: rgba(0, 0, 0, 0.2);
            --bg-hover: rgba(0, 255, 255, 0.1);
            --bg-active: rgba(255, 0, 255, 0.15);

            /* Neon color palette */
            --accent-primary: #e0e0e0;
            --accent-secondary: #ffffff;
            --accent-muted: #666666;
            --accent-success: #00ff88;
            --accent-error: #ff0040;
            --accent-warning: #ffaa00;
            --accent-info: #00aaff;
            --accent-cyan: #00ffff;
            --accent-purple: #ff00ff;
            --accent-green: #00ff00;

            --border-primary: rgba(0, 255, 255, 0.3);
            --border-secondary: rgba(255, 0, 255, 0.2);
            --border-focus: rgba(0, 255, 255, 0.6);

            /* Holographic shadows */
            --shadow-sm: 0 2px 4px rgba(0, 255, 255, 0.1);
            --shadow-md: 0 4px 8px rgba(255, 0, 255, 0.15);
            --shadow-lg: 0 8px 16px rgba(0, 255, 255, 0.2);
            --shadow-xl: 0 16px 32px rgba(255, 0, 255, 0.3);
            --shadow-glow: 0 0 20px rgba(0, 255, 255, 0.4);
            --shadow-neural: 0 0 10px rgba(255, 0, 255, 0.3);

            /* Spacing system */
            --spacing-xs: 4px;
            --spacing-sm: 8px;
            --spacing-md: 16px;
            --spacing-lg: 24px;
            --spacing-xl: 32px;
            --spacing-2xl: 48px;

            /* Border radius system */
            --radius-sm: 6px;
            --radius-md: 8px;
            --radius-lg: 12px;
            --radius-xl: 16px;
            --radius-full: 9999px;

            /* Typography */
            --font-mono: 'Orbitron', monospace;
            --font-sans: 'Exo 2', sans-serif;
            --font-size-xs: 0.75rem;
            --font-size-sm: 0.875rem;
            --font-size-base: 1rem;
            --font-size-lg: 1.125rem;
            --font-size-xl: 1.25rem;
            --font-size-2xl: 1.5rem;
            --font-size-3xl: 1.875rem;

            /* Transitions */
            --transition-fast: all 0.15s cubic-bezier(0.4, 0, 0.2, 1);
            --transition-normal: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
            --transition-slow: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);

            /* Action colors */
            --color-like: #00ff88;
            --color-dislike: #ff0040;
            --color-regen: #00aaff;
            --color-copy: #ffaa00;
            --color-share: #ff00ff;
        }
        *, *::before, *::after {
            box-sizing: border-box;
        }

        html {
            font-size: 16px;
            line-height: 1.5;
        }

        body {
            margin: 0;
            padding: 0;
            min-height: 100vh;
            font-family: var(--font-sans);
            background: var(--bg-primary);
            color: var(--accent-primary);
            font-size: var(--font-size-base);
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
            overflow-x: hidden;
            touch-action: pan-y;
            position: relative;
        }

        /* Cosmic Void Background */
        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background:
                radial-gradient(circle at 20% 50%, rgba(0, 255, 255, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 80% 20%, rgba(255, 0, 255, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 40% 80%, rgba(0, 255, 0, 0.1) 0%, transparent 50%),
                var(--bg-primary);
            animation: voidPulse 8s ease-in-out infinite;
            z-index: -2;
        }

        @keyframes voidPulse {
            0%, 100% { opacity: 0.8; }
            50% { opacity: 1; }
        }

        /* Animated Particles */
        body::after {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-image:
                radial-gradient(circle at 10% 20%, rgba(0, 255, 255, 0.3) 1px, transparent 1px),
                radial-gradient(circle at 90% 80%, rgba(255, 0, 255, 0.3) 1px, transparent 1px),
                radial-gradient(circle at 50% 50%, rgba(0, 255, 0, 0.3) 1px, transparent 1px);
            background-size: 100px 100px, 150px 150px, 200px 200px;
            animation: particleDrift 20s linear infinite;
            z-index: -1;
        }

        @keyframes particleDrift {
            0% { transform: translateY(0) rotate(0deg); }
            100% { transform: translateY(-100vh) rotate(360deg); }
        }

        /* Neural focus styles */
        *:focus {
            outline: 2px solid var(--accent-cyan);
            outline-offset: 2px;
            box-shadow: 0 0 10px var(--accent-cyan);
        }

        /* Holographic button reset */
        button {
            background: none;
            border: none;
            padding: 0;
            margin: 0;
            font: inherit;
            color: inherit;
            cursor: pointer;
            position: relative;
            overflow: hidden;
        }

        button::before {
            content: '';
            position: absolute;
            inset: 0;
            background: linear-gradient(45deg, var(--accent-cyan), var(--accent-purple));
            opacity: 0;
            transition: var(--transition-fast);
        }

        button:hover::before {
            opacity: 0.1;
        }

        /* Neural input reset */
        input, textarea {
            font: inherit;
            color: inherit;
            background: transparent;
            border: 1px solid var(--border-primary);
            transition: var(--transition-fast);
        }

        input:focus, textarea:focus {
            border-color: var(--accent-cyan);
            box-shadow: 0 0 10px var(--accent-cyan);
        }
        /* === HOLOGRAPHIC WELCOME SCREEN === */
        .welcome-screen {
            position: fixed;
            inset: 0;
            background: var(--bg-primary);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 1000;
            padding: var(--spacing-lg);
            transition: var(--transition-slow);
            opacity: 1;
            touch-action: pan-y;
        }

        .welcome-screen.hidden {
            opacity: 0;
            pointer-events: none;
            visibility: hidden;
        }

        .welcome-content {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: var(--spacing-2xl);
            max-width: 480px;
            width: 100%;
            text-align: center;
            animation: portalEntry 0.8s ease-out;
            padding: var(--spacing-lg);
            background: var(--bg-glass);
            border-radius: var(--radius-xl);
            box-shadow: var(--shadow-xl);
            backdrop-filter: blur(20px);
            border: 1px solid var(--border-primary);
            position: relative;
            overflow: hidden;
        }

        .welcome-content::before {
            content: '';
            position: absolute;
            inset: -2px;
            background: linear-gradient(45deg, var(--accent-cyan), var(--accent-purple), var(--accent-green));
            border-radius: var(--radius-xl);
            z-index: -1;
            animation: borderScan 3s linear infinite;
        }

        @keyframes portalEntry {
            from {
                opacity: 0;
                transform: scale(0.8) rotateY(90deg);
            }
            to {
                opacity: 1;
                transform: scale(1) rotateY(0deg);
            }
        }

        @keyframes borderScan {
            0% { clip-path: inset(0 100% 0 0); }
            50% { clip-path: inset(0 0 0 0); }
            100% { clip-path: inset(0 0 100% 0); }
        }

        .welcome-avatar {
            width: 120px;
            height: 120px;
            border-radius: var(--radius-full);
            object-fit: cover;
            border: 3px solid var(--border-primary);
            transition: var(--transition-normal);
            box-shadow: var(--shadow-lg);
            animation: orbPulse 2s ease-in-out infinite;
            position: relative;
        }

        .welcome-avatar::before {
            content: '';
            position: absolute;
            inset: -4px;
            border-radius: var(--radius-full);
            background: linear-gradient(45deg, var(--accent-cyan), var(--accent-purple));
            opacity: 0.3;
            animation: orbGlow 2s ease-in-out infinite alternate;
        }

        @keyframes orbPulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }

        @keyframes orbGlow {
            0% { opacity: 0.2; }
            100% { opacity: 0.5; }
        }

        .welcome-avatar:hover {
            border-color: var(--accent-cyan);
            box-shadow: var(--shadow-glow);
            transform: scale(1.05);
            animation-play-state: paused;
        }

        .welcome-title {
            font-size: var(--font-size-3xl);
            font-weight: 700;
            color: var(--accent-primary);
            margin: 0;
            line-height: 1.2;
            font-family: var(--font-mono);
            text-shadow: 0 0 10px var(--accent-cyan), 0 0 20px var(--accent-cyan);
            animation: glitchText 3s ease-in-out infinite;
            position: relative;
        }

        @keyframes glitchText {
            0%, 100% { text-shadow: 0 0 10px var(--accent-cyan), 0 0 20px var(--accent-cyan); }
            50% { text-shadow: 2px 0 10px var(--accent-purple), -2px 0 10px var(--accent-green); }
        }

        .welcome-subtitle {
            font-size: var(--font-size-lg);
            color: var(--accent-secondary);
            margin: var(--spacing-sm) 0 0 0;
            opacity: 0.8;
            font-weight: 400;
            font-family: var(--font-sans);
        }

        .welcome-input-area {
            width: 100%;
            position: relative;
        }

        .welcome-file-preview {
            display: flex;
            flex-direction: column;
            align-items: flex-start;
            gap: var(--spacing-sm);
            background: var(--bg-tertiary);
            border: 1px solid var(--border-primary);
            border-radius: var(--radius-lg);
            padding: var(--spacing-md);
            margin-bottom: var(--spacing-md);
            font-size: var(--font-size-sm);
            color: var(--accent-secondary);
            animation: slideDown 0.3s ease-out;
            box-shadow: var(--shadow-sm);
            position: relative;
            overflow: hidden;
        }

        .welcome-file-preview::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, var(--accent-info), var(--accent-success));
            animation: progressShimmer 2s ease-in-out infinite;
        }

        @keyframes progressShimmer {
            0%, 100% { opacity: 0.5; }
            50% { opacity: 1; }
        }

        #welcome-upload-progress {
            width: 100%;
            display: flex;
            flex-direction: column;
            gap: var(--spacing-xs);
        }

        .welcome-input-wrapper {
            display: flex;
            align-items: flex-end;
            gap: var(--spacing-sm);
            background: var(--bg-tertiary);
            border: 1px solid var(--border-primary);
            border-radius: var(--radius-xl);
            padding: var(--spacing-sm);
            backdrop-filter: blur(20px);
            transition: var(--transition-normal);
            box-shadow: var(--shadow-sm);
            position: relative;
        }

        .welcome-input-wrapper:focus-within {
            border-color: var(--accent-primary);
            box-shadow: var(--shadow-glow);
        }

        .welcome-input-wrapper:focus-within::after {
            content: '';
            position: absolute;
            inset: -2px;
            border-radius: var(--radius-xl);
            background: linear-gradient(135deg, var(--accent-primary), var(--accent-info));
            z-index: -1;
            animation: borderGlow 2s ease-in-out infinite;
        }

        @keyframes borderGlow {
            0%, 100% { opacity: 0.3; }
            50% { opacity: 0.8; }
        }

        #welcome-user-input {
            flex: 1;
            border: none;
            outline: none;
            background: transparent;
            color: var(--accent-primary);
            font-size: var(--font-size-base);
            font-family: var(--font-sans);
            resize: none;
            max-height: 120px;
            overflow-y: auto;
            padding: var(--spacing-sm) 0;
            line-height: 1.5;
            min-height: 20px;
            scrollbar-width: thin;
            scrollbar-color: var(--border-primary) transparent;
        }

        #welcome-user-input::-webkit-scrollbar {
            width: 4px;
        }

        #welcome-user-input::-webkit-scrollbar-thumb {
            background: var(--border-primary);
            border-radius: 2px;
        }

        #welcome-user-input::placeholder {
            color: var(--accent-muted);
            opacity: 0.7;
        }

        .welcome-input-wrapper .attach-btn,
        .welcome-input-wrapper #welcome-send-btn {
            display: flex;
            align-items: center;
            justify-content: center;
            width: 44px;
            height: 44px;
            border-radius: var(--radius-full);
            cursor: pointer;
            transition: var(--transition-fast);
            flex-shrink: 0;
            color: var(--accent-secondary);
            border: 1px solid transparent;
            position: relative;
            overflow: hidden;
        }

        .welcome-input-wrapper .attach-btn::before,
        .welcome-input-wrapper #welcome-send-btn::before {
            content: '';
            position: absolute;
            inset: 0;
            background: var(--bg-hover);
            opacity: 0;
            transition: var(--transition-fast);
        }

        .welcome-input-wrapper .attach-btn:hover,
        .welcome-input-wrapper #welcome-send-btn:hover:not(:disabled) {
            color: var(--accent-primary);
            border-color: var(--border-primary);
            transform: scale(1.05);
        }

        .welcome-input-wrapper .attach-btn:hover::before,
        .welcome-input-wrapper #welcome-send-btn:hover:not(:disabled)::before {
            opacity: 1;
        }

        .welcome-input-wrapper #welcome-send-btn {
            background: var(--accent-primary);
            color: var(--bg-primary);
            border-color: var(--accent-primary);
            box-shadow: var(--shadow-sm);
        }

        .welcome-input-wrapper #welcome-send-btn:hover:not(:disabled) {
            transform: scale(1.05);
            box-shadow: var(--shadow-glow);
        }

        .welcome-input-wrapper #welcome-send-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
            background: var(--accent-muted);
            border-color: var(--accent-muted);
            box-shadow: none;
        }

        @keyframes slideDown {
            from {
                opacity: 0;
                transform: translateY(-10px);
                max-height: 0;
            }
            to {
                opacity: 1;
                transform: translateY(0);
                max-height: 200px;
            }
        }

        .welcome-file-preview-preview {
            margin-bottom: var(--spacing-sm);
            display: flex;
            align-items: center;
            gap: var(--spacing-sm);
        }

        .welcome-preview-img {
            width: 48px;
            height: 48px;
            object-fit: cover;
            border-radius: var(--radius-md);
            border: 1px solid var(--border-secondary);
            box-shadow: var(--shadow-sm);
            transition: var(--transition-fast);
        }

        .welcome-preview-img:hover {
            transform: scale(1.05);
            box-shadow: var(--shadow-md);
        }

        .welcome-file-preview-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            width: 100%;
            font-weight: 500;
        }

        .welcome-remove-file-btn {
            background: none;
            border: none;
            color: var(--accent-secondary);
            font-size: var(--font-size-lg);
            cursor: pointer;
            padding: var(--spacing-xs);
            border-radius: var(--radius-full);
            transition: var(--transition-fast);
            width: 32px;
            height: 32px;
            display: flex;
            align-items: center;
            justify-content: center;
            border: 1px solid transparent;
        }

        .welcome-remove-file-btn:hover {
            background: var(--accent-error);
            color: var(--bg-primary);
            border-color: var(--accent-error);
            transform: scale(1.1);
            box-shadow: var(--shadow-sm);
        }

        .progress-bar {
            width: 100%;
            height: 4px;
            background: var(--border-secondary);
            border-radius: var(--radius-full);
            overflow: hidden;
            box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.1);
        }

        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--accent-info), var(--accent-success));
            width: 0%;
            transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            border-radius: var(--radius-full);
            position: relative;
        }

        .progress-fill::after {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            bottom: 0;
            right: 0;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
            animation: progressShine 2s ease-in-out infinite;
        }

        @keyframes progressShine {
            0% { transform: translateX(-100%); }
            100% { transform: translateX(100%); }
        }

        #welcome-progress-text {
            font-size: var(--font-size-xs);
            color: var(--accent-muted);
            font-family: var(--font-mono);
            align-self: flex-end;
            font-weight: 500;
        }
        /* === LOADING & ERROR STATES === */
        #app-loader,
        #access-denied,
        #limit-exceeded,
        #maintenance {
            position: fixed;
            inset: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            background: var(--bg-primary);
            z-index: 9999;
            backdrop-filter: blur(20px);
            touch-action: none;
        }

        .loader-container {
            display: flex;
            flex-direction: column;
            align-items: center;
            text-align: center;
            padding: var(--spacing-2xl);
            max-width: 400px;
            width: 90%;
            animation: fadeIn 0.3s ease-out;
            background: var(--bg-glass);
            border-radius: var(--radius-xl);
            box-shadow: var(--shadow-xl);
            border: 1px solid var(--border-primary);
        }

        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }

        .spinner {
            width: 56px;
            height: 56px;
            border: 4px solid var(--border-secondary);
            border-top: 4px solid var(--accent-primary);
            border-radius: var(--radius-full);
            animation: spin 1s linear infinite;
            margin-bottom: var(--spacing-lg);
            position: relative;
        }

        .spinner::after {
            content: '';
            position: absolute;
            top: -4px;
            left: -4px;
            right: -4px;
            bottom: -4px;
            border: 4px solid transparent;
            border-top: 4px solid var(--accent-info);
            border-radius: var(--radius-full);
            animation: spin 0.8s linear infinite reverse;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        .error-icon {
            width: 80px;
            height: 80px;
            margin-bottom: var(--spacing-lg);
            filter: drop-shadow(0 0 15px var(--accent-muted));
            animation: pulse 2s ease-in-out infinite;
        }

        @keyframes pulse {
            0%, 100% {
                opacity: 1;
                transform: scale(1);
            }
            50% {
                opacity: 0.7;
                transform: scale(1.05);
            }
        }

        .error-title {
            font-size: var(--font-size-2xl);
            font-weight: 600;
            margin-bottom: var(--spacing-sm);
            color: var(--accent-primary);
            line-height: 1.3;
            background: linear-gradient(135deg, var(--accent-primary), var(--accent-error));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .error-text {
            color: var(--accent-secondary);
            margin-bottom: var(--spacing-lg);
            max-width: 90%;
            line-height: 1.6;
            font-weight: 400;
        }

        .error-actions {
            display: flex;
            gap: var(--spacing-sm);
            flex-wrap: wrap;
            justify-content: center;
        }

        .error-actions button {
            padding: var(--spacing-sm) var(--spacing-lg);
            background: var(--bg-tertiary);
            border: 1px solid var(--border-primary);
            border-radius: var(--radius-lg);
            color: var(--accent-secondary);
            cursor: pointer;
            font-weight: 500;
            transition: var(--transition-fast);
            box-shadow: var(--shadow-sm);
        }

        .error-actions button:hover {
            background: var(--bg-hover);
            border-color: var(--accent-primary);
            color: var(--accent-primary);
            transform: translateY(-1px);
            box-shadow: var(--shadow-md);
        }

        .error-actions button.primary {
            background: var(--accent-primary);
            color: var(--bg-primary);
            border-color: var(--accent-primary);
        }

        .error-actions button.primary:hover {
            background: var(--accent-secondary);
            box-shadow: var(--shadow-glow);
        }
        /* === MAIN LAYOUT === */
        .app-container {
            display: flex;
            min-height: 100vh;
            background: var(--bg-primary);
            overflow: hidden;
            position: relative;
        }

        /* === NEURAL SIDEBAR === */
        .sidebar {
            width: 320px;
            min-width: 320px;
            max-width: 400px;
            background: var(--bg-secondary);
            border-right: 1px solid var(--border-primary);
            display: flex;
            flex-direction: column;
            transition: var(--transition-normal);
            backdrop-filter: blur(20px);
            box-shadow: var(--shadow-lg);
            position: relative;
            z-index: 200;
            overflow: hidden;
        }

        .sidebar::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 2px;
            background: linear-gradient(90deg, var(--accent-cyan), var(--accent-purple), var(--accent-green));
            animation: scanLine 2s linear infinite;
        }

        @keyframes scanLine {
            0% { transform: translateX(-100%); }
            100% { transform: translateX(100%); }
        }

        .sidebar.collapsed {
            width: 0;
            min-width: 0;
            overflow: hidden;
            border-right: none;
        }

        .sidebar-header {
            padding: var(--spacing-lg);
            border-bottom: 1px solid var(--border-secondary);
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-shrink: 0;
            background: var(--bg-glass);
            backdrop-filter: blur(10px);
            position: relative;
        }

        .sidebar-title {
            font-size: var(--font-size-lg);
            font-weight: 600;
            color: var(--accent-primary);
            display: flex;
            align-items: center;
            gap: var(--spacing-sm);
            margin: 0;
            font-family: var(--font-mono);
            text-shadow: 0 0 5px var(--accent-cyan);
        }

        .sidebar-title svg {
            color: var(--accent-cyan);
            filter: drop-shadow(0 0 3px var(--accent-cyan));
        }

        .new-dialog-btn {
            margin: var(--spacing-md);
            padding: var(--spacing-md);
            background: var(--bg-tertiary);
            border: 1px solid var(--border-primary);
            border-radius: var(--radius-lg);
            color: var(--accent-secondary);
            cursor: pointer;
            font-weight: 500;
            font-size: var(--font-size-sm);
            display: flex;
            align-items: center;
            justify-content: center;
            gap: var(--spacing-sm);
            transition: var(--transition-normal);
            box-shadow: var(--shadow-sm);
            position: relative;
            overflow: hidden;
        }

        .new-dialog-btn::before {
            content: '';
            position: absolute;
            inset: 0;
            background: linear-gradient(135deg, var(--accent-primary), var(--accent-info));
            opacity: 0;
            transition: var(--transition-fast);
        }

        .new-dialog-btn:hover {
            background: var(--bg-hover);
            border-color: var(--accent-primary);
            color: var(--accent-primary);
            transform: translateY(-1px);
            box-shadow: var(--shadow-md);
        }

        .new-dialog-btn:hover::before {
            opacity: 0.1;
        }

        .new-dialog-btn:active {
            transform: translateY(0);
        }

        .new-dialog-btn svg {
            transition: var(--transition-fast);
        }

        .new-dialog-btn:hover svg {
            transform: rotate(90deg);
        }

        .dialog-list {
            flex: 1;
            overflow-y: auto;
            -webkit-overflow-scrolling: touch;
            padding: var(--spacing-sm) var(--spacing-md);
            scrollbar-width: thin;
            scrollbar-color: var(--border-primary) transparent;
            touch-action: pan-y;
            position: relative;
        }

        .dialog-list::-webkit-scrollbar {
            width: 6px;
        }

        .dialog-list::-webkit-scrollbar-track {
            background: transparent;
        }

        .dialog-list::-webkit-scrollbar-thumb {
            background: var(--border-primary);
            border-radius: var(--radius-full);
            transition: var(--transition-fast);
        }

        .dialog-list::-webkit-scrollbar-thumb:hover {
            background: var(--accent-muted);
        }

        .dialog-list::-webkit-scrollbar-thumb:active {
            background: var(--accent-primary);
        }

        .dialog-item {
            padding: var(--spacing-md);
            margin-bottom: var(--spacing-sm);
            background: var(--bg-secondary);
            border: 1px solid var(--border-secondary);
            border-radius: var(--radius-lg);
            cursor: pointer;
            transition: var(--transition-normal);
            position: relative;
            overflow: hidden;
            font-family: var(--font-mono);
            font-size: var(--font-size-xs);
            box-shadow: var(--shadow-sm);
            transform: translateX(0);
        }

        .dialog-item::before {
            content: '';
            position: absolute;
            inset: 0;
            background: linear-gradient(135deg, var(--accent-cyan), var(--accent-purple));
            opacity: 0;
            transition: var(--transition-fast);
            z-index: -1;
        }

        .dialog-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: var(--spacing-xs);
        }

        .dialog-id {
            font-weight: 600;
            font-size: var(--font-size-sm);
            color: var(--accent-primary);
            font-family: var(--font-mono);
            text-shadow: 0 0 3px var(--accent-cyan);
        }

        .unread-badge {
            background: linear-gradient(135deg, var(--accent-warning), var(--accent-error));
            color: var(--bg-primary);
            border-radius: var(--radius-full);
            width: 22px;
            height: 22px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: var(--font-size-xs);
            font-weight: 600;
            box-shadow: var(--shadow-sm);
            animation: neuralPulse 2s ease-in-out infinite;
            position: relative;
        }

        .unread-badge::before {
            content: '';
            position: absolute;
            inset: -2px;
            border-radius: var(--radius-full);
            background: linear-gradient(45deg, var(--accent-warning), var(--accent-error));
            opacity: 0.5;
            animation: neuralPulse 2s ease-in-out infinite;
        }

        @keyframes neuralPulse {
            0%, 100% { transform: scale(1); opacity: 1; }
            50% { transform: scale(1.2); opacity: 0.7; }
        }

        .dialog-preview {
            font-size: var(--font-size-sm);
            color: var(--accent-secondary);
            margin-bottom: var(--spacing-xs);
            line-height: 1.4;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
            font-family: var(--font-sans);
        }

        .dialog-time {
            font-size: var(--font-size-xs);
            color: var(--accent-muted);
            text-align: right;
            font-weight: 500;
        }

        .dialog-item:hover {
            background: var(--bg-hover);
            border-color: var(--border-primary);
            transform: translateX(8px);
            box-shadow: var(--shadow-md);
        }

        .dialog-item:hover::before {
            opacity: 0.1;
        }

        .dialog-item.active {
            background: var(--bg-active);
            border-color: var(--accent-cyan);
            box-shadow: var(--shadow-glow);
            transform: translateX(8px);
        }

        .dialog-item.active::before {
            opacity: 0.2;
        }

        .dialog-item.needs-response {
            animation: neuralGlow 2s ease-in-out infinite;
            border-color: var(--accent-warning);
        }

        .dialog-item.needs-response::before {
            background: var(--accent-warning);
            animation: neuralGlow 2s ease-in-out infinite;
            opacity: 0.3;
        }

        @keyframes neuralGlow {
            0%, 100% {
                box-shadow: 0 0 0 0 rgba(255, 170, 0, 0.3);
            }
            50% {
                box-shadow: 0 0 0 12px rgba(255, 170, 0, 0);
            }
        }
        /* === MAIN CONTENT === */
        .main-content {
            flex: 1;
            display: flex;
            flex-direction: column;
            background: var(--bg-primary);
            position: relative;
        }

        /* === HOLOGRAPHIC HEADER === */
        .header {
            padding: var(--spacing-md) var(--spacing-lg);
            background: var(--bg-secondary);
            backdrop-filter: blur(20px);
            border-bottom: 1px solid var(--border-primary);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: var(--spacing-md);
            position: sticky;
            top: 0;
            z-index: 100;
            box-shadow: var(--shadow-sm);
            min-height: 64px;
            position: relative;
            overflow: hidden;
        }

        .header::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 2px;
            background: linear-gradient(90deg, transparent, var(--accent-cyan), transparent);
            animation: headerScan 3s linear infinite;
        }

        @keyframes headerScan {
            0% { left: -100%; }
            100% { left: 100%; }
        }

        .header-left {
            display: flex;
            align-items: center;
            gap: var(--spacing-md);
            flex: 1;
            min-width: 0;
        }

        .toggle-sidebar-btn {
            background: var(--bg-tertiary);
            border: 1px solid var(--border-secondary);
            color: var(--accent-secondary);
            width: 44px;
            height: 44px;
            border-radius: var(--radius-lg);
            cursor: pointer;
            transition: var(--transition-fast);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: var(--font-size-lg);
            box-shadow: var(--shadow-sm);
            position: relative;
            overflow: hidden;
        }

        .toggle-sidebar-btn::before {
            content: '';
            position: absolute;
            inset: 0;
            background: var(--bg-hover);
            opacity: 0;
            transition: var(--transition-fast);
        }

        .toggle-sidebar-btn:hover {
            background: var(--bg-hover);
            color: var(--accent-cyan);
            border-color: var(--border-primary);
            transform: scale(1.05);
            box-shadow: var(--shadow-md);
        }

        .toggle-sidebar-btn:hover::before {
            opacity: 1;
        }

        .toggle-sidebar-btn:active {
            transform: scale(0.95);
        }

        #back-to-own {
            background: none;
            border: none;
            color: var(--accent-secondary);
            font-size: var(--font-size-xl);
            cursor: pointer;
            padding: var(--spacing-xs);
            border-radius: var(--radius-md);
            transition: var(--transition-fast);
            display: flex;
            align-items: center;
            justify-content: center;
            position: relative;
        }

        #back-to-own::before {
            content: '';
            position: absolute;
            inset: 0;
            background: var(--bg-hover);
            opacity: 0;
            border-radius: var(--radius-md);
            transition: var(--transition-fast);
        }

        #back-to-own:hover {
            color: var(--accent-cyan);
            transform: scale(1.1);
            text-shadow: 0 0 5px var(--accent-cyan);
        }

        #back-to-own:hover::before {
            opacity: 1;
        }

        #back-to-own:active {
            transform: scale(0.95);
        }

        .header-title {
            font-size: var(--font-size-xl);
            font-weight: 600;
            color: var(--accent-primary);
            margin: 0;
            flex: 1;
            min-width: 0;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            font-family: var(--font-mono);
            text-shadow: 0 0 10px var(--accent-cyan), 0 0 20px var(--accent-cyan);
            animation: titleGlitch 4s ease-in-out infinite;
            position: relative;
        }

        @keyframes titleGlitch {
            0%, 100% { text-shadow: 0 0 10px var(--accent-cyan), 0 0 20px var(--accent-cyan); }
            25% { text-shadow: 2px 0 10px var(--accent-purple), 0 0 20px var(--accent-cyan); }
            50% { text-shadow: -2px 0 10px var(--accent-green), 0 0 20px var(--accent-cyan); }
            75% { text-shadow: 0 2px 10px var(--accent-purple), 0 0 20px var(--accent-cyan); }
        }

        .model-selector {
            display: flex;
            gap: var(--spacing-xs);
            background: var(--bg-tertiary);
            padding: var(--spacing-xs);
            border-radius: var(--radius-lg);
            border: 1px solid var(--border-secondary);
            box-shadow: var(--shadow-sm);
            backdrop-filter: blur(10px);
        }

        .model-btn {
            padding: var(--spacing-xs) var(--spacing-sm);
            border: none;
            background: transparent;
            color: var(--accent-secondary);
            border-radius: var(--radius-md);
            font-size: var(--font-size-xs);
            font-weight: 500;
            cursor: pointer;
            transition: var(--transition-fast);
            white-space: nowrap;
            position: relative;
            overflow: hidden;
        }

        .model-btn::before {
            content: '';
            position: absolute;
            inset: 0;
            background: var(--bg-hover);
            opacity: 0;
            transition: var(--transition-fast);
        }

        .model-btn:hover {
            color: var(--accent-primary);
        }

        .model-btn:hover::before {
            opacity: 1;
        }

        .model-btn.active {
            color: var(--accent-primary);
            background: var(--bg-active);
            font-weight: 600;
            box-shadow: var(--shadow-sm);
        }

        .model-btn.active::after {
            content: '';
            position: absolute;
            bottom: 2px;
            left: 50%;
            transform: translateX(-50%);
            width: 20px;
            height: 2px;
            background: linear-gradient(90deg, var(--accent-primary), var(--accent-info));
            border-radius: var(--radius-full);
            animation: activeIndicator 2s ease-in-out infinite;
        }

        @keyframes activeIndicator {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }

        .user-avatar {
            width: 40px;
            height: 40px;
            border-radius: var(--radius-full);
            border: 2px solid var(--border-primary);
            object-fit: cover;
            transition: var(--transition-normal);
            box-shadow: var(--shadow-sm);
            cursor: pointer;
        }

        .user-avatar:hover {
            border-color: var(--accent-primary);
            box-shadow: var(--shadow-glow);
            transform: scale(1.05);
        }

        .user-avatar:active {
            transform: scale(0.95);
        }

        .admin-btn {
            background: var(--bg-tertiary);
            border: 1px solid var(--border-primary);
            color: var(--accent-secondary);
            padding: var(--spacing-sm) var(--spacing-md);
            border-radius: var(--radius-lg);
            cursor: pointer;
            transition: var(--transition-fast);
            display: flex;
            align-items: center;
            justify-content: center;
            gap: var(--spacing-sm);
            font-size: var(--font-size-sm);
            font-weight: 500;
            box-shadow: var(--shadow-sm);
            position: relative;
            overflow: hidden;
        }

        .admin-btn::before {
            content: '';
            position: absolute;
            inset: 0;
            background: linear-gradient(135deg, var(--accent-warning), var(--accent-error));
            opacity: 0;
            transition: var(--transition-fast);
        }

        .admin-btn:hover {
            background: var(--bg-hover);
            color: var(--accent-primary);
            border-color: var(--accent-primary);
            transform: translateY(-1px);
            box-shadow: var(--shadow-md);
        }

        .admin-btn:hover::before {
            opacity: 0.1;
        }

        .admin-btn:active {
            transform: translateY(0);
        }
        /* === NEURAL CHAT CONTAINER === */
        .chat-container {
            flex: 1;
            overflow-y: auto;
            -webkit-overflow-scrolling: touch;
            padding: var(--spacing-lg);
            display: flex;
            flex-direction: column;
            gap: