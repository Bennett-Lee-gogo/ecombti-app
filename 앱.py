import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
import io

# =========================================================
# 기본 설정 & 스타일
# =========================================================
st.set_page_config(page_title="경제 MBTI 테스트 & 소비 분석", layout="centered")

st.markdown("""
<style>
body {
    background-color: #f5f7fa;
    font-family: -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", system-ui, sans-serif;
}
.main > div {
    padding-top: 10px;
}
.result-card {
    background: linear-gradient(135deg, #e0f2ff, #ffffff);
    padding: 20px 22px;
    border-radius: 16px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.06);
    margin-top: 14px;
}
.section-box {
    background-color: #ffffff;
    padding: 18px 20px;
    border-radius: 12px;
    box-shadow: 0 1px 6px rgba(0,0,0,0.05);
    margin-top: 16px;
}
.summary-box {
    background-color: #f0f4ff;
    border-radius: 12px;
    padding: 14px 16px;
    margin-top: 8px;
    font-size: 14px;
}
.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    background-color: #e3f2fd;
    color: #1565c0;
    font-size: 12px;
    margin-bottom: 4px;
}
.mbti-chip {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 999px;
    background-color: #1565c0;
    color: #ffffff;
    font-weight: 600;
    font-size: 13px;
    margin-bottom: 8px;
}
</style>
""", unsafe_allow_html=True)

st.title("💰 경제 MBTI 테스트 & 소비 분석")

st.caption("당신의 소비·절약·투자 성향을 MBTI처럼 네 가지 축으로 분석하고, "
           "카드 소비 CSV까지 업로드해서 실제 소비 패턴과 비교해볼 수 있어요.")

