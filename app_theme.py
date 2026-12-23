import html

import streamlit as st


APP_PAGES = [
    ("Dashboard", "Dashboard"),
    ("Resume Management", "Resumes"),
    ("Start Interview", "Start Interview"),
    ("Current Interview", "Current"),
    ("Interview History", "History"),
    ("Profile Management", "Profile"),
]


def render_app_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

        :root {
            color-scheme: dark;
            --landing-bg: #080b14;
            --landing-line: rgba(158, 170, 205, .14);
            --landing-text: #f3f5fc;
            --landing-muted: #9ba5bd;
            --landing-violet: #9a8cff;
            --landing-indigo: #6e80ff;
        }
        .stApp {
            background:
                radial-gradient(ellipse at 73% 10%, rgba(80, 77, 176, .18), transparent 34%),
                radial-gradient(ellipse at 16% 38%, rgba(64, 82, 154, .11), transparent 32%),
                var(--landing-bg);
            color: var(--landing-text);
            font-family: 'DM Sans', 'Segoe UI', sans-serif;
        }
        .stApp:before {
            position: fixed;
            inset: 0;
            z-index: 0;
            pointer-events: none;
            content: "";
            opacity: .14;
            background-image: linear-gradient(rgba(145, 158, 200, .12) 1px, transparent 1px),
                              linear-gradient(90deg, rgba(145, 158, 200, .12) 1px, transparent 1px);
            background-size: 64px 64px;
            mask-image: linear-gradient(to bottom, black, transparent 82%);
        }
        [data-testid="stHeader"] { background: transparent; }
        [data-testid="stMainBlockContainer"], .block-container {
            position: relative;
            z-index: 1;
            max-width: 1220px;
            padding: 1.2rem 2rem 4rem;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #101526, #0b0f1b);
            border-right: 1px solid var(--landing-line);
        }
        .stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: #f3f5fc; }
        .stApp [data-testid="stMarkdownContainer"] p,
        .stApp [data-testid="stMarkdownContainer"] li { color: #c1c9da; }
        .stApp [data-testid="stCaptionContainer"] { color: #929db3; }
        [data-testid="stTextInput"] label,
        [data-testid="stTextInput"] label p,
        [data-testid="stTextArea"] label,
        [data-testid="stTextArea"] label p,
        [data-testid="stFileUploader"] label,
        [data-testid="stSelectbox"] label,
        [data-testid="stRadio"] label {
            color: #edf0fa !important;
            font-weight: 600;
        }
        [data-testid="stTextInput"] input,
        [data-testid="stTextArea"] textarea {
            border: 1px solid #c8cee0 !important;
            border-radius: 9px;
            background: #f1f3f9 !important;
            color: #172033 !important;
            caret-color: #675cf0;
        }
        [data-testid="stTextInput"] input::placeholder,
        [data-testid="stTextArea"] textarea::placeholder {
            color: #68748b !important;
            opacity: 1;
        }
        [data-testid="stTextInput"] input:focus,
        [data-testid="stTextArea"] textarea:focus {
            border-color: #8d81ff !important;
            box-shadow: 0 0 0 2px rgba(141, 129, 255, .24) !important;
        }
        [data-testid="stTextInput"] button { color: #4a5570 !important; }
        [data-baseweb="select"] > div {
            border-color: rgba(158, 170, 205, .27) !important;
            background: #171d2d !important;
            color: #f3f5fc !important;
        }
        [data-testid="stFileUploaderDropzone"] {
            border-color: rgba(158, 170, 205, .27) !important;
            border-radius: 12px;
            background: rgba(255,255,255,.025);
        }
        [data-testid="stFileUploaderDropzone"] * { color: #dce1ef !important; }
        [data-testid="stForm"] {
            padding: 1.3rem;
            border: 1px solid var(--landing-line);
            border-radius: 16px;
            background: rgba(17, 22, 37, .7);
        }
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-color: var(--landing-line) !important;
            border-radius: 15px !important;
            background: linear-gradient(145deg, rgba(21, 27, 45, .78), rgba(13, 17, 29, .72));
        }
        [data-testid="stMetric"] {
            min-height: 116px;
            padding: 18px 20px;
            border: 1px solid var(--landing-line);
            border-radius: 15px;
            background: linear-gradient(145deg, rgba(24, 30, 50, .9), rgba(15, 19, 32, .82));
        }
        [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p { color: #aab4ca !important; }
        [data-testid="stMetricValue"] { color: #f3f5fc !important; }
        [data-testid="stExpander"] {
            overflow: hidden;
            border: 1px solid var(--landing-line) !important;
            border-radius: 13px !important;
            background: rgba(17, 22, 37, .68);
        }
        [data-testid="stExpander"] summary { color: #edf0fa !important; }
        [data-testid="stAlert"] { border-radius: 12px; }
        [data-testid="stButton"] > button {
            min-height: 42px;
            border-radius: 10px;
            font-weight: 600;
            transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
        }
        [data-testid="stButton"] > button:hover { transform: translateY(-1px); }
        [data-testid="stButton"] > button[kind="primary"] {
            border: 0;
            color: #fff;
            background: linear-gradient(110deg, #7770f5, #657cf6);
            box-shadow: 0 7px 22px rgba(102, 112, 244, .2);
        }
        [data-testid="stButton"] > button[kind="secondary"] {
            border: 1px solid rgba(158, 170, 205, .22);
            color: #dce1ef;
            background: rgba(255,255,255,.035);
        }
        .app-brand {
            display: flex;
            align-items: center;
            gap: 11px;
            color: #f7f8ff;
            font: 700 16px 'Manrope', 'Segoe UI', sans-serif;
            letter-spacing: -.035em;
        }
        .app-brand-mark {
            display: grid;
            width: 36px;
            height: 36px;
            place-items: center;
            border: 1px solid rgba(168, 157, 255, .36);
            border-radius: 11px;
            color: #c9c1ff;
            background: linear-gradient(145deg, rgba(125, 111, 255, .28), rgba(91, 109, 255, .09));
            box-shadow: 0 0 24px rgba(123, 107, 255, .16);
        }
        .app-brand-mark svg { width: 19px; height: 19px; }
        .app-user-summary {
            padding: 6px 0;
            color: #e7eaf4;
            font-size: 13px;
            text-align: right;
        }
        .app-user-summary span { display: block; margin-top: 3px; color: #8994ab; font-size: 11px; }
        .app-nav-rule { height: 1px; margin: 15px 0 27px; background: var(--landing-line); }
        .app-page-heading { margin: 9px 0 28px; }
        .app-page-eyebrow {
            margin-bottom: 10px;
            color: #a99eff;
            font-size: 10px;
            font-weight: 700;
            letter-spacing: .13em;
            text-transform: uppercase;
        }
        .app-page-title {
            margin: 0;
            color: #f3f5fc;
            font: 750 clamp(30px, 4vw, 42px)/1.14 'Manrope', 'Segoe UI', sans-serif;
            letter-spacing: -.055em;
        }
        .app-page-description {
            max-width: 760px;
            margin: 11px 0 0;
            color: #9ba5bd;
            font-size: 14px;
            line-height: 1.7;
        }
        .app-section-title {
            margin: 26px 0 14px;
            color: #e9ecf6;
            font: 650 19px 'Manrope', 'Segoe UI', sans-serif;
        }
        .app-card-title { margin: 0 0 6px; color: #f0f2f9; font-size: 15px; font-weight: 650; }
        .app-card-copy { margin: 0; color: #9ba5bd; font-size: 12px; line-height: 1.7; }
        .app-status {
            display: inline-block;
            padding: 5px 9px;
            border: 1px solid rgba(153, 165, 195, .2);
            border-radius: 20px;
            color: #bac4da;
            background: rgba(255,255,255,.035);
            font-size: 10px;
            font-weight: 600;
        }
        @media (max-width: 700px) {
            [data-testid="stMainBlockContainer"], .block-container { padding: .8rem 1rem 2.5rem; }
            .app-user-summary { text-align: left; }
            .app-page-heading { margin-bottom: 22px; }
        }
        @media (prefers-reduced-motion: reduce) {
            *, *:before, *:after { scroll-behavior: auto !important; animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_app_navigation(user):
    current_page = st.session_state.get("page", "Dashboard")
    header_columns = st.columns([2, 4, 1.15])
    with header_columns[0]:
        st.markdown(
            '<div class="app-brand"><span class="app-brand-mark">'
            '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true">'
            '<path d="M5 15.5V8.7m4.7 9.1V6.2m4.6 12.1V9.1m4.7 5.1v-3.1" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round"/>'
            "</svg></span><span>AI Interviewer</span></div>",
            unsafe_allow_html=True,
        )
    with header_columns[1]:
        st.markdown(
            '<div class="app-user-summary">'
            f'{html.escape(user["name"])}'
            f'<span>{html.escape(user["email"])}</span></div>',
            unsafe_allow_html=True,
        )
    with header_columns[2]:
        if st.button("Log out", key="app_logout"):
            st.session_state.pop("user", None)
            st.session_state.pop("current_interview_id", None)
            st.rerun()

    navigation_columns = st.columns(len(APP_PAGES))
    for column, (page, label) in zip(navigation_columns, APP_PAGES):
        with column:
            if st.button(
                label,
                key=f"app_nav_{page.lower().replace(' ', '_')}",
                type="primary" if current_page == page else "secondary",
                use_container_width=True,
            ):
                st.session_state["page"] = page
                st.rerun()
    st.markdown('<div class="app-nav-rule"></div>', unsafe_allow_html=True)
    return current_page


def render_page_heading(eyebrow, title, description):
    st.markdown(
        '<header class="app-page-heading">'
        f'<div class="app-page-eyebrow">{html.escape(eyebrow)}</div>'
        f'<h1 class="app-page-title">{html.escape(title)}</h1>'
        f'<p class="app-page-description">{html.escape(description)}</p>'
        "</header>",
        unsafe_allow_html=True,
    )
