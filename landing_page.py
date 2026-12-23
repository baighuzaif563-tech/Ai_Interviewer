import streamlit as st

from app_theme import render_app_styles


def render_landing_page():
    render_app_styles()
    markup = """
        <style>
        .landing, .landing * { box-sizing: border-box; }
        .landing {
            color: var(--landing-text);
            font-family: 'DM Sans', sans-serif;
            overflow: hidden;
        }
        .landing a { color: inherit; text-decoration: none; }
        .landing-nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            min-height: 64px;
            border-bottom: 1px solid var(--landing-line);
        }
        .landing-brand {
            display: inline-flex;
            align-items: center;
            gap: 11px;
            color: #f7f8ff;
            font: 700 16px 'Manrope', sans-serif;
            letter-spacing: -.035em;
        }
        .brand-mark {
            display: grid;
            width: 34px;
            height: 34px;
            place-items: center;
            border: 1px solid rgba(168, 157, 255, .36);
            border-radius: 11px;
            background: linear-gradient(145deg, rgba(125, 111, 255, .28), rgba(91, 109, 255, .09));
            box-shadow: 0 0 24px rgba(123, 107, 255, .16);
        }
        .brand-mark svg { width: 19px; height: 19px; }
        .nav-links { display: flex; align-items: center; gap: 31px; }
        .nav-links a {
            color: #a7aec1;
            font-size: 13px;
            transition: color .2s ease;
        }
        .nav-links a:hover { color: #fff; }
        .nav-actions { display: flex; align-items: center; gap: 10px; }
        .nav-login, .nav-start, .hero-cta, .final-cta {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            min-height: 40px;
            padding: 0 17px;
            border-radius: 10px;
            font-size: 13px;
            font-weight: 600;
            transition: transform .2s ease, box-shadow .2s ease, background .2s ease;
        }
        .nav-login { color: #d3d8e7 !important; }
        .nav-login:hover { background: rgba(255,255,255,.06); }
        .nav-start, .hero-primary, .final-cta {
            color: white !important;
            background: linear-gradient(110deg, #7770f5, #657cf6);
            box-shadow: 0 7px 25px rgba(102, 112, 244, .24);
        }
        .nav-start:hover, .hero-cta:hover, .final-cta:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 30px rgba(102, 112, 244, .36);
        }
        .hero {
            display: grid;
            grid-template-columns: minmax(0, 1.02fr) minmax(390px, .98fr);
            align-items: center;
            gap: 55px;
            min-height: 570px;
            padding: 68px 0 74px;
            animation: rise-in .7s ease both;
        }
        .eyebrow {
            display: inline-flex;
            align-items: center;
            gap: 9px;
            margin-bottom: 23px;
            color: #c1bbff;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: .12em;
            text-transform: uppercase;
        }
        .eyebrow-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #9a8cff;
            box-shadow: 0 0 13px #9a8cff;
        }
        .hero h1 {
            max-width: 620px;
            margin: 0;
            color: #f6f7fc;
            font: 800 clamp(42px, 5.3vw, 66px)/1.07 'Manrope', sans-serif;
            letter-spacing: -.065em;
        }
        .hero h1 span {
            color: #a99eff;
            background: linear-gradient(100deg, #c0aaff 4%, #8d96ff 65%, #7ea6ff);
            background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero-copy {
            max-width: 540px;
            margin: 23px 0 28px;
            color: #a3acc1;
            font-size: 16px;
            line-height: 1.8;
        }
        .hero-actions { display: flex; flex-wrap: wrap; gap: 12px; }
        .hero-cta { min-height: 47px; padding: 0 20px; }
        .hero-secondary {
            border: 1px solid rgba(190, 197, 219, .19);
            color: #e4e7f2 !important;
            background: rgba(255,255,255,.025);
        }
        .hero-secondary:hover { background: rgba(255,255,255,.07); }
        .hero-note {
            display: flex;
            align-items: center;
            gap: 9px;
            margin-top: 21px;
            color: #818ba2;
            font-size: 12px;
        }
        .hero-note svg { width: 15px; height: 15px; color: #94a0ff; }
        .hero-demo-link { margin-top: 16px; color: #8d98b2; font-size: 12px; }
        .hero-demo-link a { color: #c1b8ff !important; font-weight: 600; }
        .hero-demo-link a:hover { color: #e2ddff !important; }
        .preview-wrap { position: relative; padding: 16px; }
        .preview-glow {
            position: absolute;
            inset: 14% 6%;
            z-index: -1;
            border-radius: 50%;
            background: rgba(110, 106, 255, .3);
            filter: blur(72px);
        }
        .interview-window {
            overflow: hidden;
            border: 1px solid rgba(177, 185, 218, .19);
            border-radius: 19px;
            background: linear-gradient(145deg, rgba(24, 30, 50, .96), rgba(14, 18, 31, .96));
            box-shadow: 0 28px 90px rgba(0, 0, 0, .38), inset 0 1px rgba(255,255,255,.04);
            transform: perspective(1100px) rotateY(-3deg) rotateX(1deg);
            animation: float-card 7s ease-in-out infinite;
        }
        .window-bar {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 14px 17px;
            border-bottom: 1px solid rgba(177, 185, 218, .1);
        }
        .window-dots { display: flex; gap: 5px; }
        .window-dots i { width: 6px; height: 6px; border-radius: 50%; background: #505873; }
        .window-label { color: #8d98b2; font-size: 10px; letter-spacing: .04em; }
        .live-label {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            color: #b7c1d9;
            font-size: 9px;
        }
        .live-label i { width: 6px; height: 6px; border-radius: 50%; background: #6cdbab; }
        .window-content { padding: 17px; }
        .preview-meta { display: flex; justify-content: space-between; margin-bottom: 13px; }
        .preview-meta span { color: #a3aec5; font-size: 10px; }
        .difficulty {
            padding: 4px 8px;
            border: 1px solid rgba(177,185,218,.13);
            border-radius: 20px;
            color: #d0c8ff !important;
            background: rgba(138, 124, 255, .1);
        }
        .question-card {
            padding: 15px;
            border: 1px solid rgba(177,185,218,.11);
            border-radius: 12px;
            background: rgba(255,255,255,.025);
        }
        .question-label {
            display: flex;
            align-items: center;
            gap: 7px;
            margin-bottom: 9px;
            color: #a99eff;
            font-size: 9px;
            font-weight: 700;
            letter-spacing: .07em;
            text-transform: uppercase;
        }
        .question-label svg { width: 13px; height: 13px; }
        .question-text {
            margin: 0;
            color: #eef0f8;
            font: 600 15px/1.5 'Manrope', sans-serif;
        }
        .answer-card {
            margin-top: 11px;
            padding: 12px 14px;
            border: 1px solid rgba(177,185,218,.09);
            border-radius: 11px;
            background: rgba(7, 10, 19, .45);
        }
        .answer-top { display: flex; align-items: center; gap: 8px; margin-bottom: 7px; }
        .avatar {
            display: grid;
            width: 22px;
            height: 22px;
            place-items: center;
            border-radius: 7px;
            color: #d9d4ff;
            background: linear-gradient(140deg, #575b9b, #393d66);
            font-size: 9px;
            font-weight: 700;
        }
        .answer-top span { color: #b5bdd0; font-size: 10px; }
        .answer-card p { margin: 0; color: #8994ab; font-size: 10px; line-height: 1.6; }
        .window-footer { display: flex; align-items: center; gap: 11px; margin-top: 14px; }
        .progress-track { flex: 1; height: 4px; overflow: hidden; border-radius: 5px; background: #282e43; }
        .progress-fill { width: 44%; height: 100%; border-radius: inherit; background: linear-gradient(90deg, #7770f5, #a397ff); }
        .progress-text { color: #929cb3; font-size: 9px; white-space: nowrap; }
        .insight-card {
            position: absolute;
            right: -9px;
            bottom: 3px;
            display: flex;
            align-items: center;
            gap: 11px;
            padding: 11px 14px;
            border: 1px solid rgba(171, 179, 213, .19);
            border-radius: 13px;
            background: rgba(20, 25, 42, .94);
            box-shadow: 0 15px 34px rgba(0,0,0,.3);
            animation: rise-in .8s .25s ease both;
        }
        .insight-icon {
            display: grid;
            width: 33px;
            height: 33px;
            place-items: center;
            border-radius: 10px;
            color: #bbafff;
            background: rgba(141, 122, 255, .15);
        }
        .insight-icon svg { width: 17px; height: 17px; }
        .insight-copy strong { display: block; color: #e9ebf5; font-size: 10px; }
        .insight-copy span { color: #8f99b0; font-size: 9px; }
        .section { padding: 76px 0; scroll-margin-top: 20px; }
        .section-heading { max-width: 650px; margin: 0 auto 34px; text-align: center; }
        .section-kicker {
            margin-bottom: 12px;
            color: #a99eff;
            font-size: 10px;
            font-weight: 700;
            letter-spacing: .13em;
            text-transform: uppercase;
        }
        .section-heading h2, .cta-section h2 {
            margin: 0;
            color: #f1f3fa;
            font: 700 clamp(27px, 3.2vw, 38px)/1.2 'Manrope', sans-serif;
            letter-spacing: -.045em;
        }
        .section-heading p {
            margin: 13px 0 0;
            color: var(--landing-muted);
            font-size: 14px;
            line-height: 1.7;
        }
        .feature-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 13px; }
        .feature-card {
            min-height: 192px;
            padding: 21px 19px;
            border: 1px solid var(--landing-line);
            border-radius: 15px;
            background: linear-gradient(145deg, rgba(24, 29, 48, .73), rgba(15, 19, 32, .62));
            transition: transform .23s ease, border-color .23s ease, background .23s ease;
        }
        .feature-card:hover {
            transform: translateY(-5px);
            border-color: rgba(158, 145, 255, .4);
            background: linear-gradient(145deg, rgba(33, 37, 64, .82), rgba(17, 21, 36, .72));
        }
        .feature-icon {
            display: grid;
            width: 39px;
            height: 39px;
            margin-bottom: 20px;
            place-items: center;
            border: 1px solid rgba(166, 153, 255, .18);
            border-radius: 11px;
            color: #b1a6ff;
            background: rgba(133, 119, 255, .1);
        }
        .feature-icon svg { width: 19px; height: 19px; }
        .feature-card h3 { margin: 0 0 8px; color: #e9ebf5; font: 650 14px 'Manrope', sans-serif; }
        .feature-card p { margin: 0; color: #929cb2; font-size: 12px; line-height: 1.65; }
        .steps-section { border-top: 1px solid rgba(158,170,205,.08); border-bottom: 1px solid rgba(158,170,205,.08); }
        .steps-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 25px; }
        .step-card { position: relative; padding: 20px 21px 20px 0; }
        .step-number {
            display: inline-block;
            margin-bottom: 24px;
            color: #a99eff;
            font: 700 12px 'Manrope', sans-serif;
            letter-spacing: .08em;
        }
        .step-number:after {
            display: inline-block;
            width: 47px;
            height: 1px;
            margin: 0 0 4px 12px;
            content: "";
            background: linear-gradient(90deg, rgba(160,148,255,.7), transparent);
        }
        .step-card h3 { margin: 0 0 10px; color: #ebedf6; font: 650 16px 'Manrope', sans-serif; }
        .step-card p { max-width: 310px; margin: 0; color: #929cb2; font-size: 13px; line-height: 1.75; }
        .product-section { padding-top: 83px; }
        .product-showcase {
            display: grid;
            grid-template-columns: 1fr .76fr;
            gap: 17px;
            max-width: 890px;
            margin: 0 auto;
            padding: 17px;
            border: 1px solid rgba(163, 173, 211, .16);
            border-radius: 18px;
            background: linear-gradient(140deg, rgba(21, 27, 45, .84), rgba(13, 17, 29, .86));
            box-shadow: 0 25px 70px rgba(0,0,0,.24);
        }
        .showcase-main { padding: 10px; }
        .showcase-top { display: flex; justify-content: space-between; margin-bottom: 20px; }
        .showcase-top strong { color: #dce0ee; font-size: 11px; }
        .showcase-top span { color: #909bb3; font-size: 10px; }
        .showcase-question {
            padding: 20px;
            border: 1px solid rgba(166, 174, 207, .13);
            border-radius: 13px;
            background: rgba(8, 11, 20, .52);
        }
        .showcase-question label { color: #a99eff; font-size: 9px; font-weight: 700; letter-spacing: .09em; text-transform: uppercase; }
        .showcase-question h3 { margin: 11px 0 19px; color: #eef0f8; font: 600 17px/1.5 'Manrope', sans-serif; }
        .answer-placeholder {
            min-height: 61px;
            padding: 12px;
            border: 1px solid rgba(156, 166, 200, .12);
            border-radius: 9px;
            color: #778299;
            background: rgba(255,255,255,.018);
            font-size: 10px;
        }
        .showcase-bottom { display: flex; align-items: center; gap: 9px; margin-top: 14px; color: #8994aa; font-size: 9px; }
        .showcase-bottom .progress-track { height: 3px; }
        .feedback-panel {
            padding: 18px;
            border: 1px solid rgba(156, 166, 200, .1);
            border-radius: 13px;
            background: rgba(8, 11, 20, .42);
        }
        .feedback-title { display: flex; align-items: center; gap: 8px; margin-bottom: 17px; color: #e7e9f3; font-size: 11px; font-weight: 600; }
        .feedback-title svg { width: 16px; height: 16px; color: #aaa0ff; }
        .score-row { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }
        .score-row span { color: #a0a9bd; font-size: 10px; }
        .score-pill { padding: 5px 8px; border-radius: 8px; color: #bcebd7 !important; background: rgba(91, 195, 153, .11); }
        .feedback-line { height: 5px; margin: 8px 0 15px; overflow: hidden; border-radius: 9px; background: #262c3e; }
        .feedback-line i { display: block; height: 100%; border-radius: inherit; background: linear-gradient(90deg, #6e78ef, #a69bff); }
        .feedback-note { padding-top: 13px; border-top: 1px solid rgba(156,166,200,.1); color: #929cb2; font-size: 10px; line-height: 1.65; }
        .illustrative-label { margin-top: 13px; color: #778299; font-size: 10px; text-align: center; }
        .cta-section {
            position: relative;
            overflow: hidden;
            margin: 70px 0 38px;
            padding: 52px 25px;
            border: 1px solid rgba(159, 148, 255, .2);
            border-radius: 18px;
            background: radial-gradient(ellipse at 50% 120%, rgba(118, 102, 255, .2), transparent 55%),
                        linear-gradient(110deg, rgba(28, 31, 54, .9), rgba(18, 23, 39, .93));
            text-align: center;
        }
        .cta-section h2 { font-size: clamp(26px, 3vw, 36px); }
        .cta-section p { margin: 13px 0 23px; color: #a2abc0; font-size: 14px; }
        .final-cta { min-height: 45px; padding: 0 20px; }
        .landing-footer {
            display: grid;
            grid-template-columns: 1.4fr repeat(3, .7fr);
            gap: 30px;
            padding: 28px 0 10px;
            border-top: 1px solid var(--landing-line);
        }
        .footer-about p { max-width: 260px; margin: 13px 0 0; color: #8791a8; font-size: 11px; line-height: 1.7; }
        .footer-col h4 { margin: 4px 0 13px; color: #dce0ed; font-size: 11px; font-weight: 600; }
        .footer-col a { display: block; width: fit-content; margin: 9px 0; color: #8993a9; font-size: 11px; }
        .footer-col a:hover { color: #d9d5ff; }
        .copyright { grid-column: 1 / -1; margin-top: 17px; padding-top: 15px; border-top: 1px solid rgba(158,170,205,.08); color: #6f7a91; font-size: 10px; }
        @keyframes rise-in { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
        @keyframes float-card { 0%, 100% { transform: perspective(1100px) rotateY(-3deg) rotateX(1deg) translateY(0); } 50% { transform: perspective(1100px) rotateY(-3deg) rotateX(1deg) translateY(-7px); } }
        @media (max-width: 900px) {
            .hero { grid-template-columns: 1fr 1fr; gap: 25px; min-height: 510px; }
            .hero h1 { font-size: clamp(40px, 6vw, 56px); }
            .feature-grid { grid-template-columns: repeat(2, 1fr); }
            .nav-links { gap: 18px; }
        }
        @media (max-width: 650px) {
            [data-testid="stMainBlockContainer"], .block-container { padding: .5rem 1rem 2.5rem; }
            .landing-nav { min-height: 58px; }
            .nav-links { display: none; }
            .nav-actions { gap: 2px; }
            .nav-start { min-height: 36px; padding: 0 12px; font-size: 11px; }
            .nav-login { padding: 0 10px; font-size: 11px; }
            .hero { grid-template-columns: 1fr; gap: 19px; min-height: 0; padding: 57px 0 56px; }
            .hero h1 { max-width: 510px; font-size: clamp(43px, 11vw, 58px); }
            .hero-copy { margin: 18px 0 22px; font-size: 14px; }
            .hero-note { margin-top: 16px; }
            .preview-wrap { max-width: 510px; margin: 2px auto 0; padding: 8px 6px 21px; }
            .insight-card { right: -3px; }
            .section { padding: 56px 0; }
            .section-heading { margin-bottom: 25px; }
            .feature-grid { gap: 10px; }
            .feature-card { min-height: 176px; padding: 16px 14px; }
            .feature-icon { margin-bottom: 15px; }
            .feature-card h3 { font-size: 12px; }
            .feature-card p { font-size: 11px; }
            .steps-grid { grid-template-columns: 1fr; gap: 4px; }
            .step-card { padding: 10px 0 14px; }
            .step-number { margin-bottom: 13px; }
            .product-showcase { grid-template-columns: 1fr; padding: 12px; }
            .showcase-main { padding: 6px; }
            .feedback-panel { padding: 15px; }
            .cta-section { margin: 44px 0 29px; padding: 40px 18px; }
            .landing-footer { grid-template-columns: 1fr 1fr; gap: 23px 14px; }
            .footer-about { grid-column: 1 / -1; }
        }
        @media (prefers-reduced-motion: reduce) {
            *, *:before, *:after { scroll-behavior: auto !important; animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
        }
        html { scroll-behavior: smooth; }
        </style>
        <div class="landing">
          <nav class="landing-nav" aria-label="Main navigation">
            <a class="landing-brand" href="#top" aria-label="AI Interviewer home">
              <span class="brand-mark">
                <svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 15.5V8.7m4.7 9.1V6.2m4.6 12.1V9.1m4.7 5.1v-3.1" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M3.3 12h1.5m14.4 0h1.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
              </span>
              <span>AI Interviewer</span>
            </a>
            <div class="nav-links">
              <a href="#features">Features</a>
              <a href="#how-it-works">How It Works</a>
              <a href="#about">About</a>
              <a href="#demo">Try Demo</a>
            </div>
            <div class="nav-actions">
              <a class="nav-login" href="#auth">Log in</a>
              <a class="nav-start" href="#auth">Get started</a>
            </div>
          </nav>

          <main id="top">
            <section class="hero">
              <div>
                <div class="eyebrow"><span class="eyebrow-dot"></span> Your personal interview practice</div>
                <h1>Ace Your Next<br>Interview <span>With AI.</span></h1>
                <p class="hero-copy">Practice smarter, improve faster, and build interview confidence with personalized AI-powered mock interviews tailored to your skills, resume, and dream role.</p>
                <div class="hero-actions">
                  <a class="hero-cta hero-primary" href="#auth">Start Free Interview <span aria-hidden="true">&nbsp; →</span></a>
                  <a class="hero-cta hero-secondary" href="#features">Explore features</a>
                </div>
                <div class="hero-note">
                  <svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="m5 10 3.1 3.1L15.5 6" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><circle cx="10" cy="10" r="8" stroke="currentColor" stroke-width="1.3"/></svg>
                  Personalized practice, built around your experience
                </div>
                <div class="hero-demo-link">No account yet? <a href="#demo">Try a live demo →</a></div>
              </div>
              <div class="preview-wrap" aria-label="Illustrative interview preview">
                <div class="preview-glow"></div>
                <div class="interview-window">
                  <div class="window-bar">
                    <div class="window-dots"><i></i><i></i><i></i></div>
                    <span class="window-label">Interview practice</span>
                    <span class="live-label"><i></i> PREVIEW</span>
                  </div>
                  <div class="window-content">
                    <div class="preview-meta"><span>Software Engineer</span><span class="difficulty">Adaptive difficulty</span></div>
                    <div class="question-card">
                      <div class="question-label">
                        <svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M4 5.5h12M4 10h8M4 14.5h5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><circle cx="15" cy="14.5" r="2" stroke="currentColor" stroke-width="1.5"/></svg>
                        Interview question
                      </div>
                      <p class="question-text">Tell me about a project where you improved a system's performance.</p>
                    </div>
                    <div class="answer-card">
                      <div class="answer-top"><span class="avatar">C</span><span>Your response</span></div>
                      <p>Describe your approach, the trade-offs you considered, and how you measured the impact…</p>
                    </div>
                    <div class="window-footer"><div class="progress-track"><div class="progress-fill"></div></div><span class="progress-text">Question 2 of 5</span></div>
                  </div>
                </div>
                <div class="insight-card">
                  <span class="insight-icon"><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M10 2.5v3m0 9v3m7.5-7.5h-3m-9 0h-3m12.3-5.3-2.1 2.1m-6.4 6.4-2.1 2.1m10.6 0-2.1-2.1m-6.4-6.4L5.2 4.8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/><circle cx="10" cy="10" r="3" stroke="currentColor" stroke-width="1.5"/></svg></span>
                  <span class="insight-copy"><strong>AI-powered feedback</strong><span>Insights to help you improve</span></span>
                </div>
              </div>
            </section>

            <section class="section" id="features">
              <div class="section-heading">
                <div class="section-kicker">Practice with purpose</div>
                <h2>Everything you need to feel interview-ready</h2>
                <p>Focused practice that helps you prepare, perform, and learn from every answer.</p>
              </div>
              <div class="feature-grid">
                <article class="feature-card">
                  <div class="feature-icon"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M7 3.8h7l4 4v12.4H7a2 2 0 0 1-2-2V5.8a2 2 0 0 1 2-2Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M14 4v4h4M8.5 12h7m-7 3.5h7" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></div>
                  <h3>Resume-based interviews</h3><p>Questions are personalized using the experience and skills in your uploaded resume.</p>
                </article>
                <article class="feature-card">
                  <div class="feature-icon"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M4.5 18.5V5.5m0 13h15m-12-3.2 3.5-4 3 2 4-5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><path d="M15.5 6.3H18v2.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
                  <h3>AI-powered evaluation</h3><p>Review interview scores, strengths, improvement areas, and actionable recommendations.</p>
                </article>
                <article class="feature-card">
                  <div class="feature-icon"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M12 3.7 14 8l4.7.7-3.4 3.3.8 4.7-4.1-2.2-4.2 2.2.8-4.7-3.4-3.3L10 8l2-4.3Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M19.2 16.4v4m-2-2h4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></div>
                  <h3>Adaptive questions</h3><p>Practice with follow-up questions that adjust to your responses and interview progress.</p>
                </article>
                <article class="feature-card">
                  <div class="feature-icon"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="3.8" y="6" width="11.7" height="12" rx="2" stroke="currentColor" stroke-width="1.6"/><path d="m15.5 10 4.7-2.5v9L15.5 14" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M7.5 10h4.2" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></div>
                  <h3>Text &amp; video interviews</h3><p>Choose text practice or a video interview experience powered by Beyond Presence.</p>
                </article>
              </div>
            </section>

            <section class="section steps-section" id="how-it-works">
              <div class="section-heading">
                <div class="section-kicker">A simple way to prepare</div>
                <h2>Three steps to stronger interviews</h2>
                <p>Get started with the experience you already have, then practice for the role you want.</p>
              </div>
              <div class="steps-grid">
                <article class="step-card"><span class="step-number">STEP 01</span><h3>Upload your resume</h3><p>Upload your PDF resume so the AI can understand your skills, projects, and experience.</p></article>
                <article class="step-card"><span class="step-number">STEP 02</span><h3>Choose your interview</h3><p>Select your target job role and interview mode to set up a focused practice session.</p></article>
                <article class="step-card"><span class="step-number">STEP 03</span><h3>Get AI feedback</h3><p>Answer personalized questions and receive detailed feedback, scores, and improvement suggestions.</p></article>
              </div>
            </section>

            <section class="section product-section" id="about">
              <div class="section-heading">
                <div class="section-kicker">A closer look</div>
                <h2>Practice in a focused, realistic format</h2>
                <p>See how a question, your response, and feedback come together in one interview session.</p>
              </div>
              <div class="product-showcase">
                <div class="showcase-main">
                  <div class="showcase-top"><strong>Software Engineer interview</strong><span>Question 2 of 5</span></div>
                  <div class="showcase-question">
                    <label>AI interviewer asks</label>
                    <h3>How would you identify and resolve a performance bottleneck in a web application?</h3>
                    <div class="answer-placeholder">Your answer appears here during a real interview…</div>
                    <div class="showcase-bottom"><span>Interview progress</span><div class="progress-track"><div class="progress-fill"></div></div><span>40%</span></div>
                  </div>
                </div>
                <aside class="feedback-panel">
                  <div class="feedback-title"><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M3 15.5V4.5m0 11h14m-11-3 3-3.5 2.5 1.8L15 7" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>Feedback preview</div>
                  <div class="score-row"><span>Answer evaluation</span><span class="score-pill">Detailed report</span></div>
                  <div class="feedback-line"><i style="width: 76%"></i></div>
                  <div class="score-row"><span>Strengths and improvement areas</span><span>Included</span></div>
                  <div class="feedback-note">After you complete an interview, review a summary, question-by-question evaluations, and recommendations.</div>
                </aside>
              </div>
              <div class="illustrative-label">Illustrative preview — not a live interview.</div>
            </section>

            <section class="cta-section">
              <div class="section-kicker">Make your next move</div>
              <h2>Your Next Opportunity Starts With Preparation.</h2>
              <p>Take the next step towards becoming interview-ready.</p>
              <a class="final-cta" href="#auth">Start Your First Interview <span aria-hidden="true">&nbsp; →</span></a>
            </section>
          </main>

          <footer class="landing-footer">
            <div class="footer-about">
              <a class="landing-brand" href="#top"><span class="brand-mark"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 15.5V8.7m4.7 9.1V6.2m4.6 12.1V9.1m4.7 5.1v-3.1" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></span><span>AI Interviewer</span></a>
              <p>Personalized interview practice to help you prepare with clarity and confidence.</p>
            </div>
            <div class="footer-col"><h4>Product</h4><a href="#features">Features</a><a href="#how-it-works">How it works</a><a href="#auth">Get started</a></div>
            <div class="footer-col"><h4>Practice</h4><a href="#features">Resume-based</a><a href="#features">AI feedback</a><a href="#features">Text &amp; video</a></div>
            <div class="footer-col"><h4>About</h4><a href="#about">About the experience</a><span>Contact</span></div>
            <div class="copyright">© 2026 AI Interviewer. All rights reserved.</div>
          </footer>
        </div>
        """
    markup = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(markup, unsafe_allow_html=True)