# =========================================================
# MBTI 설명 데이터
# =========================================================
mbti_data = {
    "SAJD": {
        "성향": "절약적이며 안정성을 중시하고, 계획적으로 행동하며 독립적인 판단을 선호합니다.",
        "소비": "소비를 철저히 계획하며 충동구매는 거의 하지 않습니다.",
        "절약": "예산을 세밀하게 관리하고, 저축 목표를 꾸준히 지켜 나갑니다.",
        "투자": "위험을 피하면서도 안정적인 소액 투자로 재산을 불립니다.",
        "추천": "자동저축을 설정하고 장기 재정 계획을 꾸준히 유지하는 것이 좋습니다."
    },
    "SAJI":{
        "성향":"절약적이고 안정성을 중요시하며, 계획적이지만 주변의 의견을 신중히 참고합니다.",
        "소비":"소비를 계획적으로 하지만 친구나 가족의 조언을 고려합니다.",
        "절약":"예산을 세우고 절약을 실천하되, 타인의 추천을 참고해 조정합니다.",
        "투자":"안정적인 투자를 선호하며, 신뢰할 수 있는 주변 정보를 활용합니다.",
        "추천":"예산 관리와 비상금 확보를 병행하고, 신중한 투자로 자산을 관리하는 것이 좋습니다."
    },
    "SAPD":{
        "성향":"절약적이면서도 안정성을 추구하지만, 즉흥적인 결정을 내리는 독립적인 성향을 가집니다.",
        "소비":"평소에는 계획적으로 소비하지만, 필요에 따라 즉흥적인 결정을 내리기도 합니다.",
        "절약":"기본적으로 저축 중심의 생활을 유지하며, 상황에 따라 계획을 조정합니다.",
        "투자":"안정적인 소액 투자 위주로 하되, 새로운 시도를 하는 편입니다.",
        "추천":"자동저축으로 기본을 다지고, 위험이 낮은 소액 투자 실험을 병행하면 좋습니다."
    },
    "SAPI":{
        "성향":"절약을 중시하지만 즉흥적인 면이 있고, 주변의 사회적 영향을 쉽게 받습니다.",
        "소비":"즉흥적인 소비를 하기도 하며, 친구나 지인의 의견을 자주 반영합니다.",
        "절약":"필요에 따라 저축을 조정하고, 주변의 조언이나 정보를 참고합니다.",
        "투자":"소액으로 안전하게 투자하면서, 주변의 추천을 받아 새로운 투자도 시도합니다.",
        "추천":"소액 투자 실험을 하면서 예산을 꾸준히 점검하는 것이 좋습니다."
    },
    "SRJD":{
        "성향":"절약적이지만 모험을 두려워하지 않으며, 철저한 계획 아래 독립적으로 판단합니다.",
        "소비":"소비는 계획적으로 하지만 투자에서는 모험적인 선택을 감수합니다.",
        "절약":"꾸준히 저축을 유지하면서도, 기회가 올 때는 과감히 투자합니다.",
        "투자":"안정적인 자산 관리와 도전적인 투자 방식을 병행합니다.",
        "추천":"장기 재정 계획을 세우되, 리스크 관리 전략을 함께 마련하는 것이 좋습니다."
    },
    "SRJI":{
        "성향":"절약적이지만 모험심이 있으며, 계획적으로 움직이되 사회적 정보에 관심이 많습니다.",
        "소비":"소비는 계획적으로 하면서도 주변의 추천이나 트렌드를 반영합니다.",
        "절약":"저축을 중심으로 하되, 신뢰할 만한 정보를 참고해 효율적으로 관리합니다.",
        "투자":"모험적인 투자에도 관심을 가지며, 사회적 네트워크를 통해 정보를 얻습니다.",
        "추천":"리스크를 관리하면서도 소액으로 새로운 투자에 도전하는 것이 좋습니다."
    },
    "SRPD":{
        "성향":"절약적인 기반을 두고 있으나 모험과 즉흥성을 즐기며 독립적으로 재정을 관리합니다.",
        "소비":"즉흥적으로 소비하지만 기회를 포착하는 능력이 뛰어납니다.",
        "절약":"기본적인 저축을 유지하면서 상황에 따라 조정합니다.",
        "투자":"적극적이고 모험적인 투자를 즐기며, 스스로 판단합니다.",
        "추천":"소액 투자 실험을 시도하고, 소비 및 투자 내역을 기록하는 습관을 들이는 것이 좋습니다."
    },
    "SRPI":{
        "성향":"절약을 중시하지만 모험과 즉흥성을 즐기며, 사회적 영향에 민감합니다.",
        "소비":"즉흥적으로 소비하는 경향이 있으며, 친구나 주변 사람들의 영향을 자주 받습니다.",
        "절약":"필요할 때 저축을 조정하고, 주변의 조언을 참고하여 결정을 내립니다.",
        "투자":"적극적이고 모험적인 투자를 즐기며, 주변의 추천을 참고해 결정합니다.",
        "추천":"소액 투자 실험을 하면서 지출을 기록하고 관리 습관을 들이면 좋습니다."
    },
    "CAJD":{
        "성향":"소비 성향이 있으나 안정성과 계획성을 중요하게 여기며, 독립적으로 판단합니다.",
        "소비":"필요한 부분에만 소비하며 충동구매를 최소화합니다.",
        "절약":"저축보다 필요 지출을 우선하지만 전체적인 재정 균형을 유지합니다.",
        "투자":"위험이 낮은 안정적인 소액 투자로 자산을 관리합니다.",
        "추천":"예산을 관리하고 자동저축을 병행하면서 소액 투자로 균형을 잡는 것이 좋습니다."
    },
    "CAJI":{
        "성향":"소비를 즐기지만 안정성과 계획을 중시하며, 주변 의견을 신중히 고려합니다.",
        "소비":"소비를 계획적으로 하되 주변의 조언을 반영합니다.",
        "절약":"저축은 필요할 때 조정하며, 무리하지 않는 수준에서 관리합니다.",
        "투자":"안정적인 소액 투자 위주로 하고, 주변의 추천을 참고합니다.",
        "추천":"예산을 관리하며 안전한 투자를 중심으로 자산을 유지하는 것이 좋습니다."
    },
    "CAPD":{
        "성향":"소비 성향이 강하지만 안정성을 추구하며, 즉흥적이면서도 독립적인 판단을 내립니다.",
        "소비":"즉흥적으로 소비하되 어느 정도 계획을 반영합니다.",
        "절약":"필요에 따라 저축 계획을 조정합니다.",
        "투자":"안정적인 소액 투자를 선호합니다.",
        "추천":"소비 내역을 기록하고, 소액 투자를 병행해 재정 균형을 맞추는 것이 좋습니다."
    },
    "CAPI":{
        "성향":"소비를 즐기며 안정성을 중시하지만 즉흥적인 면이 있고, 사회적 영향을 받습니다.",
        "소비":"즉흥적인 소비를 자주 하며 친구나 사회적 트렌드에 영향을 받습니다.",
        "절약":"필요할 때만 저축을 조정하고, 주변의 의견을 참고합니다.",
        "투자":"안정적인 소액 투자를 선호하며 주변의 정보를 활용합니다.",
        "추천":"소비 기록을 남기며 소액 투자 실험으로 재정 감각을 키우는 것이 좋습니다."
    },
    "CRJD":{
        "성향":"소비를 즐기지만 계획적으로 행동하며, 모험적인 투자에 관심이 많고 독립적입니다.",
        "소비":"계획적으로 소비하면서도 새로운 투자 기회를 놓치지 않습니다.",
        "절약":"저축보다는 기회 투자를 중시하며 자산을 적극적으로 운용합니다.",
        "투자":"적극적이고 모험적인 투자를 즐기며 스스로 판단합니다.",
        "추천":"리스크를 철저히 관리하고 장기적인 재정 계획을 세우는 것이 좋습니다."
    },
    "CRJI":{
        "성향":"소비를 즐기고 모험을 좋아하지만 계획적으로 움직이며, 사회적 정보를 중시합니다.",
        "소비":"계획적으로 소비하면서도 주변의 추천과 트렌드를 반영합니다.",
        "절약":"저축보다 투자 기회를 우선시하지만 기본적인 재정 관리는 유지합니다.",
        "투자":"적극적이고 모험적인 투자를 선호하며 사회적 네트워크를 통한 정보를 활용합니다.",
        "추천":"리스크 관리 능력을 키우고, 소액으로 새로운 투자 경험을 쌓는 것이 좋습니다."
    },
    "CRPD":{
        "성향":"소비를 즐기며 모험적이고 즉흥적인 결정을 내리는 독립적인 성향을 가집니다.",
        "소비":"즉흥적으로 소비하고, 기회가 있을 때 빠르게 움직입니다.",
        "절약":"저축은 필요할 때만 조정하며, 자유롭게 재정을 운용합니다.",
        "투자":"적극적이고 모험적인 투자로 높은 수익을 추구합니다.",
        "추천":"소액 투자 실험을 하면서 지출 내역을 꾸준히 기록하는 것이 좋습니다."
    },
    "CRPI":{
        "성향":"소비를 즐기고 즉흥적이며, 모험적인 투자를 좋아하고 사회적 영향에 민감합니다.",
        "소비":"즉흥적인 소비를 자주 하고, 친구나 사회적 분위기에 따라 결정합니다.",
        "절약":"저축은 필요할 때만 조정하며 유연하게 대처합니다.",
        "투자":"적극적이고 모험적인 투자를 즐기며 주변의 추천을 참고합니다.",
        "추천":"소액 투자 실험을 하면서 지출을 꼼꼼히 기록하고 관리하는 습관을 들이면 좋습니다."
    },
}

