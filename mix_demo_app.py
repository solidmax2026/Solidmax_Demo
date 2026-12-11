import streamlit as st
import requests
import json
import os
from datetime import date, timedelta

st.set_page_config(
    page_title="北京中学 - VIBE CODING - 每日穿搭小贴士",
    page_icon="👗",
    layout="wide"
)

ios_css = """
<style>
    * {
        font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "PingFang SC", "Microsoft YaHei", sans-serif;
        -webkit-font-smoothing: antialiased;
    }
    .stApp {
        background: linear-gradient(180deg, #f2f4f8 0%, #fdf6fb 100%);
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 960px;
    }

    .ios-header {
        background: linear-gradient(135deg, #ffb6c1 0%, #c9b6ff 50%, #b6e0ff 100%);
        border-radius: 28px;
        padding: 28px 24px;
        text-align: center;
        color: #3b2a4a;
        box-shadow: 0 20px 45px rgba(199, 151, 180, 0.25);
        margin-bottom: 24px;
    }
    .ios-header h1 {
        font-weight: 800;
        letter-spacing: 0.5px;
        margin-bottom: 6px;
    }
    .ios-header p {
        opacity: 0.85;
        font-size: 15px;
    }

    .ios-card {
        background: #ffffff;
        border-radius: 24px;
        padding: 22px;
        box-shadow: 0 10px 30px rgba(120, 90, 160, 0.08);
        margin-bottom: 18px;
    }

    .ios-icon-pill {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 46px;
        height: 46px;
        border-radius: 14px;
        font-size: 22px;
        margin-right: 12px;
        vertical-align: middle;
        box-shadow: 0 6px 14px rgba(120, 90, 160, 0.12);
    }
    .icon-pink { background: linear-gradient(135deg, #ffd6e8, #ffaec9); }
    .icon-purple { background: linear-gradient(135deg, #e4d8ff, #b9a7ff); }
    .icon-blue { background: linear-gradient(135deg, #d6ecff, #9ccbff); }
    .icon-green { background: linear-gradient(135deg, #dffbe7, #a4e9c1); }
    .icon-orange { background: linear-gradient(135deg, #ffe3cf, #ffb07c); }

    .tip-ios {
        border-radius: 20px;
        padding: 18px 20px;
        margin: 10px auto;
        display: flex;
        align-items: flex-start;
        gap: 14px;
        box-shadow: 0 8px 20px rgba(120, 90, 160, 0.08);
        max-width: 720px;
        width: 100%;
    }
    .tip-ios .tip-icon {
        width: 44px;
        height: 44px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 22px;
        flex-shrink: 0;
    }
    .tip-1 { background: linear-gradient(135deg, #fff0f6, #ffe1ef); border: 1px solid #ffd1e4; }
    .tip-2 { background: linear-gradient(135deg, #f0f6ff, #dcebff); border: 1px solid #c7dcff; }
    .tip-3 { background: linear-gradient(135deg, #f0fff6, #dcfbe9); border: 1px solid #c0f1d7; }

    .outfit-recommend-block {
        display: flex;
        flex-direction: column;
        align-items: center;
        width: 100%;
        margin-top: 18px;
    }
    .outfit-recommend-block h4 {
        text-align: center;
        width: 100%;
        margin-bottom: 10px;
    }

    .stButton>button {
        width: 220px !important;
        height: 48px !important;
        border-radius: 999px !important;
        background: linear-gradient(90deg, #ff9fbf, #c7a7ff) !important;
        color: #3a2550 !important;
        font-weight: 700 !important;
        font-size: 16px !important;
        padding: 0 !important;
        border: none !important;
        box-shadow: 0 10px 24px rgba(200, 130, 190, 0.35);
        transition: all 0.2s ease;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 14px 30px rgba(200, 130, 190, 0.45);
    }

    .weather-row {
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
        margin-top: 10px;
    }
    .weather-badge {
        background: #f4f0ff;
        border-radius: 999px;
        padding: 8px 14px;
        font-size: 14px;
        color: #5a4a7a;
    }

    [data-testid="stWidgetLabel"] {
        font-weight: 700;
        color: #5a4a7a;
    }
    .footer-text{
        text-align:center;
        margin-top:40px;
        color:#777;
        font-size:14px;
    }
</style>
"""
st.markdown(ios_css, unsafe_allow_html=True)

