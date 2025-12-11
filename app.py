import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go # برای نمودار گیج (Gauge)
import os

# ---------------------------------------------------------
# 1. تنظیمات اتصال و لینک‌های پشتیبان لوگو
# ---------------------------------------------------------
GSHEET_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vSc6sBw7qEm7ywSkc_9V10bYOXD_EzmvqrIs-eMSQYAsO4GwylQfVDCaw8-KczK1L0P-2fe2S-Tzp_n/pub?output=csv"
URL_LOGO_1 = "https://drive.google.com/uc?export=view&id=1NYfjg7m8Q2YxRbLVlz3ovsLoR1Yf5jBJ"
URL_LOGO_2 = "https://drive.google.com/uc?export=view&id=1O73qoknRgqZFNyTI7cWsQLydC_A1Z1GI"

# ---------------------------------------------------------
# 2. تنظیمات صفحه
# ---------------------------------------------------------
st.set_page_config(
    page_title="سامانه پایش عملکرد - نسخه مدیریتی",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# استایل‌دهی (فارسی، فونت وزیر و راست‌چین)
st.markdown("""
<style>
    @import url('https://v1.fontapi.ir/css/Vazir');
    * {font-family: 'Vazir', sans-serif !important; direction: rtl; text-align: right;}
    .stMetric {direction: rtl; text-align: right; background-color: #f0f2f6; padding: 10px; border-radius: 10px;}
    [data-testid="stSidebar"] {direction: rtl; text-align: right; background-color: #f8f9fa;}
    .logo-img { display: block; margin-left: auto; margin-right: auto; margin-bottom: 15px; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    h1, h2, h3 {color: #0e1117;}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 3. بارگذاری داده‌ها
# ---------------------------------------------------------
@st.cache_data(ttl=600)
def load_data():
    try:
        df = pd.read_csv(GSHEET_URL, dtype=str)
        df.dropna(how='all', inplace=True) 
        
        df.columns = df.columns.str.strip() # رفع مشکل فاصله‌های ناخواسته در نام ستون‌ها
        
        for col in ['Pardis', 'Area', 'Indicator']:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip().replace({'nan': None, 'None': None, '': None})
        df.dropna(subset=['Indicator', 'Pardis'], inplace=True) 
        
        numeric_cols = ['Target_1403', 'Actual_Performance', 'Target_1405', 'Target_1406']
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0) 
        
        # محاسبه درصد تحقق خام
        if 'Actual_Performance' in df.columns and 'Target_1403' in df.columns:
            df['Realization_Raw'] = df.apply(
                lambda x: (x['Actual_Performance'] / x['Target_1403'] * 100) if x['Target_1403'] > 0 else 0, axis=1
            )
            # اعمال سقف ۱۰۰ درصد
            df['Realization'] = df['Realization_Raw'].clip(upper=100)

            # تعیین وضعیت متنی
            def get_status(real_raw):
                if real_raw >= 100: return "عالی"
                elif real_raw >= 85: return "خوب"
                elif real_raw >= 50: return "متوسط"
                else: return "ضعیف"

            df['Status'] = df['Realization_Raw'].apply(get_status)
            return df
        else:
            st.error("ستون‌های مورد نیاز در فایل یافت نشد.")
            return pd.DataFrame()
            
    except Exception as e:
        st.error(f"خطا در بارگذاری داده‌ها: {e}")
        return pd.DataFrame()

df = load_data()

# ---------------------------------------------------------
# 4. بدنه اصلی برنامه
# ---------------------------------------------------------
if not df.empty:
    with st.sidebar:
        # لوگوها
        if os.path.exists("logo 1.png"): st.image("logo 1.png", width=100)
        else: st.image(URL_LOGO_1, width=100)
        if os.path.exists("logo 2.png"): st.image("logo 2.png", width=100)
        else: st.image(URL_LOGO_2, width=100)
        
        st.markdown("---") 
        st.header("🎛 اتاق فرمان (فیلترها)")
        
        pardis_opts = ["همه موارد"] + sorted(list(df['Pardis'].unique()))
        sel_pardis = st.selectbox("🏢 واحد سازمانی / پردیس:", pardis_opts)
        
        if sel_pardis != "همه موارد": temp_df = df[df['Pardis'] == sel_pardis]
        else: temp_df = df
        area_opts = ["همه حوزه‌ها"] + sorted(list(temp_df['Area'].unique()))
        sel_area = st.selectbox("📂 معاونت / حوزه:", area_opts)
        if sel_area != "همه حوزه‌ها": temp_df = temp_df[temp_df['Area'] == sel_area]
        indicator_opts = sorted(list(temp_df['Indicator'].unique()))
        sel_indicators = st.multiselect("🔍 انتخاب شاخص‌های کلیدی:", indicator_opts)
        
        st.markdown("---")
        if st.button("🔄 اعمال تغییرات و بروزرسانی"):
            st.cache_data.clear()
            st.rerun()

    # --- اعمال فیلترها ---
    filtered_df = df.copy()
    if sel_pardis != "همه موارد": filtered_df = filtered_df[filtered_df['Pardis'] == sel_pardis]
    if sel_area != "همه حوزه‌ها": filtered_df = filtered_df[filtered_df['Area'] == sel_area]
    if sel_indicators: filtered_df = filtered_df[filtered_df['Indicator'].isin(sel_indicators)]

    # --- عنوان و کارت‌های بالای صفحه ---
    st.title(f"🚀 سامانه هوشمند فرماندهی و پایش عملکرد (BI) - {sel_pardis}")
    st.markdown("تحلیل داده‌های استراتژیک دانشگاه فرهنگیان استان تهران")
    
    if not filtered_df.empty:
        avg_real = filtered_df['Realization'].mean() 
        
        # کارت‌های متریک با عناوین جذاب
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("💎 نمره نهایی عملکرد", f"{avg_real:.1f}%")
        c2.metric("📋 تعداد شاخص‌های رصد شده", len(filtered_df))
        c3.metric("🌟 ستاره‌های عملکرد (عالی)", len(filtered_df[filtered_df['Status']=='عالی']))
        c4.metric("⚠️ هشدارهای عملکردی (ضعیف)", len(filtered_df[filtered_df['Status']=='ضعیف']), delta_color="inverse")
        
        st.markdown("---")

        # تب‌بندی با عناوین جذاب
        t1, t2, t3, t4, t5 = st.tabs([
            "📊 تراز عملکردی معاونت‌ها", 
            "🔎 رصد دقیق شاخص‌ها", 
            "⚖️ نمای توسعه متوازن", 
            "🏆 تالار رقابت و رتبه‌بندی",
            "🧭 دیده‌بان وضعیت کلان"
        ])
        
        # --- تب 1: حوزه‌ها ---
        with t1: 
            area_agg = filtered_df.groupby('Area')['Realization'].mean().reset_index()
            fig = px.bar(area_agg, x='Area', y='Realization', color='Realization', text_auto='.1f', title=f"کارنامه عملکردی معاونت‌ها")
            fig.update_layout(yaxis_range=[0, 105], xaxis_title="معاونت تخصصی", yaxis_title="درصد تحقق اهداف")
            st.plotly_chart(fig, use_container_width=True)

        # --- تب 2: شاخص‌ها ---
        with t2: 
            is_all_campuses = (sel_pardis == "همه موارد")
            if is_all_campuses and sel_indicators:
                    st.subheader("🔬 واکاوی عملکرد پردیس‌ها در شاخص‌های منتخب")
                    fig = px.bar(filtered_df, x='Pardis', y='Realization', color='Indicator', barmode='group', text_auto='.1f', title="مقایسه دقیق پردیس‌ها")
                    fig.update_layout(yaxis_range=[0, 105], xaxis_title="مرکز آموزشی", yaxis_title="درصد تحقق")
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.subheader("📈 وضعیت تحقق اهداف کمی (میانگین)")
                agg_df = filtered_df.groupby('Indicator')[['Realization', 'Realization_Raw']].mean().reset_index()
                def get_status_agg(real_raw):
                    if real_raw >= 100: return "عالی"
                    elif real_raw >= 85: return "خوب"
                    elif real_raw >= 50: return "متوسط"
                    else: return "ضعیف"
                agg_df['Status'] = agg_df['Realization_Raw'].apply(get_status_agg)

                total_indicators = len(agg_df)
                if total_indicators > 20:
                    view_mode = st.radio("فیلتر نمایش:", ["🥇 ۱۰ شاخص برتر", "🔻 ۱۰ شاخص نیازمند بهبود", "نمایش همه"], horizontal=True, key="t2_radio")
                    sorted_df = agg_df.sort_values('Realization', ascending=True)
                    if "برتر" in view_mode: plot_df = sorted_df.tail(10); h = 500
                    elif "بهبود" in view_mode: plot_df = sorted_df.head(10); h = 500
                    else: plot_df = sorted_df; h = max(600, total_indicators * 30)
                else:
                    plot_df = agg_df.sort_values('Realization', ascending=True)
                    h = max(500, total_indicators * 40)

                fig = px.bar(plot_df, x='Realization', y='Indicator', color='Status', orientation='h', text_auto='.1f', height=h, title="نمای کلی تحقق شاخص‌ها", color_discrete_map={"عالی": "green", "خوب": "blue", "متوسط": "orange", "ضعیف": "red"})
                fig.update_layout(xaxis_range=[0, 105], xaxis_title="درصد تحقق", yaxis_title="")
                st.plotly_chart(fig, use_container_width=True)

        # --- تب 3: رادار ---
        with t3: 
            r_df = filtered_df.groupby('Area')['Realization'].mean().reset_index()
            if len(r_df) >= 3:
                fig = px.line_polar(r_df, r='Realization', theta='Area', line_close=True, title="الگوی توسعه متوازن (۳۶۰ درجه)")
                fig.update_traces(fill='toself')
                fig.update_layout(polar=dict(radialaxis=dict(range=[0, 100]))) 
                st.plotly_chart(fig, use_container_width=True)
            else: st.info("برای ترسیم الگوی توازن، داده‌های بیش از ۲ حوزه مورد نیاز است.")

        # --- تب 4: مقایسه پردیس‌ها ---
        with t4: 
            st.subheader("🏆 لیگ رتبه‌بندی و تحلیل مقایسه‌ای")
            if len(sel_indicators) != 1:
                st.markdown("#### 🌡️ نقشه حرارتی نقاط قوت و ضعف (Heatmap)")
                heatmap_data = filtered_df.groupby(['Pardis', 'Area'])['Realization'].mean().reset_index()
                if not heatmap_data.empty:
                    heatmap_pivot = heatmap_data.pivot(index='Pardis', columns='Area', values='Realization')
                    fig_heat = px.imshow(heatmap_pivot, text_auto=".0f", aspect="auto", color_continuous_scale="RdYlGn", origin='lower')
                    fig_heat.update_layout(height=max(500, len(heatmap_pivot)*30), title="توزیع عملکرد: تقاطع پردیس و حوزه")
                    st.plotly_chart(fig_heat, use_container_width=True)
                st.markdown("---")

            if len(sel_indicators) == 1:
                ind = sel_indicators[0]
                st.markdown(f"#### 🎯 آنالیز فاصله از هدف ({ind})")
                scat_df = filtered_df.sort_values('Actual_Performance', ascending=True)
                fig_scat = px.scatter(scat_df, x="Target_1403", y="Actual_Performance", size="Actual_Performance", color="Status", hover_name="Pardis", title=f"عملکرد واقعی در برابر خط هدف", color_discrete_map={"عالی": "green", "خوب": "blue", "متوسط": "orange", "ضعیف": "red"})
                target_val = scat_df['Target_1403'].mean()
                fig_scat.add_vline(x=target_val, line_width=2, line_dash="dash", line_color="black", annotation_text="خط هدف")
                st.plotly_chart(fig_scat, use_container_width=True)

            st.markdown("#### 🥇 جدول رده‌بندی نهایی")
            if len(sel_indicators) == 1:
                ind = sel_indicators[0]
                comp_df = filtered_df.sort_values('Actual_Performance', ascending=False)
                title_text = f"رتبه‌بندی بر اساس رکورد واقعی: {ind}"
                y_col = 'Actual_Performance'
                x_label = "مقدار واقعی عملکرد"
                bar_color = '#ff7f0e'
            else:
                comp_df = filtered_df.groupby('Pardis')['Realization'].mean().reset_index().sort_values('Realization', ascending=False)
                title_text = "رنکینگ جامع پردیس‌ها (بر اساس امتیاز نهایی)"
                y_col = 'Realization'
                x_label = "امتیاز اکتسابی (۰ تا ۱۰۰)"
                bar_color = '#1f77b4'

            if not comp_df.empty:
                chart_height = max(500, len(comp_df) * 35)
                fig = px.bar(comp_df, x=y_col, y='Pardis', orientation='h', text_auto='.1f', title=title_text, height=chart_height)
                fig.update_traces(marker_color=bar_color)
                if y_col == 'Realization': fig.update_layout(xaxis_range=[0, 105])
                fig.update_layout(xaxis_title=x_label, yaxis_title="پردیس / مرکز")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("داده‌ای برای رتبه‌بندی موجود نیست.")

        # --- تب 5: گیج ---
        with t5:
            st.subheader("دیده‌بان وضعیت کلان (گیج مدیریتی)")
            
            total_score = filtered_df['Realization'].mean()
            
            col_gauge, col_info = st.columns([2, 1])
            
            with col_gauge:
                
                fig_gauge = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = total_score,
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': f"شاخص سلامت عملکرد: {sel_pardis}", 'font': {'size': 20, 'family': "Vazir"}},
                    gauge = {
                        'axis': {'range': [None, 100], 'tickwidth': 1},
                        'bar': {'color': "#2E4053"}, # رنگ عقربه
                        'steps': [
                            {'range': [0, 50], 'color': '#E74C3C'},   # قرمز
                            {'range': [50, 85], 'color': '#F39C12'},  # نارنجی
                            {'range': [85, 100], 'color': '#27AE60'}  # سبز
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': total_score
                        }
                    }
                ))
                st.plotly_chart(fig_gauge, use_container_width=True)

            with col_info:
                st.markdown("### 📝 تفسیر هوشمند")
                if total_score >= 85:
                    st.success(f"**وضعیت: بسیار مطلوب ({total_score:.1f})**")
                    st.write("✅ عملکرد کلی در سطح عالی ارزیابی می‌شود.")
                elif total_score >= 50:
                    st.warning(f"**وضعیت: قابل قبول ({total_score:.1f})**")
                    st.write("⚠️ عملکرد در محدوده متوسط قرار دارد و نیاز به ارتقاء است.")
                else:
                    st.error(f"**وضعیت: بحرانی ({total_score:.1f})**")
                    st.write("⛔ نیاز به بازنگری فوری در فرآیندها و اهداف.")
                
                st.info(f"تعداد شاخص‌های محاسبه شده: {len(filtered_df)}")

            st.markdown("---")
            st.subheader("سهم‌بری حوزه‌ها در امتیاز نهایی")
            
            breakdown_df = filtered_df.groupby('Area')['Realization'].mean().reset_index().sort_values('Realization', ascending=True)
            if not breakdown_df.empty:
                fig_breakdown = px.bar(
                    breakdown_df, 
                    x='Realization', 
                    y='Area', 
                    orientation='h', 
                    text_auto='.1f',
                    color='Realization',
                    color_continuous_scale='RdYlGn',
                    title="تاثیر عملکردی هر معاونت"
                )
                fig_breakdown.update_layout(xaxis_range=[0, 105], xaxis_title="امتیاز", yaxis_title="معاونت")
                st.plotly_chart(fig_breakdown, use_container_width=True)
            else:
                st.info("داده‌ای برای تحلیل حوزه‌ای موجود نیست.")

    with st.expander("📋 مشاهده و دانلود جدول کامل داده‌ها"):
        st.dataframe(df, use_container_width=True)
else:
    st.info("در حال برقراری ارتباط با پایگاه داده...")