mbti_label = {
    "SAJD":"절약왕 (SAJD형)",
    "SAJI":"신중한 계획러 (SAJI형)",
    "SAPD":"실험적 절약가 (SAPD형)",
    "SAPI":"즉흥 절약러 (SAPI형)",
    "SRJD":"전략형 투자자 (SRJD형)",
    "SRJI":"도전형 플래너 (SRJI형)",
    "SRPD":"독립형 리스크테이커 (SRPD형)",
    "SRPI":"사회적 투자자 (SRPI형)",
    "CAJD":"계획적 소비자 (CAJD형)",
    "CAJI":"신중한 소비자 (CAJI형)",
    "CAPD":"자유 소비자 (CAPD형)",
    "CAPI":"소통형 소비자 (CAPI형)",
    "CRJD":"야망 투자자 (CRJD형)",
    "CRJI":"트렌드 투자자 (CRJI형)",
    "CRPD":"모험적 소비가 (CRPD형)",
    "CRPI":"자유로운 투자자 (CRPI형)",
}

# =========================================================
# 질문 리스트
# =========================================================
QUESTIONS = [
    # 절약/소비 (S/C)
    "쇼핑할 때 충동구매를 자주 하는 편이다.",
    "필요 없는 물건이라도 세일하면 사는 편이다.",
    "매달 예산을 계획하고 지키는 편이다.",
    "급여가 들어오면 저축부터 하는 편이다.",
    # 안정/모험 (A/R)
    "투자보다는 저축이 더 낫다고 생각하는 편이다.",
    "재테크 기회가 있으면 위험을 감수하고 도전하는 편이다.",
    "신용카드보다 체크카드를 선호하는 편이다.",
    "장기적인 재무 계획을 세우고 실천하는 편이다.",
    # 계획/즉흥 (J/P)
    "지출 계획을 세우지 않고 즉흥적으로 소비하는 편이다.",
    "계획 없이 투자/지출을 잘 하지 않는 편이다.",
    "충동적 소비보다 계획된 지출을 선호하는 편이다.",
    "예상치 못한 지출에도 쉽게 대응하는 편이다.",
    # 독립/사회 (D/I)
    "재무 결정을 스스로 판단하는 편이다.",
    "친구, SNS, 광고 등 외부 의견에 영향을 많이 받는 편이다.",
    "주변의 추천보다 스스로 정보를 찾아 판단하는 편이다.",
    "외부의 의견이나 유행에 따라 소비/투자를 결정하는 편이다."
]
CHOICES = ["전혀 아니다", "아니다", "보통이다", "그렇다", "매우 그렇다"]