WEATHER_CODE_ZH = {
    0: "晴 ☀️",
    1: "晴转多云 ⛅",
    2: "多云 ☁️",
    3: "阴 🌥️",
    45: "雾 🌫️",
    48: "冻雾",
    51: "小雨 🌧️",
    53: "中雨 🌧️",
    55: "大雨 🌧️",
    56: "冻小雨",
    57: "冻大雨",
    61: "小雨 🌧️",
    63: "中雨 🌧️",
    65: "大雨 🌧️",
    66: "冻小雨",
    67: "冻大雨",
    71: "小雪 ❄️",
    73: "中雪 ❄️",
    75: "大雪 ❄️",
    77: "雪粒",
    80: "阵雨 🌦️",
    81: "中阵雨 🌦️",
    82: "强阵雨 🌦️",
    85: "阵雪 ❄️",
    86: "大阵雪 ❄️",
    95: "雷暴 ⛈️",
    96: "雷暴伴小冰雹",
    99: "强雷暴伴冰雹"
}

FILE_PATH = "schedule.json"

def get_weekday_cn(d: date):
    wd = ["星期一","星期二","星期三","星期四","星期五","星期六","星期日"]
    return wd[d.weekday()]

def load_schedule():
    if os.path.exists(FILE_PATH):
        with open(FILE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_schedule_file(data):
    with open(FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if "schedule_store" not in st.session_state:
    st.session_state["schedule_store"] = load_schedule()
if "show_schedule_list" not in st.session_state:
    st.session_state["show_schedule_list"] = False

def toggle_schedule_view():
    st.session_state["show_schedule_list"] = not st.session_state["show_schedule_list"]

# 生成从今天起连续 7 天的日期
today = date.today()
date_options = [(today + timedelta(days=i)).strftime("%Y-%m-%d") for i in range(7)]
today_str = today.strftime("%Y-%m-%d")
week_cn = get_weekday_cn(today)

def get_lat_lon(city_name):
    geo_url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {"name": city_name, "count": 1, "language": "zh"}
    try:
        resp = requests.get(geo_url, params=params, timeout=8)
        resp.raise_for_status()
        data = resp.json()
        if "results" in data and len(data["results"]) > 0:
            item = data["results"][0]
            return item["latitude"], item["longitude"]
    except Exception:
        return None, None

def wind_level_from_speed(kmh):
    if kmh < 1:
        return "无风 🍃"
    elif kmh < 6:
        return "软风 🍃"
    elif kmh < 12:
        return "轻风 🍃"
    elif kmh < 20:
        return "微风 💨"
    elif kmh < 29:
        return "和风 💨"
    elif kmh < 39:
        return "清劲风 💨"
    elif kmh < 50:
        return "强风 💨"
    elif kmh < 62:
        return "疾风"
    elif kmh < 75:
        return "大风"
    elif kmh < 88:
        return "烈风"
    elif kmh < 103:
        return "狂风"
    elif kmh < 117:
        return "暴风"
    else:
        return "飓风"

def get_aqi_desc(aqi_val):
    if aqi_val is None:
        return "暂无数据"
    if aqi_val <= 50:
        return "优 ✨"
    elif aqi_val <= 100:
        return "良 ✨"
    elif aqi_val <= 150:
        return "轻度污染 😮‍💨"
    elif aqi_val <= 200:
        return "中度污染 😮‍💨"
    elif aqi_val <= 300:
        return "重度污染 😷"
    else:
        return "严重污染 😷"

def get_air_quality(lat, lon, target_date):
    try:
        aq_url = "https://air-quality-api.open-meteo.com/v1/air-quality"
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": "european_aqi",
            "timezone": "auto"
        }
        r = requests.get(aq_url, params=params, timeout=10)
        r.raise_for_status()
        d = r.json()
        times = d["hourly"]["time"]
        aqi_list = d["hourly"]["european_aqi"]
        for i, t in enumerate(times):
            if t.startswith(target_date):
                return aqi_list[i]
        return None
    except Exception:
        return None

def get_forecast_by_date(city_name, target_date):
    lat, lon = get_lat_lon(city_name)
    if lat is None or lon is None:
        return None
    weather_url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,wind_speed_10m_max,winddirection_10m_dominant",
        "start_date": target_date,
        "end_date": target_date,
        "timezone": "auto"
    }
    try:
        resp = requests.get(weather_url, params=params, timeout=10)
        resp.raise_for_status()
        d = resp.json()
        daily = d["daily"]
        w_code = daily["weather_code"][0]
        temp_max = daily["temperature_2m_max"][0]
        temp_min = daily["temperature_2m_min"][0]
        wind_speed_max = daily["wind_speed_10m_max"][0]
        wind_dir = daily["winddirection_10m_dominant"][0]
        condition = WEATHER_CODE_ZH.get(w_code, "未知天气")
        has_rain = daily["precipitation_sum"][0] > 0
        has_snow = "雪" in condition
        aqi = get_air_quality(lat, lon, target_date)
        return {
            "temp_min": temp_min,
            "temp_max": temp_max,
            "condition": condition,
            "rain": has_rain,
            "snow": has_snow,
            "wind_speed_max": wind_speed_max,
            "wind_dir": wind_dir,
            "aqi": aqi
        }
    except Exception:
        return None

