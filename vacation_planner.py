import json
from pathlib import Path
from datetime import time
import streamlit as st

# =====================================
# 계획표 - Streamlit 웹 버전
# =====================================

st.set_page_config(
    page_title="계획표",
    layout="wide",
)

FILE_NAME = Path(__file__).with_name("vacation_data.json")

DAYS = [
    "월요일", "화요일", "수요일",
    "목요일", "금요일", "토요일", "일요일"
]

def make_default_data():
    data = {}
    for day in DAYS:
        data[day] = [
            {"time": "10:00", "activity": "기상", "done": False},
            {"time": "11:00", "activity": "게임", "done": False},
            {"time": "12:00", "activity": "점심 식사", "done": False},
            {"time": "13:00", "activity": "편집연습 및 메이플스토리", "done": False},
            {"time": "18:00", "activity": "저녁 식사", "done": False},
            {"time": "19:00", "activity": "치지직보기+게임", "done": False},
            {"time": "2:00", "activity": "수면", "done": False},
        ]
    return data

def load_data():
    if FILE_NAME.exists():
        try:
            with FILE_NAME.open("r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("JSON 최상위 데이터는 객체여야 합니다.")
            for day in DAYS:
                if not isinstance(data.get(day), list):
                    data[day] = []
                # 예전 JSON과 호환되도록 필수 항목 보정
                cleaned = []
                for item in data[day]:
                    if isinstance(item, dict):
                        cleaned.append({
                            "time": str(item.get("time", "09:00")),
                            "activity": str(item.get("activity", item.get("subject", ""))),
                            "done": bool(item.get("done", False)),
                        })
                data[day] = cleaned
            return data
        except (OSError, json.JSONDecodeError, ValueError):
            st.warning("저장된 JSON 파일을 읽지 못해 기본 시간표를 불러왔습니다.")
    return make_default_data()

def save_data():
    try:
        with FILE_NAME.open("w", encoding="utf-8") as f:
            json.dump(st.session_state.schedule_data, f, ensure_ascii=False, indent=4)
        st.session_state.save_message = "변경 내용이 저장되었습니다."
    except OSError:
        st.session_state.save_message = "파일 저장에 실패했습니다."

if "schedule_data" not in st.session_state:
    st.session_state.schedule_data = load_data()
if "selected_day" not in st.session_state:
    st.session_state.selected_day = "월요일"
if "save_message" not in st.session_state:
    st.session_state.save_message = ""

def set_done(day, index, widget_key):
    st.session_state.schedule_data[day][index]["done"] = bool(st.session_state[widget_key])
    save_data()

# -------------------------------------
# 디자인
# -------------------------------------
st.markdown("""
<style>
.stApp { background: #5fedc2; }
.block-container { max-width: 700px; padding-top: 1.5rem; padding-bottom: 3rem; }
.hero {
    background: "#a8329c";
    color: white; padding: 27px 30px; border-radius: 18px;
    margin-bottom: 22px; box-shadow: 0 8px 24px rgba(124,58,237,.16);
}
.hero h1 { color: white; font-size: 29px; margin: 0 0 5px 0; }
.hero p { color: #000; margin: 0; letter-spacing: 2px; font-size: 12px; }
.section-card {
    background: white; border: 1px solid red; border-radius: 16px;
    padding: 18px 20px; margin: 10px 0;
}
.small-muted { color: blue; font-size: 13px; }
div.stButton > button {
    border-radius: 10px; font-weight: 650; min-height: 42px;
}
[data-testid="stMetricValue"] { color: red; }
</style>
<div class="hero">
  <h1>방학 계획표</h1>
  <p>vacation planner</p>
</div>
""", unsafe_allow_html=True)

# -------------------------------------
# 요일 선택
# -------------------------------------
st.markdown("요일 선택")
day_cols = st.columns(7)
for i, day_name in enumerate(DAYS):
    with day_cols[i]:
        if st.button(
            day_name[:1],
            key=f"day_{i}",
            type="primary" if st.session_state.selected_day == day_name else "secondary",
            use_container_width=True,
        ):
            st.session_state.selected_day = day_name
            st.rerun()

day = st.session_state.selected_day
items = st.session_state.schedule_data[day]
items.sort(key=lambda x: x.get("time", "00:00"))

# -------------------------------------
# 달성률
# -------------------------------------
total = len(items)
completed = sum(1 for item in items if item.get("done", False))
rate = int(completed / total * 100) if total else 0

st.markdown(f"### 💜 {day} 시간표")
with st.container(border=True):
    metric_cols = st.columns([2, 1, 1])
    metric_cols[0].metric("오늘의 계획 달성률", f"{rate}%")
    metric_cols[1].metric("완료", f"{completed}개")
    metric_cols[2].metric("전체 일정", f"{total}개")
    st.progress(rate / 100 if total else 0)
    st.caption(f"{completed} / {total}개 일정 완료")

# -------------------------------------
# 시간표 표 및 완료 체크
# -------------------------------------
st.markdown("시간표 및 체크리스트")
if not items:
    st.info("등록된 일정이 없습니다. 아래에서 새 일정을 추가해 주세요.")
else:
    header = st.columns([1.2, 4.2, 1.3])
    header[0].markdown("**시간**")
    header[1].markdown("**활동 내용**")
    header[2].markdown("**완료 여부**")
    for idx, item in enumerate(items):
        row = st.columns([1.2, 4.2, 1.3])
        row[0].write(item["time"])
        row[1].write(item["activity"])
        key = f"done_{day}_{idx}"
        if key not in st.session_state:
            st.session_state[key] = bool(item.get("done", False))
        row[2].checkbox(
            "완료",
            key=key,
            label_visibility="collapsed",
            on_change=set_done,
            args=(day, idx, key),
        )
        st.divider()

# -------------------------------------
# 일정 추가
# -------------------------------------
st.markdown("새로운 일정 추가")
with st.container(border=True):
    with st.form("add_schedule_form", clear_on_submit=True):
        c1, c2 = st.columns([1, 3])
        with c1:
            selected_time = st.time_input("시간", value=time(14, 0), step=300)
        with c2:
            activity = st.text_input("활동 내용", placeholder="예: 코딩하기")
        submitted = st.form_submit_button("일정 등록하기", use_container_width=True)
        if submitted:
            if not activity.strip():
                st.error("활동 내용을 입력해 주세요.")
            else:
                # 일정 추가로 정렬 순서가 바뀔 수 있어 기존 체크박스 위젯 상태 초기화
                for key in list(st.session_state.keys()):
                    if key.startswith(f"done_{day}_"):
                        del st.session_state[key]
                time_text = selected_time.strftime("%H:%M")
                st.session_state.schedule_data[day].append({
                    "time": time_text,
                    "activity": activity.strip(),
                    "done": False,
                })
                st.session_state.schedule_data[day].sort(key=lambda x: x["time"])
                save_data()
                st.success("일정이 추가되었습니다.")
                st.rerun()

# -------------------------------------
# 선택 일정 삭제
# -------------------------------------
st.markdown("일정 삭제")
if items:
    options = {
        f'{item["time"]} · {item["activity"]}': idx
        for idx, item in enumerate(items)
    }
    with st.form("delete_schedule_form"):
        selected_label = st.selectbox("삭제할 일정을 선택하세요", list(options.keys()))
        delete_submitted = st.form_submit_button("선택한 일정 삭제", use_container_width=True)
        if delete_submitted:
            delete_index = options[selected_label]
            removed = st.session_state.schedule_data[day].pop(delete_index)
            # 현재 요일의 완료 체크 위젯 상태를 초기화해 인덱스 충돌 방지
            for idx in range(len(items) + 1):
                st.session_state.pop(f"done_{day}_{idx}", None)
            save_data()
            st.success(f'「{removed["activity"]}」 일정이 삭제되었습니다.')
            st.rerun()

# -------------------------------------
# 저장 상태 / 데이터 안내
# -------------------------------------
if st.session_state.save_message:
    st.caption(f"{st.session_state.save_message}")

with st.expander("데이터 저장 안내"):
    st.write(       
        "앱의 내용이 초기화될 수 있습니다. "
    )
    if st.button("기본 시간표로 초기화"):
        st.session_state.schedule_data = make_default_data()
        for key in list(st.session_state.keys()):
            if key.startswith("done_"):
                del st.session_state[key]
        save_data()
        st.success("기본 시간표로 초기화했습니다.")
        st.rerun()