# =========================================================
# 세션 상태
# =========================================================
if "idx" not in st.session_state:
    st.session_state.idx = 0
if "answers" not in st.session_state:
    st.session_state.answers = []
if "finished" not in st.session_state:
    st.session_state.finished = False

# =========================================================
# 소비 추천 계산
# =========================================================
TARGET_CATS = ["식비", "디저트/카페", "쇼핑", "교통비", "여가", "기타"]
BASE_RECO = {"식비":30, "디저트/카페":12, "쇼핑":28, "교통비":10, "여가":15, "기타":5}

def derive_reco(S, A, J, D):
    rec = dict(BASE_RECO)
    lean_sc = (S*2-100)/100
    lean_ar = (A*2-100)/100
    lean_jp = (J*2-100)/100
    lean_di = (D*2-100)/100

    rec["식비"] += 6*lean_sc + 3*lean_ar + 2*lean_jp + 2*lean_di
    rec["교통비"] += 2*lean_sc + 1*lean_ar + 1*lean_jp
    rec["쇼핑"] += -6*lean_sc - 2*lean_ar - 1*lean_jp - 1*lean_di
    rec["디저트/카페"] += -3*lean_sc - 2*lean_jp - 1.5*lean_di
    rec["여가"] += -4*lean_sc - 3*lean_ar - 2*lean_jp - 2*lean_di

    clipped = {k: max(0, v) for k, v in rec.items()}
    s = sum(clipped.values())
    return {k: (v/s)*100 for k, v in clipped.items()}

def map_cat(x):
    x = str(x).strip()
    if x in TARGET_CATS:
        return x
    if x == "커피/디저트":
        return "디저트/카페"
    if x == "교통":
        return "교통비"
    if x == "여가/문화":
        return "여가"
    return "기타"

# =========================================================
# 투자 포트폴리오 추천 함수
# =========================================================
def portfolio_recommendation(S, A, J, D):
    port = {
        "주식": 25,
        "ETF": 25,
        "채권": 20,
        "예금": 20,
        "펀드": 10
    }
    lean_sc = (S*2-100)/100
    lean_ar = (A*2-100)/100
    lean_jp = (J*2-100)/100
    lean_di = (D*2-100)/100

    port["주식"] += -8*lean_sc - 6*lean_ar + 5*lean_di
    port["ETF"] += 3*lean_jp + 4*lean_di
    port["채권"] += 7*lean_sc + 6*lean_ar
    port["예금"] += 5*lean_sc + 5*lean_ar
    port["펀드"] += 4*lean_jp - 2*lean_di

    clipped = {k: max(0, v) for k, v in port.items()}
    total = sum(clipped.values())
    return {k: round((v/total)*100, 1) for k, v in clipped.items()}