def get_fake_weather(city: str):
    mock = {
        "北京": {"temp_min": -5, "temp_max": 3, "condition": "多云 ☁️", "rain": False, "snow": False,
                 "wind_speed_max": 12, "wind_dir": 270, "aqi": 72},
        "上海": {"temp_min": 8, "temp_max": 14, "condition": "小雨 🌧️", "rain": True, "snow": False,
                 "wind_speed_max": 18, "wind_dir": 180, "aqi": 65},
        "广州": {"temp_min": 18, "temp_max": 22, "condition": "晴 ☀️", "rain": False, "snow": False,
                 "wind_speed_max": 10, "wind_dir": 90, "aqi": 42},
        "哈尔滨": {"temp_min": -18, "temp_max": -8, "condition": "小雪 ❄️", "rain": False, "snow": True,
                    "wind_speed_max": 22, "wind_dir": 315, "aqi": 55},
        "成都": {"temp_min": 5, "temp_max": 12, "condition": "阴 🌥️", "rain": False, "snow": False,
                 "wind_speed_max": 6, "wind_dir": 180, "aqi": 95},
        "西安": {"temp_min": -2, "temp_max": 7, "condition": "晴 ☀️", "rain": False, "snow": False,
                 "wind_speed_max": 14, "wind_dir": 270, "aqi": 108}
    }
    return mock.get(city, {"temp_min": 15, "temp_max": 22, "condition": "晴 ☀️", "rain": False, "snow": False,
                           "wind_speed_max": 10, "wind_dir": 180, "aqi": 60})

def get_weather_safe(city, date_str):
    forecast = get_forecast_by_date(city, date_str)
    if forecast:
        return forecast, f"✅ 成功获取 {date_str} 的天气预报"
    else:
        return get_fake_weather(city), f"⚠️ 无法获取 {date_str} 预报，使用模拟天气"

def recommend_outfit(weather, schedule_text):
    temp_avg = (weather["temp_min"] + weather["temp_max"]) / 2
    rain = weather["rain"]
    snow = weather["snow"]
    wind_speed = weather["wind_speed_max"]
    aqi = weather["aqi"]
    text = schedule_text.lower()

    if temp_avg < 5:
        tip1 = "建议穿着厚羽绒服、保暖内搭，搭配长裤；做好头部、手部保暖🧣"
    elif temp_avg < 15:
        tip1 = "建议毛衣+防风外套，长裤，早晚温差大，记得及时增减衣物哦～"
    else:
        tip1 = "温度舒适，可以长袖或者薄外套，清爽穿搭✨"
    extra = ""
    if wind_speed > 30:
        extra += " 风力偏大，外套尽量选防风款！"
    if rain:
        extra += " 有降雨，记得随身带伞，小心鞋子打湿☂️"
    if snow:
        extra += " 下雪啦，路面滑，注意防滑，衣服做好防雪❄️"
    tip1 += extra

    if aqi is not None and aqi > 100:
        tip2 = "空气质量一般，外出建议佩戴口罩😷"
    else:
        tip2 = "空气质量很好，安心出门，不用戴口罩🥰"

    if "居家" in text or "在家" in text:
        tip3 = "今日居家休息，优先宽松舒服的居家服，配上软乎乎拖鞋就很合适🛋️"
    elif "运动会" in text or "比赛" in text or "跑步" in text:
        tip3 = "运动场景，穿透气运动服+专业运动鞋，活动起来轻松自在🏃"
    elif "商务" in text or "会议" in text:
        tip3 = "商务会议，正装或者简约得体通勤装，干净大方很加分💼"
    elif "户外" in text or "徒步" in text or "出游" in text or "散步" in text:
        tip3 = "户外出行，优先耐磨防滑鞋子，轻松出门游玩🌿"
    elif "班会" in text or "上课" in text or "自习" in text or "学校" in text:
        tip3 = "校园学习，简约清爽休闲穿搭，舒服又好看📖"
    else:
        tip3 = "没有特殊安排，以舒服好看为主，随心搭配就好💖"

    return [tip1, tip2, tip3]


