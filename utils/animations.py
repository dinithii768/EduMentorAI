"""
EduMentor AI - Complete CSS Animations & Styling
Premium UI/UX with Advanced Animations
Developer: Sharadha Pathirana
"""


def get_main_css() -> str:
    """Return complete premium CSS styles."""
    return """
<style>
/* ============================================
   FONTS IMPORT
   ============================================ */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

* {
    font-family: 'Inter', sans-serif;
    -webkit-font-smoothing: antialiased;
}

/* Hide Streamlit defaults */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
.stDeployButton {display: none;}
div[data-testid="stToolbar"] {display: none;}

/* ============================================
   ANIMATED BACKGROUND
   ============================================ */
.stApp {
    background: linear-gradient(135deg, #0a0a1a 0%, #111128 30%, #1a1a2e 60%, #0d0d21 100%);
    min-height: 100vh;
    position: relative;
}

.stApp::before {
    content: '';
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background:
        radial-gradient(ellipse at 15% 20%, rgba(102, 126, 234, 0.06) 0%, transparent 50%),
        radial-gradient(ellipse at 85% 80%, rgba(118, 75, 162, 0.06) 0%, transparent 50%),
        radial-gradient(ellipse at 50% 50%, rgba(240, 147, 251, 0.03) 0%, transparent 60%);
    pointer-events: none;
    z-index: 0;
    animation: backgroundPulse 15s ease-in-out infinite alternate;
}

@keyframes backgroundPulse {
    0% { opacity: 0.7; }
    100% { opacity: 1; }
}

/* ============================================
   ALL KEYFRAME ANIMATIONS
   ============================================ */
@keyframes fadeInDown {
    from { opacity: 0; transform: translateY(-40px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(40px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}

@keyframes slideInLeft {
    from { opacity: 0; transform: translateX(-40px); }
    to { opacity: 1; transform: translateX(0); }
}

@keyframes slideInRight {
    from { opacity: 0; transform: translateX(40px); }
    to { opacity: 1; transform: translateX(0); }
}

@keyframes scaleIn {
    from { opacity: 0; transform: scale(0.8); }
    to { opacity: 1; transform: scale(1); }
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

@keyframes glow {
    0%, 100% { box-shadow: 0 0 5px rgba(102, 126, 234, 0.3); }
    50% { box-shadow: 0 0 25px rgba(102, 126, 234, 0.8), 0 0 50px rgba(102, 126, 234, 0.3); }
}

@keyframes float {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-12px); }
}

@keyframes floatSlow {
    0%, 100% { transform: translateY(0px) rotate(0deg); }
    50% { transform: translateY(-8px) rotate(2deg); }
}

@keyframes rotate {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}

@keyframes shimmer {
    0% { background-position: -1000px 0; }
    100% { background-position: 1000px 0; }
}

@keyframes borderGlow {
    0%, 100% { border-color: rgba(102, 126, 234, 0.2); }
    50% { border-color: rgba(102, 126, 234, 0.6); }
}

@keyframes textGradient {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes typing-bounce {
    0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
    40% { transform: scale(1); opacity: 1; }
}

@keyframes ripple {
    0% { transform: scale(0.8); opacity: 1; }
    100% { transform: scale(2.5); opacity: 0; }
}

@keyframes sparkle {
    0%, 100% { opacity: 0; transform: scale(0); }
    50% { opacity: 1; transform: scale(1); }
}

@keyframes slideDown {
    from { max-height: 0; opacity: 0; }
    to { max-height: 500px; opacity: 1; }
}

@keyframes marquee {
    0% { transform: translateX(0); }
    100% { transform: translateX(-50%); }
}

/* ============================================
   ANIMATED HERO HEADER
   ============================================ */
.hero-header {
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.12) 0%, rgba(118, 75, 162, 0.12) 50%, rgba(240, 147, 251, 0.08) 100%);
    border: 1px solid rgba(102, 126, 234, 0.25);
    border-radius: 24px;
    padding: 2.5rem 2rem;
    text-align: center;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
    animation: fadeInDown 0.8s ease-out;
    backdrop-filter: blur(20px);
}

.hero-header::before {
    content: '';
    position: absolute;
    top: -60%;
    left: -60%;
    width: 220%;
    height: 220%;
    background: conic-gradient(from 0deg, transparent 0%, rgba(102, 126, 234, 0.03) 25%, transparent 50%, rgba(240, 147, 251, 0.03) 75%, transparent 100%);
    animation: rotate 25s linear infinite;
}

.hero-header::after {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 60%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.03), transparent);
    animation: shimmer 8s infinite;
}

.hero-particles {
    position: absolute;
    width: 100%;
    height: 100%;
    top: 0;
    left: 0;
    overflow: hidden;
    pointer-events: none;
}

.hero-particle {
    position: absolute;
    border-radius: 50%;
    animation: float 6s ease-in-out infinite;
}

.hero-particle:nth-child(1) {
    width: 6px; height: 6px;
    background: rgba(102, 126, 234, 0.3);
    top: 20%; left: 10%;
    animation-delay: 0s;
    animation-duration: 7s;
}

.hero-particle:nth-child(2) {
    width: 4px; height: 4px;
    background: rgba(240, 147, 251, 0.3);
    top: 60%; left: 80%;
    animation-delay: 1s;
    animation-duration: 5s;
}

.hero-particle:nth-child(3) {
    width: 8px; height: 8px;
    background: rgba(0, 212, 170, 0.2);
    top: 30%; left: 70%;
    animation-delay: 2s;
    animation-duration: 8s;
}

.hero-particle:nth-child(4) {
    width: 5px; height: 5px;
    background: rgba(255, 215, 0, 0.2);
    top: 70%; left: 20%;
    animation-delay: 3s;
    animation-duration: 6s;
}

.hero-icon {
    font-size: 3.5rem;
    display: block;
    animation: float 4s ease-in-out infinite;
    position: relative;
    z-index: 1;
    filter: drop-shadow(0 0 20px rgba(102, 126, 234, 0.3));
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 30%, #f093fb 60%, #667eea 100%);
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: textGradient 6s ease infinite;
    margin: 0.5rem 0;
    position: relative;
    z-index: 1;
    letter-spacing: -0.02em;
}

.hero-subtitle {
    color: rgba(255, 255, 255, 0.65);
    font-size: 1.05rem;
    margin-top: 0.4rem;
    animation: fadeInUp 1s ease-out 0.3s both;
    position: relative;
    z-index: 1;
    font-weight: 400;
    letter-spacing: 0.02em;
}

.hero-badges {
    display: flex;
    justify-content: center;
    gap: 0.6rem;
    margin-top: 1rem;
    flex-wrap: wrap;
    position: relative;
    z-index: 1;
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.2), rgba(118, 75, 162, 0.2));
    border: 1px solid rgba(102, 126, 234, 0.3);
    color: rgba(255, 255, 255, 0.85);
    padding: 0.35rem 0.85rem;
    border-radius: 24px;
    font-size: 0.72rem;
    font-weight: 600;
    animation: scaleIn 0.5s ease-out both;
    transition: all 0.3s ease;
    letter-spacing: 0.03em;
}

.hero-badge:nth-child(1) { animation-delay: 0.5s; }
.hero-badge:nth-child(2) { animation-delay: 0.65s; }
.hero-badge:nth-child(3) { animation-delay: 0.8s; }
.hero-badge:nth-child(4) { animation-delay: 0.95s; }

.hero-badge:hover {
    transform: translateY(-2px) scale(1.05);
    border-color: rgba(102, 126, 234, 0.7);
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.25);
}

/* ============================================
   NAVIGATION TABS
   ============================================ */
.nav-tabs {
    display: flex;
    gap: 0.5rem;
    padding: 0.5rem;
    background: rgba(26, 26, 46, 0.6);
    border: 1px solid rgba(255, 255, 255, 0.06);
    border-radius: 16px;
    margin-bottom: 1.5rem;
    animation: fadeInUp 0.6s ease-out 0.2s both;
    backdrop-filter: blur(10px);
}

.nav-tab {
    flex: 1;
    text-align: center;
    padding: 0.7rem 0.5rem;
    border-radius: 12px;
    cursor: pointer;
    font-size: 0.82rem;
    font-weight: 600;
    color: rgba(255, 255, 255, 0.5);
    transition: all 0.3s ease;
    position: relative;
}

.nav-tab:hover {
    color: rgba(255, 255, 255, 0.8);
    background: rgba(102, 126, 234, 0.1);
}

.nav-tab.active {
    color: white;
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.25), rgba(118, 75, 162, 0.2));
    border: 1px solid rgba(102, 126, 234, 0.4);
    box-shadow: 0 2px 10px rgba(102, 126, 234, 0.15);
}

/* ============================================
   STAT CARDS - PREMIUM
   ============================================ */
.stat-card {
    background: linear-gradient(135deg, rgba(26, 26, 46, 0.9), rgba(22, 22, 40, 0.95));
    border: 1px solid rgba(102, 126, 234, 0.15);
    border-radius: 18px;
    padding: 1.3rem 1rem;
    text-align: center;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    animation: fadeInUp 0.6s ease-out;
    cursor: default;
    position: relative;
    overflow: hidden;
    backdrop-filter: blur(10px);
}

.stat-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(102, 126, 234, 0.05), transparent);
    transition: left 0.6s ease;
}

.stat-card:hover::before {
    left: 100%;
}

.stat-card:hover {
    border-color: rgba(102, 126, 234, 0.5);
    transform: translateY(-6px) scale(1.02);
    box-shadow: 0 12px 35px rgba(102, 126, 234, 0.2), 0 0 0 1px rgba(102, 126, 234, 0.15);
}

.stat-card:nth-child(1) { animation-delay: 0.1s; }
.stat-card:nth-child(2) { animation-delay: 0.2s; }
.stat-card:nth-child(3) { animation-delay: 0.3s; }
.stat-card:nth-child(4) { animation-delay: 0.4s; }

.stat-icon {
    font-size: 2.2rem;
    margin-bottom: 0.5rem;
    animation: floatSlow 4s ease-in-out infinite;
    display: block;
}

.stat-number {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #667eea, #f093fb);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.2;
}

.stat-label {
    color: rgba(255, 255, 255, 0.5);
    font-size: 0.75rem;
    margin-top: 0.3rem;
    font-weight: 500;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

/* ============================================
   CHAT MESSAGES - PREMIUM
   ============================================ */
.message-user {
    background: linear-gradient(135deg, rgba(102, 126, 234, 0.15), rgba(118, 75, 162, 0.15));
    border: 1px solid rgba(102, 126, 234, 0.3);
    border-radius: 20px 20px 4px 20px;
    padding: 1.1rem 1.3rem;
    margin-left: 12%;
    margin-bottom: 1rem;
    animation: slideInRight 0.4s ease-out;
    position: relative;
    backdrop-filter: blur(10px);
    transition: all 0.3s ease;
}

.message-user:hover {
    border-color: rgba(102, 126, 234, 0.5);
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.1);
}

.message-assistant {
    background: linear-gradient(135deg, rgba(26, 26, 46, 0.85), rgba(22, 22, 40, 0.9));
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px 20px 20px 4px;
    padding: 1.1rem 1.3rem;
    margin-right: 5%;
    margin-bottom: 1rem;
    animation: slideInLeft 0.4s ease-out;
    position: relative;
    backdrop-filter: blur(10px);
    transition: all 0.3s ease;
}

.message-assistant:hover {
    border-color: rgba(240, 147, 251, 0.3);
    box-shadow: 0 4px 15px rgba(240, 147, 251, 0.08);
}

.message-avatar {
    position: absolute;
    top: -14px;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.9rem;
    border: 2px solid;
    animation: scaleIn 0.3s ease-out;
}

.message-avatar.user {
    right: 12px;
    background: linear-gradient(135deg, #667eea, #764ba2);
    border-color: rgba(102, 126, 234, 0.5);
}

.message-avatar.assistant {
    left: 12px;
    background: linear-gradient(135deg, #1a1a2e, #0d0d21);
    border-color: rgba(240, 147, 251, 0.5);
}

.message-role {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin-bottom: 0.5rem;
}

.message-role.user { color: #667eea; }
.message-role.assistant { color: #f093fb; }

.message-content {
    color: rgba(255, 255, 255, 0.9);
    line-height: 1.7;
    font-size: 0.92rem;
}

.message-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 0.6rem;
    padding-top: 0.5rem;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
}

.message-time {
    color: rgba(255, 255, 255, 0.25);
    font-size: 0.68rem;
    font-family: 'JetBrains Mono', monospace;
}

.message-agent-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.25rem;
    background: rgba(102, 126, 234, 0.1);
    border: 1px solid rgba(102, 126, 234, 0.2);
    border-radius: 6px;
    padding: 0.15rem 0.5rem;
    font-size: 0.6rem;
    color: rgba(255, 255, 255, 0.5);
    font-family: 'JetBrains Mono', monospace;
}

/* ============================================
   TYPING INDICATOR
   ============================================ */
.typing-container {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    padding: 1rem 1.3rem;
    background: rgba(26, 26, 46, 0.8);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 20px 20px 20px 4px;
    margin-right: 50%;
    animation: slideInLeft 0.3s ease-out;
    width: fit-content;
    backdrop-filter: blur(10px);
}

.typing-dots {
    display: flex;
    gap: 4px;
}

.typing-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #667eea;
    animation: typing-bounce 1.4s infinite ease-in-out;
}

.typing-dot:nth-child(1) { animation-delay: -0.32s; }
.typing-dot:nth-child(2) { animation-delay: -0.16s; }
.typing-dot:nth-child(3) { animation-delay: 0s; }

.typing-text {
    color: rgba(255, 255, 255, 0.45);
    font-size: 0.78rem;
    font-style: italic;
}

/* ============================================
   TOPIC CARDS - PREMIUM
   ============================================ */
.topics-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1rem;
    margin: 1.5rem 0;
}

.topic-card {
    background: linear-gradient(145deg, rgba(26, 26, 46, 0.8), rgba(22, 22, 40, 0.9));
    border: 1px solid rgba(102, 126, 234, 0.12);
    border-radius: 16px;
    padding: 1.2rem 1rem;
    cursor: pointer;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    animation: fadeInUp 0.5s ease-out both;
    text-align: center;
    position: relative;
    overflow: hidden;
}

.topic-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 3px;
    background: linear-gradient(90deg, #667eea, #764ba2, #f093fb);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.topic-card:hover::before {
    opacity: 1;
}

.topic-card:hover {
    border-color: rgba(102, 126, 234, 0.5);
    transform: translateY(-5px) scale(1.03);
    box-shadow: 0 10px 30px rgba(102, 126, 234, 0.2);
    background: linear-gradient(145deg, rgba(102, 126, 234, 0.1), rgba(118, 75, 162, 0.1));
}

.topic-card:nth-child(1) { animation-delay: 0.1s; }
.topic-card:nth-child(2) { animation-delay: 0.15s; }
.topic-card:nth-child(3) { animation-delay: 0.2s; }
.topic-card:nth-child(4) { animation-delay: 0.25s; }
.topic-card:nth-child(5) { animation-delay: 0.3s; }
.topic-card:nth-child(6) { animation-delay: 0.35s; }

.topic-emoji {
    font-size: 2.2rem;
    margin-bottom: 0.5rem;
    display: block;
    animation: floatSlow 5s ease-in-out infinite;
    filter: drop-shadow(0 4px 8px rgba(0,0,0,0.3));
}

.topic-title {
    color: white;
    font-weight: 700;
    font-size: 0.9rem;
    margin-bottom: 0.3rem;
    letter-spacing: 0.01em;
}

.topic-desc {
    color: rgba(255, 255, 255, 0.45);
    font-size: 0.72rem;
    line-height: 1.4;
}

/* ============================================
   FAQ SECTION
   ============================================ */
.faq-section {
    margin: 2rem 0;
    animation: fadeInUp 0.8s ease-out;
}

.faq-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.4rem;
    font-weight: 700;
    color: white;
    text-align: center;
    margin-bottom: 1.2rem;
}

.faq-title span {
    background: linear-gradient(135deg, #667eea, #f093fb);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.faq-item {
    background: rgba(26, 26, 46, 0.6);
    border: 1px solid rgba(102, 126, 234, 0.12);
    border-radius: 14px;
    margin-bottom: 0.75rem;
    overflow: hidden;
    transition: all 0.3s ease;
    animation: fadeInUp 0.5s ease-out both;
}

.faq-item:hover {
    border-color: rgba(102, 126, 234, 0.35);
    box-shadow: 0 4px 15px rgba(102, 126, 234, 0.08);
}

.faq-item:nth-child(1) { animation-delay: 0.1s; }
.faq-item:nth-child(2) { animation-delay: 0.2s; }
.faq-item:nth-child(3) { animation-delay: 0.3s; }
.faq-item:nth-child(4) { animation-delay: 0.4s; }
.faq-item:nth-child(5) { animation-delay: 0.5s; }

.faq-question {
    padding: 1rem 1.2rem;
    color: rgba(255, 255, 255, 0.85);
    font-weight: 600;
    font-size: 0.88rem;
    display: flex;
    align-items: center;
    gap: 0.6rem;
    cursor: pointer;
}

.faq-question-icon {
    color: #667eea;
    font-size: 1.1rem;
    flex-shrink: 0;
}

.faq-answer {
    padding: 0 1.2rem 1rem;
    color: rgba(255, 255, 255, 0.55);
    font-size: 0.82rem;
    line-height: 1.7;
    border-top: 1px solid rgba(255, 255, 255, 0.05);
    padding-top: 0.8rem;
}

/* ============================================
   FEATURES SECTION
   ============================================ */
.features-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 1rem;
    margin: 1.5rem 0;
}

.feature-card {
    background: linear-gradient(145deg, rgba(26, 26, 46, 0.7), rgba(22, 22, 40, 0.85));
    border: 1px solid rgba(102, 126, 234, 0.1);
    border-radius: 16px;
    padding: 1.3rem;
    transition: all 0.4s ease;
    animation: fadeInUp 0.5s ease-out both;
    position: relative;
    overflow: hidden;
}

.feature-card::after {
    content: '';
    position: absolute;
    top: 0;
    right: 0;
    width: 60px;
    height: 60px;
    background: radial-gradient(circle, rgba(102, 126, 234, 0.08), transparent);
    border-radius: 50%;
}

.feature-card:hover {
    border-color: rgba(102, 126, 234, 0.35);
    transform: translateY(-3px);
    box-shadow: 0 8px 25px rgba(102, 126, 234, 0.12);
}

.feature-card:nth-child(1) { animation-delay: 0.1s; }
.feature-card:nth-child(2) { animation-delay: 0.2s; }
.feature-card:nth-child(3) { animation-delay: 0.3s; }
.feature-card:nth-child(4) { animation-delay: 0.4s; }

.feature-icon {
    font-size: 1.8rem;
    margin-bottom: 0.6rem;
    display: block;
}

.feature-title {
    color: white;
    font-weight: 700;
    font-size: 0.92rem;
    margin-bottom: 0.3rem;
}

.feature-desc {
    color: rgba(255, 255, 255, 0.45);
    font-size: 0.78rem;
    line-height: 1.5;
}

/* ============================================
   WELCOME SCREEN
   ============================================ */
.welcome-container {
    text-align: center;
    padding: 2rem 1rem;
    animation: fadeIn 0.8s ease-out;
}

.welcome-emoji {
    font-size: 4.5rem;
    animation: float 3s ease-in-out infinite;
    display: block;
    margin-bottom: 1rem;
    filter: drop-shadow(0 0 25px rgba(102, 126, 234, 0.3));
}

.welcome-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    color: white;
    margin-bottom: 0.5rem;
}

.welcome-subtitle {
    color: rgba(255, 255, 255, 0.55);
    font-size: 0.95rem;
    max-width: 550px;
    margin: 0 auto 2rem;
    line-height: 1.7;
}

/* ============================================
   SIDEBAR - PREMIUM
   ============================================ */
.sidebar-header {
    background: linear-gradient(145deg, rgba(102, 126, 234, 0.15), rgba(118, 75, 162, 0.15));
    border: 1px solid rgba(102, 126, 234, 0.25);
    border-radius: 16px;
    padding: 1.2rem;
    text-align: center;
    margin-bottom: 1.2rem;
    animation: fadeIn 0.8s ease-out;
    position: relative;
    overflow: hidden;
}

.sidebar-header::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 200%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.02), transparent);
    animation: shimmer 5s infinite;
}

.sidebar-logo {
    font-size: 2.8rem;
    animation: float 4s ease-in-out infinite;
    display: block;
    margin-bottom: 0.5rem;
    filter: drop-shadow(0 0 15px rgba(102, 126, 234, 0.3));
}

.sidebar-title {
    color: white;
    font-weight: 800;
    font-size: 1.15rem;
    font-family: 'Space Grotesk', sans-serif;
}

.sidebar-version {
    color: rgba(255,255,255,0.35);
    font-size: 0.68rem;
    font-family: 'JetBrains Mono', monospace;
}

.model-badge {
    display: flex;
    align-items: center;
    gap: 0.4rem;
    background: rgba(102, 126, 234, 0.08);
    border: 1px solid rgba(102, 126, 234, 0.15);
    border-radius: 10px;
    padding: 0.5rem 0.7rem;
    font-size: 0.75rem;
    color: rgba(255, 255, 255, 0.8);
    margin: 0.3rem 0;
    transition: all 0.3s ease;
}

.model-badge:hover {
    border-color: rgba(102, 126, 234, 0.45);
    background: rgba(102, 126, 234, 0.15);
    transform: translateX(3px);
}

/* Agent Status */
.agent-status {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.45rem 0.7rem;
    border-radius: 10px;
    margin: 0.25rem 0;
    font-size: 0.78rem;
    animation: slideInLeft 0.4s ease-out;
    transition: all 0.3s ease;
}

.agent-status.active {
    background: rgba(0, 212, 170, 0.1);
    border: 1px solid rgba(0, 212, 170, 0.3);
    color: #00d4aa;
}

.agent-status.idle {
    background: rgba(102, 126, 234, 0.05);
    border: 1px solid rgba(102, 126, 234, 0.1);
    color: rgba(255, 255, 255, 0.45);
}

.status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex-shrink: 0;
}

.status-dot.active {
    background: #00d4aa;
    animation: pulse 1.5s infinite;
    box-shadow: 0 0 8px rgba(0, 212, 170, 0.5);
}

.status-dot.idle {
    background: rgba(255, 255, 255, 0.2);
}

/* ============================================
   FOOTER - DEVELOPER INFO
   ============================================ */
.app-footer {
    background: linear-gradient(135deg, rgba(26, 26, 46, 0.9), rgba(22, 22, 40, 0.95));
    border: 1px solid rgba(102, 126, 234, 0.12);
    border-radius: 20px;
    padding: 2rem;
    margin-top: 2rem;
    text-align: center;
    animation: fadeInUp 0.8s ease-out;
    position: relative;
    overflow: hidden;
}

.app-footer::before {
    content: '';
    position: absolute;
    bottom: 0;
    left: 0;
    width: 100%;
    height: 3px;
    background: linear-gradient(90deg, #667eea, #764ba2, #f093fb, #667eea);
    background-size: 300% 100%;
    animation: textGradient 4s ease infinite;
}

.footer-dev-name {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.3rem;
    font-weight: 700;
    background: linear-gradient(135deg, #667eea, #f093fb);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0.5rem 0;
}

.footer-dev-title {
    color: rgba(255, 255, 255, 0.5);
    font-size: 0.82rem;
    margin-bottom: 0.8rem;
}

.footer-links {
    display: flex;
    justify-content: center;
    gap: 1rem;
    margin: 1rem 0;
    flex-wrap: wrap;
}

.footer-link {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    color: rgba(255, 255, 255, 0.5);
    font-size: 0.75rem;
    padding: 0.35rem 0.75rem;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 8px;
    text-decoration: none;
    transition: all 0.3s ease;
}

.footer-link:hover {
    color: white;
    border-color: rgba(102, 126, 234, 0.5);
    background: rgba(102, 126, 234, 0.1);
}

.footer-tech {
    display: flex;
    justify-content: center;
    gap: 0.6rem;
    margin-top: 1rem;
    flex-wrap: wrap;
}

.footer-tech-tag {
    background: rgba(102, 126, 234, 0.08);
    border: 1px solid rgba(102, 126, 234, 0.15);
    border-radius: 6px;
    padding: 0.2rem 0.55rem;
    font-size: 0.65rem;
    color: rgba(255, 255, 255, 0.4);
    font-family: 'JetBrains Mono', monospace;
}

.footer-copyright {
    color: rgba(255, 255, 255, 0.2);
    font-size: 0.68rem;
    margin-top: 1rem;
}

/* ============================================
   INPUT & BUTTONS
   ============================================ */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: rgba(26, 26, 46, 0.95) !important;
    border: 1px solid rgba(102, 126, 234, 0.25) !important;
    border-radius: 14px !important;
    color: white !important;
    font-size: 0.92rem !important;
    transition: all 0.3s ease !important;
    padding: 0.7rem 1rem !important;
}

.stTextInput > div > div > input:focus {
    border-color: rgba(102, 126, 234, 0.7) !important;
    box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.15) !important;
}

.stButton > button {
    background: linear-gradient(135deg, #667eea, #764ba2) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    font-size: 0.88rem !important;
    transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
    letter-spacing: 0.03em !important;
    padding: 0.55rem 1.2rem !important;
}

.stButton > button:hover {
    transform: translateY(-3px) scale(1.02) !important;
    box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4) !important;
}

.stButton > button:active {
    transform: translateY(-1px) scale(1.01) !important;
}

/* ============================================
   AGENT FLOW
   ============================================ */
.flow-container {
    background: rgba(26, 26, 46, 0.7);
    border: 1px solid rgba(102, 126, 234, 0.15);
    border-radius: 14px;
    padding: 1rem;
    animation: fadeIn 0.5s ease-out;
    backdrop-filter: blur(10px);
}

.flow-step {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.45rem 0;
    color: rgba(255, 255, 255, 0.7);
    font-size: 0.78rem;
    animation: slideInLeft 0.3s ease-out both;
    border-bottom: 1px solid rgba(255, 255, 255, 0.03);
}

.flow-step:last-child { border-bottom: none; }

.flow-arrow {
    color: rgba(102, 126, 234, 0.6);
    font-size: 0.85rem;
    animation: pulse 2s infinite;
}

/* ============================================
   SUCCESS / INFO BANNERS
   ============================================ */
.success-banner {
    background: linear-gradient(135deg, rgba(0, 212, 170, 0.12), rgba(0, 180, 140, 0.08));
    border: 1px solid rgba(0, 212, 170, 0.35);
    border-radius: 12px;
    padding: 0.65rem 1rem;
    color: #00d4aa;
    font-size: 0.82rem;
    animation: fadeInUp 0.4s ease-out;
    display: flex;
    align-items: center;
    gap: 0.4rem;
    font-weight: 500;
}

.info-banner {
    background: rgba(102, 126, 234, 0.08);
    border: 1px solid rgba(102, 126, 234, 0.25);
    border-radius: 12px;
    padding: 0.65rem 1rem;
    color: rgba(255, 255, 255, 0.75);
    font-size: 0.82rem;
    animation: fadeIn 0.5s ease-out;
}

/* ============================================
   GRADIENT DIVIDER
   ============================================ */
.gradient-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(102, 126, 234, 0.4), rgba(240, 147, 251, 0.2), transparent);
    margin: 1.2rem 0;
    border: none;
}

/* ============================================
   SCROLLBAR
   ============================================ */
::-webkit-scrollbar {
    width: 5px;
    height: 5px;
}

::-webkit-scrollbar-track {
    background: rgba(26, 26, 46, 0.3);
}

::-webkit-scrollbar-thumb {
    background: rgba(102, 126, 234, 0.3);
    border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
    background: rgba(102, 126, 234, 0.6);
}

/* ============================================
   RESPONSIVE
   ============================================ */
@media (max-width: 768px) {
    .hero-title { font-size: 2rem; }
    .topics-grid { grid-template-columns: repeat(2, 1fr); }
    .features-grid { grid-template-columns: 1fr; }
    .message-user { margin-left: 5%; }
    .stat-number { font-size: 1.5rem; }
    .footer-links { flex-direction: column; align-items: center; }
}

@media (max-width: 480px) {
    .hero-title { font-size: 1.6rem; }
    .topics-grid { grid-template-columns: 1fr; }
    .hero-badges { flex-direction: column; align-items: center; }
}
</style>
"""