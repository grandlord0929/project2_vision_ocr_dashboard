import os
import streamlit as st
import pandas as pd
import altair as alt

# 1. Page Configuration for Executive Reporting
st.set_page_config(
    page_title="멀티모달 OCR 분석 대시보드",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Executive Navy, White & Mint CSS Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Pretendard:wght@300;400;600;800&family=Outfit:wght@400;600;800&display=swap');
    
    /* Apply Pretendard/Outfit globally */
    * {
        font-family: 'Pretendard', -apple-system, sans-serif !important;
    }
    h1, h2, h3 {
        font-family: 'Outfit', 'Pretendard', sans-serif !important;
        font-weight: 800 !important;
    }
    
    /* Executive Deep Navy background and light text */
    .stApp {
        background-color: #0B1325;
        color: #E2E8F0;
    }
    
    /* Styled Sidebar */
    [data-testid="stSidebar"] {
        background-color: #080D1D !important;
        border-right: 1px solid rgba(6, 214, 160, 0.15) !important;
    }
    
    /* Custom container for glassmorphism metric card */
    .metric-card {
        background: #111E38;
        border: 1px solid rgba(6, 214, 160, 0.2);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
        text-align: center;
        transition: all 0.3s ease;
        margin-bottom: 15px;
    }
    .metric-card:hover {
        transform: translateY(-3px);
        border: 1px solid #06D6A0;
        box-shadow: 0 8px 30px rgba(6, 214, 160, 0.2);
    }
    .metric-title {
        font-size: 13px;
        font-weight: 600;
        color: #94A3B8;
        margin-bottom: 6px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .metric-value-mint {
        font-size: 36px;
        font-weight: 800;
        margin-bottom: 2px;
        color: #06D6A0;
        text-shadow: 0 0 10px rgba(6, 214, 160, 0.2);
    }
    .metric-value-white {
        font-size: 36px;
        font-weight: 800;
        margin-bottom: 2px;
        color: #FFFFFF;
    }
    .metric-value-teal {
        font-size: 36px;
        font-weight: 800;
        margin-bottom: 2px;
        color: #00B4D8;
    }
    .metric-desc {
        font-size: 11px;
        color: #64748B;
    }
    
    /* Styled Title Banner */
    .title-banner {
        background: linear-gradient(135deg, #0D1B2A 0%, #1B263B 100%);
        border: 1px solid rgba(6, 214, 160, 0.15);
        padding: 25px 35px;
        border-radius: 16px;
        margin-bottom: 30px;
    }
    .title-banner h1 {
        margin: 0;
        font-size: 32px;
        color: #FFFFFF !important;
        background: linear-gradient(to right, #FFFFFF 50%, #06D6A0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .title-banner p {
        margin: 6px 0 0 0;
        font-size: 14px;
        color: #94A3B8;
    }

    /* Card block container */
    .content-container {
        background: #111E38;
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 22px;
        margin-bottom: 24px;
    }
</style>
""", unsafe_allow_html=True)

# 3. Load Cleansed Dataset with Robust Path Fallback
base_dir = os.path.dirname(os.path.abspath(__file__))
local_path = os.path.join(base_dir, "ocr_cleaned_dataset.xlsx")
project_path = os.path.join(base_dir, "..", "data", "processed", "ocr_cleaned_dataset.xlsx")

if os.path.exists(local_path):
    dataset_path = local_path
else:
    dataset_path = project_path

@st.cache_data
def load_data():
    if not os.path.exists(dataset_path):
        st.error(f"⚠️ Cleaned dataset not found. Checked both local and project paths:\n1. {local_path}\n2. {project_path}\nPlease make sure the Excel file is present.")
        return None
    return pd.read_excel(dataset_path)

df = load_data()

if df is not None:
    # --- 4. SIDEBAR FILTERS (Executive Style) ---
    st.sidebar.markdown("""
    <div style="padding-top: 10px; margin-bottom: 20px;">
        <h2 style="color: #06D6A0; font-size: 20px; margin: 0; font-weight: 800;">📋 필터 제어 센터</h2>
        <p style="color: #64748B; font-size: 12px; margin: 4px 0 0 0;">임원 보고용 핵심 필터 설정</p>
    </div>
    <hr style="border-color: rgba(6, 214, 160, 0.15); margin-bottom: 20px;">
    """, unsafe_allow_html=True)

    # Filter 1: Document Type
    doc_type_mapping = {"전체": "전체", "receipt": "영수증", "survey": "설문지"}
    doc_type_options = ["전체", "receipt", "survey"]
    selected_doc_type_raw = st.sidebar.selectbox(
        "📂 문서 유형 선택",
        options=doc_type_options,
        format_func=lambda x: doc_type_mapping[x]
    )

    # Filter 2: Department/Store Name (Filtered by Selected Doc Type)
    if selected_doc_type_raw != "전체":
        dept_filtered_df = df[df["document_type"] == selected_doc_type_raw]
    else:
        dept_filtered_df = df

    available_depts = sorted(list(dept_filtered_df["cleaned_store_or_dept"].dropna().unique()))
    selected_dept = st.sidebar.selectbox(
        "🏢 매장/부서명 선택",
        options=["전체"] + available_depts
    )

    # Apply Sidebar Filters to Dataframe
    filtered_df = df.copy()
    if selected_doc_type_raw != "전체":
        filtered_df = filtered_df[filtered_df["document_type"] == selected_doc_type_raw]
    if selected_dept != "전체":
        filtered_df = filtered_df[filtered_df["cleaned_store_or_dept"] == selected_dept]

    # --- 5. TITLE BANNER ---
    st.markdown("""
    <div class="title-banner">
        <h1>📊 멀티모달 OCR 분석 대시보드</h1>
        <p>GBSA 기획조정실 실습프로젝트 2: 영수증 및 설문지 이미지 OCR 정제 및 분석 모니터링 시스템</p>
    </div>
    """, unsafe_allow_html=True)

    # --- 6. KPI METRICS CARDS ROW (4 Columns Horizontally) ---
    # Metrics Calculations
    total_docs = len(filtered_df)
    
    if total_docs > 0:
        total_imputed = filtered_df["is_imputed"].sum()
        imputed_rate = (total_imputed / total_docs) * 100
        
        raw_success_count = total_docs - total_imputed
        raw_success_rate = (raw_success_count / total_docs) * 100
        
        avg_confidence = filtered_df["confidence"].mean() * 100
    else:
        total_imputed = 0
        imputed_rate = 0.0
        raw_success_rate = 0.0
        avg_confidence = 0.0

    # 4-Column Horizontal Layout
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    
    with kpi1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">📂 총 분석 문서 수</div>
            <div class="metric-value-white">{total_docs} <span style="font-size:18px; font-weight:400; color:#94A3B8;">장</span></div>
            <div class="metric-desc">필터 적용 결과 반영</div>
        </div>
        """, unsafe_allow_html=True)
        
    with kpi2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">⚡ OCR 자동 추출 성공률</div>
            <div class="metric-value-mint">{raw_success_rate:.1f} <span style="font-size:18px; font-weight:400; color:#06D6A0;">%</span></div>
            <div class="metric-desc">무결점 추출 이미지 비율</div>
        </div>
        """, unsafe_allow_html=True)
        
    with kpi3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">🛠️ 결측치 보완 건수</div>
            <div class="metric-value-teal">{total_imputed} <span style="font-size:18px; font-weight:400; color:#00B4D8;">건</span></div>
            <div class="metric-desc">보완 조치 적용률 ({imputed_rate:.1f}%)</div>
        </div>
        """, unsafe_allow_html=True)
        
    with kpi4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">🎯 평균 인식 신뢰도</div>
            <div class="metric-value-mint">{avg_confidence:.1f} <span style="font-size:18px; font-weight:400; color:#06D6A0;">%</span></div>
            <div class="metric-desc">추출 엔진 신뢰값 평균</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # --- 7. CORE ANALYTICAL CHARTS ROW (Navy, White, Mint) ---
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.markdown('<div class="content-container">', unsafe_allow_html=True)
        st.markdown("<h3 style='color:#FFFFFF; margin-bottom:15px;'>🍩 영수증 카테고리별 지출 규모</h3>", unsafe_allow_html=True)
        
        receipt_df = filtered_df[filtered_df["document_type"] == "receipt"].copy()
        if len(receipt_df) > 0:
            category_totals = receipt_df.groupby("category", as_index=False)["cleaned_amount"].sum()
            
            # Altair Donut Chart with Mint-Navy Palette
            donut = alt.Chart(category_totals).mark_arc(innerRadius=65, stroke="#111E38", strokeWidth=2).encode(
                theta=alt.Theta(field="cleaned_amount", type="quantitative"),
                color=alt.Color(
                    field="category", 
                    type="nominal", 
                    scale=alt.Scale(range=["#06D6A0", "#00B4D8", "#4BA3C3", "#2C7DA0", "#1A5276"]), 
                    title="카테고리"
                ),
                tooltip=[
                    alt.Tooltip(field="category", type="nominal", title="카테고리"),
                    alt.Tooltip(field="cleaned_amount", type="quantitative", format=",d", title="총 지출(₩)")
                ]
            ).properties(
                height=300
            ).configure_legend(
                labelColor='#FFFFFF',
                titleColor='#FFFFFF'
            )
            
            st.altair_chart(donut, use_container_width=True)
        else:
            st.markdown("<p style='color:#64748B; text-align:center; padding:50px;'>선택된 필터 조건에 부합하는 영수증 데이터가 없습니다.</p>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="content-container">', unsafe_allow_html=True)
        st.markdown("<h3 style='color:#FFFFFF; margin-bottom:15px;'>📊 설문지 부서별 평균 만족도</h3>", unsafe_allow_html=True)
        
        survey_df = filtered_df[filtered_df["document_type"] == "survey"].copy()
        if len(survey_df) > 0:
            dept_scores = survey_df.groupby("cleaned_store_or_dept", as_index=False)["cleaned_satisfaction_score"].mean()
            
            # Altair Bar Chart with Mint styling
            bar = alt.Chart(dept_scores).mark_bar(
                cornerRadiusEnd=6,
                color="#06D6A0"
            ).encode(
                x=alt.X(field="cleaned_satisfaction_score", type="quantitative", title="만족도 평균 (1 ~ 5점)", scale=alt.Scale(domain=[0, 5])),
                y=alt.Y(field="cleaned_store_or_dept", type="nominal", sort="-x", title="부서명"),
                tooltip=[
                    alt.Tooltip(field="cleaned_store_or_dept", type="nominal", title="부서"),
                    alt.Tooltip(field="cleaned_satisfaction_score", type="quantitative", format=".2f", title="평균 만족도")
                ]
            ).properties(
                height=300
            )
            
            st.altair_chart(bar, use_container_width=True)
        else:
            st.markdown("<p style='color:#64748B; text-align:center; padding:50px;'>선택된 필터 조건에 부합하는 설문지 데이터가 없습니다.</p>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # --- 8. IMAGE RESOLUTION PERFORMANCE COMPARISON ---
    st.markdown('<div class="content-container">', unsafe_allow_html=True)
    st.markdown("<h3 style='color:#FFFFFF; margin-bottom:15px;'>📷 이미지 해상도 등급별 OCR 자동 추출 성공률 비교</h3>", unsafe_allow_html=True)
    
    if len(filtered_df) > 0:
        # Calculate success rate by resolution class
        res_stats = filtered_df.groupby("is_low_resolution", as_index=False).agg(
            total=("record_id", "count"),
            imputed=("is_imputed", "sum")
        )
        res_stats["success_count"] = res_stats["total"] - res_stats["imputed"]
        res_stats["success_rate"] = (res_stats["success_count"] / res_stats["total"]) * 100
        res_stats["해상도"] = res_stats["is_low_resolution"].map({True: "⚠️ 저해상도 이미지 (Low-Res)", False: "✨ 일반 이미지 (Normal)"})
        
        col_chart, col_metric = st.columns([2, 1])
        
        with col_chart:
            comp_bar = alt.Chart(res_stats).mark_bar(
                cornerRadiusEnd=6
            ).encode(
                x=alt.X(field="해상도", type="nominal", title=None, axis=alt.Axis(labelAngle=0)),
                y=alt.Y(field="success_rate", type="quantitative", title="OCR 자동 인식률 (%)", scale=alt.Scale(domain=[0, 100])),
                color=alt.Color(field="해상도", type="nominal", scale=alt.Scale(range=["#06D6A0", "#00B4D8"]), legend=None),
                tooltip=[
                    alt.Tooltip(field="해상도", type="nominal"),
                    alt.Tooltip(field="success_rate", type="quantitative", format=".2f", title="성공률(%)")
                ]
            ).properties(
                height=240
            )
            st.altair_chart(comp_bar, use_container_width=True)
            
        with col_metric:
            # Handle edge cases where one resolution class has 0 documents
            normal_rows = res_stats[res_stats["is_low_resolution"] == False]
            lowres_rows = res_stats[res_stats["is_low_resolution"] == True]
            
            normal_rate = normal_rows["success_rate"].values[0] if len(normal_rows) > 0 else 0.0
            lowres_rate = lowres_rows["success_rate"].values[0] if len(lowres_rows) > 0 else 0.0
            gap = normal_rate - lowres_rate
            
            st.markdown(f"""
            <div style="background: rgba(255, 255, 255, 0.02); padding: 18px; border-radius: 12px; border: 1px solid rgba(255, 255, 255, 0.05); height: 100%; display: flex; flex-direction: column; justify-content: center;">
                <p style="margin: 0; font-size: 13px; color: #94A3B8;">💡 해상도 인식 격차 분석</p>
                <h3 style="margin: 6px 0; font-size: 26px; color: #00B4D8;">{gap:.1f}%p 차이 발생</h3>
                <p style="margin: 0; font-size: 12px; line-height: 1.5; color: #64748B;">
                    일반 이미지의 자동 인식률은 <strong style="color:#06D6A0;">{normal_rate:.1f}%</strong>에 달하나, 
                    저해상도 영역에서는 성공률이 <strong style="color:#00B4D8;">{lowres_rate:.1f}%</strong>로 소폭 변동합니다.<br>
                    이는 고성능 Grayscale 및 Adaptive Contrast 전처리가 성공적으로 적용되었음을 대변합니다.
                </p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("<p style='color:#64748B; text-align:center; padding:30px;'>인식률 비교를 위한 데이터가 존재하지 않습니다.</p>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # --- 9. VERIFICATION QUEUE (Failures / Imputed Queue Table with Advanced Filtering) ---
    st.markdown('<div class="content-container">', unsafe_allow_html=True)
    st.markdown("<h3 style='color:#FFFFFF; margin-bottom:10px;'>🔍 OCR 검토 필요 대상 정밀 분석 (Verification Queue)</h3>", unsafe_allow_html=True)
    
    # Pre-filter: Only rows that were imputed/corrected
    review_base_df = filtered_df[filtered_df["is_imputed"] == True].copy()
    
    if len(review_base_df) > 0:
        # Mini control panel for table to fulfill "표는 너무 길지 않게 필터를 제공"
        col_t1, col_t2, col_t3 = st.columns([2, 1, 1])
        
        with col_t1:
            search_query = st.text_input("🔍 가맹점/부서명 및 수기메모 검색", placeholder="검색어를 입력해 주세요 (예: 확인필요, 한식 등)")
        
        with col_t2:
            impute_filter = st.selectbox(
                "🛠️ 결측 보완 항목 필터",
                options=["전체 보완건", "날짜 보완건", "금액 보완건", "설문 보완건", "메모 확인필요"]
            )
            
        with col_t3:
            max_rows = st.slider("📋 표시할 최대 행 수", min_value=5, max_value=25, value=10, step=5)
            
        # Apply filters to table
        table_df = review_base_df.copy()
        
        # Apply Search Input Filter
        if search_query:
            search_query_lower = search_query.lower()
            table_df = table_df[
                table_df["cleaned_store_or_dept"].astype(str).str.lower().str.contains(search_query_lower) |
                table_df["cleaned_note"].astype(str).str.lower().str.contains(search_query_lower) |
                table_df["category"].astype(str).str.lower().str.contains(search_query_lower)
            ]
            
        # Apply Impute Filter Choice
        if impute_filter == "날짜 보완건":
            table_df = table_df[table_df["date_imputed"] == True]
        elif impute_filter == "금액 보완건":
            table_df = table_df[table_df["amount_imputed"] == True]
        elif impute_filter == "설문 보완건":
            table_df = table_df[table_df["scores_imputed"] == True]
        elif impute_filter == "메모 확인필요":
            table_df = table_df[table_df["note_imputed"] == True]

        # Structure display columns
        display_cols = [
            "record_id", "document_type", "category", "cleaned_date", 
            "cleaned_store_or_dept", "cleaned_amount", "cleaned_satisfaction_score",
            "cleaned_note", "confidence", "date_imputed", "amount_imputed", "scores_imputed", "note_imputed"
        ]
        
        col_mapping = {
            "record_id": "고유ID",
            "document_type": "문서종류",
            "category": "분류",
            "cleaned_date": "정제날짜",
            "cleaned_store_or_dept": "매장/부서명",
            "cleaned_amount": "정제금액(₩)",
            "cleaned_satisfaction_score": "만족도",
            "cleaned_note": "수기메모",
            "confidence": "신뢰도",
            "date_imputed": "날짜보완",
            "amount_imputed": "금액보완",
            "scores_imputed": "점수보완",
            "note_imputed": "메모보완"
        }
        
        if len(table_df) > 0:
            review_display = table_df[display_cols].rename(columns=col_mapping)
            
            # Map Document Types to Korean
            review_display["문서종류"] = review_display["문서종류"].map({"receipt": "영수증", "survey": "설문지"})
            
            # Format display values nicely
            review_display["정제금액(₩)"] = review_display["정제금액(₩)"].apply(lambda x: f"{int(x):,}" if pd.notna(x) else "-")
            review_display["신뢰도"] = review_display["신뢰도"].apply(lambda x: f"{x:.1%}")
            
            for imp_col in ["날짜보완", "금액보완", "점수보완", "메모보완"]:
                review_display[imp_col] = review_display[imp_col].map({True: "⚠️ 보완됨", False: "-"})

            st.dataframe(
                review_display.head(max_rows),
                use_container_width=True,
                hide_index=True
            )
            
            st.markdown(f"<p style='color:#64748B; font-size:12px; margin-top:-5px;'>* 총 {len(table_df)}건의 항목 중 최대 {max_rows}건의 행이 노출되고 있습니다. 필터 또는 슬라이더를 통해 노출 범위를 조율할 수 있습니다.</p>", unsafe_allow_html=True)
        else:
            st.markdown("<p style='color:#64748B; text-align:center; padding:30px;'>지정한 필터 조건에 일치하는 보완 대상 문서가 없습니다.</p>", unsafe_allow_html=True)
    else:
        st.markdown("<p style='color:#64748B; text-align:center; padding:30px;'>필터링된 범위 내 결측 보완 대상 문서가 존재하지 않습니다.</p>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