st.markdown(f"""
<div class="ios-header">
    <h1>👗 每日穿搭小贴士</h1>
    <p>📅 今日：{today_str} {week_cn}｜根据天气、空气质量和日程，给你温柔的穿搭建议</p>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="ios-card">', unsafe_allow_html=True)
st.markdown("""
<h4 style="margin-bottom:14px;">
    <span class="ios-icon-pill icon-pink">🌸</span>
    填写今日信息
</h4>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    city = st.selectbox("🏙️ 选择城市", ["北京", "上海", "广州", "哈尔滨", "成都", "西安"])
with col2:
    date_str = st.selectbox("📅 选择日期（未来 7 天）", date_options)

default_schedule = st.session_state.get("schedule_store", {}).get(date_str, "")
schedule_input = st.text_input("💌 输入今日日程", value=default_schedule, placeholder="例：居家休息、商务会议、运动会、户外徒步")

btn_left, blank, btn_right = st.columns([2, 1, 2])
with btn_left:
    if st.button("☁️ 保存日程"):
        st.session_state["schedule_store"][date_str] = schedule_input
        save_schedule_file(st.session_state["schedule_store"])
        st.success(f"✅ 已保存 {date_str} 的日程")
with blank:
    st.empty()
with btn_right:
    trigger = st.button("✨ 生成穿搭建议")

result_container = st.container()

if trigger:
    w, status_msg = get_weather_safe(city, date_str)
    current_schedule = st.session_state["schedule_store"].get(date_str, "")
    tips = recommend_outfit(w, current_schedule)

    wind_info = f"{wind_level_from_speed(w['wind_speed_max'])}，主导风向 {w['wind_dir']}°"
    aqi_text = f"{w['aqi']}，{get_aqi_desc(w['aqi'])}"

    with result_container:
        st.markdown("<br>", unsafe_allow_html=True)
        st.info(status_msg)
        st.markdown("""
        <div class="ios-card">
            <h4 style="margin-bottom:10px;">
                <span class="ios-icon-pill icon-blue">🌤️</span>
                天气概况
            </h4>
            <div class="weather-row">
        """, unsafe_allow_html=True)
        st.markdown(f"""
                <span class="weather-badge">天气：{w['condition']}</span>
                <span class="weather-badge">温度：{w['temp_min']} ~ {w['temp_max']} ℃</span>
                <span class="weather-badge">风力：{wind_info}</span>
                <span class="weather-badge">空气质量：{aqi_text}</span>
                <span class="weather-badge">📅 日程：{current_schedule if current_schedule else '无安排'}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div class='outfit-recommend-block'>", unsafe_allow_html=True)
        st.markdown("<h4><span class='ios-icon-pill icon-purple'>👕</span>穿搭推荐</h4>", unsafe_allow_html=True)

        st.markdown(f"""
        <div class="tip-ios tip-1">
            <div class="tip-icon" style="background:linear-gradient(135deg,#ffd6e8,#ffaec9);">🧣</div>
            <div>
                <div style="font-weight:800;color:#c25580;margin-bottom:4px;">天气穿搭</div>
                <div>{tips[0]}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="tip-ios tip-2">
            <div class="tip-icon" style="background:linear-gradient(135deg,#d6ecff,#9ccbff);">💨</div>
            <div>
                <div style="font-weight:800;color:#4a6fa5;margin-bottom:4px;">空气质量</div>
                <div>{tips[1]}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="tip-ios tip-3">
            <div class="tip-icon" style="background:linear-gradient(135deg,#dffbe7,#a4e9c1);">🗓️</div>
            <div>
                <div style="font-weight:800;color:#4f9a6f;margin-bottom:4px;">日程场景</div>
                <div>{tips[2]}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)

st.divider()
btn_text = "🙈 隐藏已保存日程" if st.session_state.get("show_schedule_list") else "📋 查看已保存日程"
st.button(btn_text, on_click=toggle_schedule_view)

if st.session_state.get("show_schedule_list"):
    st.markdown('<div class="ios-card">', unsafe_allow_html=True)
    st.markdown("""
    <h4 style="margin-bottom:10px;">
        <span class="ios-icon-pill icon-green">📁</span>
        已保存日程
    </h4>
    """, unsafe_allow_html=True)
    if st.session_state.get("schedule_store", {}):
        for d, s in st.session_state["schedule_store"].items():
            st.write(f"💜 {d}：{s if s else '无安排'}")
    else:
        st.write("还没有保存日程哦～")
    st.markdown("</div>", unsafe_allow_html=True)

# 底部署名
st.markdown('<div class="footer-text">北京中学高一（八）班 衡嘉格</div>', unsafe_allow_html=True)