# =========================================================
# 투자 reasoning 함수
# =========================================================
def portfolio_reasoning(S, A, J, D, portfolio):
    reasons = []

    if S >= 50:
        reasons.append(
            "- 절약(S) 점수가 높아 **리스크 회피·원금 보전**을 원하는 성향입니다. "
            "따라서 채권·예금 비중이 높게 설정되었습니다."
        )
    else:
        reasons.append(
            "- 소비(C) 성향이 높아 **유동성·즉시 거래 가능성**을 중요하게 여깁니다. "
            "ETF·주식 비중이 조금 더 커졌습니다."
        )

    if A >= 50:
        reasons.append(
            "- 안정(A) 성향이 강하여 **손실 최소화·예측 가능한 수익**을 선호합니다. "
            "그래서 안전자산(채권·예금) 비중이 강화되었습니다."
        )
    else:
        reasons.append(
            "- 모험(R) 성향이 강하여 **성장성·고수익 가능성**을 선호합니다. "
            "주식·ETF 비중이 확대되었습니다."
        )

    if J >= 50:
        reasons.append(
            "- 계획(J) 성향이 높기 때문에 **장기 투자·규칙적 납입·분산투자**가 잘 맞습니다. "
            "ETF·채권·펀드 비중이 자연스럽게 증가합니다."
        )
    else:
        reasons.append(
            "- 즉흥(P) 성향으로 인해 **빠른 시장 대응·단기 매매**에 유리합니다. "
            "ETF·주식 비중이 더 잘 맞습니다."
        )

    if D >= 50:
        reasons.append(
            "- 독립(D) 점수가 높아 **스스로 공부하고 판단하는 능력**이 뛰어납니다. "
            "그래서 개별 주식·테마 ETF 같은 직접 관리형 자산 비중이 조금 더 커졌습니다."
        )
    else:
        reasons.append(
            "- 사회(I) 성향이 커서 **전문가·지인 조언**을 신뢰하는 편입니다. "
            "따라서 펀드 등 전문가 운용 자산 비중이 증가했습니다."
        )

    sorted_port = sorted(portfolio.items(), key=lambda x: x[1], reverse=True)
    top1, top2 = sorted_port[0], sorted_port[1]

    summary = "### 📘 투자 포트폴리오 추천 이유\n" + "\n".join(reasons)
    summary += (
        f"\n\n➡️ 현재 추천 포트폴리오에서 가장 큰 비중은 **{top1[0]}({top1[1]}%)**, "
        f"두 번째는 **{top2[0]}({top2[1]}%)** 입니다.\n"
        "당신의 경제 MBTI 성향과 장기적으로 스트레스 없이 유지할 수 있는 투자 패턴을 기반으로 계산되었습니다."
    )
    return summary

# =========================================================
# STEP 1: 질문 UI (한 문제씩)
# =========================================================
total_q = len(QUESTIONS)

if not st.session_state.finished:
    idx = st.session_state.idx

    st.markdown("<div class='section-box'>", unsafe_allow_html=True)
    st.subheader("1. 경제 MBTI 테스트")

    progress = (idx) / total_q
    st.progress(progress)

    st.write(f"**질문 {idx+1} / {total_q}**")
    st.write(QUESTIONS[idx])

    ans = st.radio("당신의 선택", CHOICES, key=f"q{idx}", index=2)

    col_prev, col_next = st.columns([1, 2])
    with col_next:
        if st.button("다음 질문"):
            st.session_state.answers.append(CHOICES.index(ans))
            st.session_state.idx += 1
            if st.session_state.idx >= total_q:
                st.session_state.finished = True
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

# =========================================================
# STEP 2: MBTI 결과 + 성향 + 투자 포트폴리오
# =========================================================
if st.session_state.finished and len(st.session_state.answers) == len(QUESTIONS):
    scores = st.session_state.answers

    def conv(arr):
        return (np.mean(arr) / 4) * 100

    def rev(x):
        return 4 - x

    S_items = [rev(scores[0]), rev(scores[1]), scores[2], scores[3]]
    A_items = [scores[4], rev(scores[5]), scores[6], scores[7]]
    J_items = [rev(scores[8]), scores[9], scores[10], rev(scores[11])]
    D_items = [scores[12], rev(scores[13]), scores[14], rev(scores[15])]

    S_strength = conv(S_items)
    A_strength = conv(A_items)
    J_strength = conv(J_items)
    D_strength = conv(D_items)

    mbti_code = (
        ("S" if S_strength >= 50 else "C") +
        ("A" if A_strength >= 50 else "R") +
        ("J" if J_strength >= 50 else "P") +
        ("D" if D_strength >= 50 else "I")
    )

    st.markdown("<div class='section-box'>", unsafe_allow_html=True)
    st.subheader("2. 경제 MBTI 결과")

    st.markdown(
        f"<div class='mbti-chip'>나의 경제 MBTI: {mbti_code}</div>",
        unsafe_allow_html=True
    )
    st.write(f"**유형 이름:** {mbti_label.get(mbti_code, '')}")

    info = mbti_data.get(mbti_code)
    if info:
        st.markdown(
            f"""
            <div class="result-card" style="color: black;">
                <div class="badge">MBTI 상세 설명</div>
                <p><b>✅ 전반적 성향</b><br>{info['성향']}</p>
                <p><b>🧺 소비 스타일</b><br>{info['소비']}</p>
                <p><b>💾 저축 스타일</b><br>{info['절약']}</p>
                <p><b>📈 투자 스타일</b><br>{info['투자']}</p>
                <p><b>✨ 추천 전략</b><br>{info['추천']}</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    # 투자 포트폴리오
    st.markdown("### 3. 추천 투자 포트폴리오")

    portfolio = portfolio_recommendation(S_strength, A_strength, J_strength, D_strength)

    # 도넛 차트 (라벨은 차트 위에 표시 X, 툴팁만)
    port_df = pd.DataFrame({
        "자산": list(portfolio.keys()),
        "비중": list(portfolio.values())
    })

    pie = (
        alt.Chart(port_df)
        .mark_arc(innerRadius=60)
        .encode(
            theta="비중:Q",
            color="자산:N",
            tooltip=["자산", "비중"]
        )
        .properties(height=300)
    )

    st.altair_chart(pie, use_container_width=True)

    # 그래프 아래 텍스트로 비중 표시
    st.markdown("#### 📊 자산 비중 (% 기준)")
    cols = st.columns(3)
    items = list(portfolio.items())
    for i, (asset, val) in enumerate(items):
        with cols[i % 3]:
            st.write(f"- **{asset}**: {val}%")

    # 자연어 설명
    st.markdown(portfolio_reasoning(S_strength, A_strength, J_strength, D_strength, portfolio))

    # 다시 테스트하기 버튼
    if st.button("🔁 다시 테스트하기"):
        st.session_state.idx = 0
        st.session_state.answers = []
        st.session_state.finished = False
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

    # =========================================================
    # STEP 3: 카드 소비 CSV 업로드 분석
    # =========================================================
    st.markdown("<div class='section-box'>", unsafe_allow_html=True)
    st.subheader("4. 카드 소비 CSV 업로드 및 패턴 분석")
    st.caption("열 구조 예시: date, merchant, amount, category, subcategory")

    uploaded = st.file_uploader("CSV 업로드", type=["csv"])

    if uploaded is not None:
        # 인코딩 처리
        try:
            df = pd.read_csv(uploaded, encoding="cp949")
        except UnicodeDecodeError:
            try:
                df = pd.read_csv(uploaded, encoding="euc-kr")
            except UnicodeDecodeError:
                df = pd.read_csv(uploaded, encoding="utf-8", errors="replace")

        st.write("업로드 데이터 미리보기")
        st.dataframe(df.head())

        amount_col = next((c for c in ["amount", "AMOUNT", "금액"] if c in df.columns), None)
        cat_col = next((c for c in ["category", "카테고리"] if c in df.columns), None)

        if amount_col is None or cat_col is None:
            st.error("amount 또는 category 컬럼을 찾을 수 없습니다.")
        else:
            df["cat"] = df[cat_col].apply(map_cat)
            bucket = {c: 0.0 for c in TARGET_CATS}

            for _, row in df.iterrows():
                try:
                    bucket[row["cat"]] += float(row[amount_col])
                except (TypeError, ValueError):
                    continue

            total = sum(bucket.values())

            if total <= 0:
                st.error("유효한 금액 데이터가 없습니다.")
            else:
                reco = derive_reco(S_strength, A_strength, J_strength, D_strength)

                # 이진 탐색으로 scale factor 찾기
                def can_scale(f):
                    scaled_total = sum((reco[c] / 100) * f for c in TARGET_CATS)
                    return scaled_total <= total

                lo, hi, best = 0.0, total, 0.0
                for _ in range(40):
                    mid = (lo + hi) / 2
                    if can_scale(mid):
                        best = mid
                        lo = mid
                    else:
                        hi = mid

                rows = []
                for cat in TARGET_CATS:
                    actual_pct = (bucket[cat] / total) * 100 if total > 0 else 0
                    rec_pct = reco[cat]
                    rows.append({
                        "카테고리": cat,
                        "실제 비율(%)": round(actual_pct, 2),
                        "추천 비율(%)": round(rec_pct, 2),
                        "실제 금액(원)": int(round(bucket[cat])),
                        "추천 금액(원)": int(round((rec_pct / 100) * best)),
                        "차이(%)": round(actual_pct - rec_pct, 2)
                    })


                result_df = pd.DataFrame(rows)

                # 일치도, 과다/과소 카테고리
                avg_abs = result_df["차이(%)"].abs().mean()
                trend_score = int(max(0, min(100, round(100 - avg_abs * 2))))

                over_row = result_df.iloc[result_df["차이(%)"].idxmax()]
                under_row = result_df.iloc[result_df["차이(%)"].idxmin()]

                summary = (
                    f"전체적으로 추천 비율과 실제 소비의 일치도는 약 {trend_score}점(100점 만점 기준)입니다. "
                    f"가장 지출 비율이 높은 카테고리는 '{over_row['카테고리']}'로, 추천 대비 {over_row['차이(%)']:+.1f}%p만큼 "
                    f"{'더' if over_row['차이(%)'] > 0 else '덜'} 사용하고 있습니다. "
                    f"반대로 '{under_row['카테고리']}' 카테고리는 추천 비율에 비해 {under_row['차이(%)']:+.1f}%p만큼 "
                    f"{'적게' if under_row['차이(%)'] < 0 else '많이'} 사용하고 있습니다. "
                    f"{mbti_label.get(mbti_code, '이 유형')} 특성을 고려하면, "
                    f"'{over_row['카테고리']}' 지출을 한 번 정리해 보고, "
                    f"'{under_row['카테고리']}' 항목에는 여유가 허락하는 선에서 예산을 조금 더 배분해 보아도 좋겠습니다."
                )

                st.markdown(
                    f"<div class='summary-box'><b>소비 패턴 요약</b><br>{summary}</div>",
                    unsafe_allow_html=True,
                )

                st.write(f"총 지출 금액: {int(total):,}원")
                st.write(f"MBTI 추천 비율을 적용했을 때 기준이 되는 예산(scale): 약 {best:,.0f}원")

                # 차트 (실제 vs 추천) - 비율 + 금액 툴팁 추가
                chart_rows = []
                for r in rows:
                    chart_rows.append({
                        "카테고리": r["카테고리"],
                        "구분": "실제",
                        "비율(%)": r["실제 비율(%)"],
                        "금액(원)": f"{r['실제 금액(원)']:,}",
                    })
                    chart_rows.append({
                        "카테고리": r["카테고리"],
                        "구분": "추천",
                        "비율(%)": r["추천 비율(%)"],
                        "금액(원)": f"{r['추천 금액(원)']:,}",
                    })

                chart_df = pd.DataFrame(chart_rows)

                chart = (
                    alt.Chart(chart_df)
                    .mark_bar()
                    .encode(
                        x=alt.X("카테고리:N", title="카테고리"),
                        xOffset="구분:N",
                        y=alt.Y("비율(%)", title="비율(%)"),
                        color=alt.Color("구분:N", title="구분"),
                        tooltip=["카테고리", "구분", "비율(%)", "금액(원)"]
                    )
                    .properties(height=320)
                )
                st.altair_chart(chart, use_container_width=True)

                st.write("상세 지출 비교표")

                display_df = result_df.copy()
                for col in ["실제 금액(원)", "추천 금액(원)"]:
                    display_df[col] = display_df[col].apply(lambda x: f"{int(x):,}")

                st.dataframe(display_df)


                # CSV 다운로드
                buf = io.StringIO()
                result_df.to_csv(buf, index=False, encoding="utf-8-sig")
                st.download_button(
                    "분석 결과 CSV 다운로드",
                    data=buf.getvalue(),
                    file_name="economy_mbti_analysis.csv",
                    mime="text/csv"
                )

    st.markdown("</div>", unsafe_allow_html=True)