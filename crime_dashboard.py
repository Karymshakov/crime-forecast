import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from prophet import Prophet
import pickle
import folium
from folium.plugins import HeatMap
from streamlit_folium import folium_static
import os
import numpy as np

# Настройка стиля графиков
try:
    plt.style.use('seaborn-v0_8-darkgrid')
except:
    try:
        plt.style.use('seaborn-darkgrid')
    except:
        plt.style.use('default')
sns.set_palette("husl")

def forecast_area(area_name, crime_counts_pivot):
    """Прогнозирование преступности для района"""
    try:
        df_area = crime_counts_pivot[[area_name]].reset_index()
        df_area.columns = ['ds', 'y']
        # Удаляем нулевые значения
        df_area = df_area[df_area['y'] > 0]
        
        if len(df_area) < 10:
            return None, None
            
        model = Prophet(yearly_seasonality=True, weekly_seasonality=True, daily_seasonality=False)
        model.fit(df_area)
        future = model.make_future_dataframe(periods=365)
        forecast = model.predict(future)
        return forecast, model
    except Exception as e:
        st.error(f"Ошибка при прогнозировании: {e}")
        return None, None


def crime_dashboard():
    current_dir = os.path.dirname(os.path.abspath(__file__))

    preprocessed_data_path = os.path.join(current_dir, "pickle_files/preprocessed_data.pkl")
    df_combined_path = os.path.join(current_dir, "pickle_files/df_combined.pkl")
    crime_counts_pivot_path = os.path.join(current_dir, "pickle_files/crime_counts_pivot.pkl")

    try:
        df = pd.read_pickle(preprocessed_data_path)
        df_combined = pd.read_pickle(df_combined_path)
        crime_counts_pivot = pd.read_pickle(crime_counts_pivot_path)
    except FileNotFoundError as e:
        st.error(f"Файл не найден: {e}. Пожалуйста, сначала запустите run_project.py")
        return

    optimal_clusters = 6

    inertias_path = os.path.join(current_dir, "pickle_files/inertias.pkl")
    with open(inertias_path, 'rb') as f:
        inertias = pickle.load(f)

    st.title('📊 Анализ преступности в Кыргызстане')
    st.markdown("---")

    # ========== ОБЩАЯ ИНФОРМАЦИЯ ==========
    st.header('📈 Общая информация')
    
    col1, col2, col3, col4 = st.columns(4)
    
    total_crimes = len(df)
    date_range = f"{df['Date Reported'].min().strftime('%d.%m.%Y')} - {df['Date Reported'].max().strftime('%d.%m.%Y')}"
    unique_areas = df['Area Name'].nunique()
    unique_crime_types = df['Crime Description'].nunique()
    
    with col1:
        st.metric("Всего преступлений", f"{total_crimes:,}")
    with col2:
        st.metric("Период данных", date_range)
    with col3:
        st.metric("Районов", unique_areas)
    with col4:
        st.metric("Типов преступлений", unique_crime_types)
    
    st.markdown("---")

    # ========== РАСПРЕДЕЛЕНИЕ ПО ТИПАМ ПРЕСТУПЛЕНИЙ ==========
    st.header('🔍 Распределение по типам преступлений')
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Распределение по категориям
        crime_cat_counts = df['Crime Category'].value_counts()
        fig1, ax1 = plt.subplots(figsize=(8, 6))
        colors = plt.cm.Set3(range(len(crime_cat_counts)))
        ax1.pie(crime_cat_counts.values, labels=crime_cat_counts.index, autopct='%1.1f%%', 
                colors=colors, startangle=90)
        ax1.set_title('Распределение по категориям преступлений', fontsize=14, fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig1)
        plt.close(fig1)
    
    with col2:
        # Распределение по тяжести
        severity_counts = df['Crime Severity'].value_counts()
        fig2, ax2 = plt.subplots(figsize=(8, 6))
        severity_order = ['High', 'Medium', 'Low']
        severity_colors = {'High': '#d62728', 'Medium': '#ff7f0e', 'Low': '#2ca02c'}
        bars = ax2.bar(severity_order, [severity_counts.get(s, 0) for s in severity_order],
                      color=[severity_colors.get(s, '#1f77b4') for s in severity_order])
        ax2.set_title('Распределение по тяжести преступлений', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Количество')
        ax2.set_xlabel('Тяжесть')
        # Добавляем значения на столбцы
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height):,}', ha='center', va='bottom', fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)
    
    st.markdown("---")

    # ========== ТОП РАЙОНОВ ==========
    st.header('🏙️ Топ районов по количеству преступлений')
    
    top_areas = df['Area Name'].value_counts().head(10)
    fig3, ax3 = plt.subplots(figsize=(10, 6))
    bars = ax3.barh(range(len(top_areas)), top_areas.values, color=plt.cm.viridis(np.linspace(0, 1, len(top_areas))))
    ax3.set_yticks(range(len(top_areas)))
    ax3.set_yticklabels(top_areas.index)
    ax3.set_xlabel('Количество преступлений', fontsize=12)
    ax3.set_title('Топ-10 районов по количеству преступлений', fontsize=14, fontweight='bold')
    ax3.invert_yaxis()
    # Добавляем значения
    for i, (idx, val) in enumerate(top_areas.items()):
        ax3.text(val, i, f' {int(val):,}', va='center', fontweight='bold')
    plt.tight_layout()
    st.pyplot(fig3)
    plt.close(fig3)
    
    st.markdown("---")

    # ========== ВРЕМЕННЫЕ ТРЕНДЫ ==========
    st.header('📅 Временные тренды')
    
    col1, col2 = st.columns(2)
    
    with col1:
        # По месяцам
        month_order = sorted(df['Month'].unique())
        month_names = {1: 'Янв', 2: 'Фев', 3: 'Мар', 4: 'Апр', 5: 'Май', 6: 'Июн',
                       7: 'Июл', 8: 'Авг', 9: 'Сен', 10: 'Окт', 11: 'Ноя', 12: 'Дек'}
        month_counts = df['Month'].value_counts().sort_index()
        fig4, ax4 = plt.subplots(figsize=(10, 6))
        x_labels = [month_names.get(m, str(m)) for m in month_counts.index]
        ax4.plot(range(len(month_counts)), month_counts.values, 
                marker='o', linewidth=2, markersize=8, color='#2ecc71')
        ax4.set_xticks(range(len(month_counts)))
        ax4.set_xticklabels(x_labels, rotation=45, ha='right')
        ax4.set_title('Распределение преступлений по месяцам', fontsize=14, fontweight='bold')
        ax4.set_xlabel('Месяц')
        ax4.set_ylabel('Количество преступлений')
        ax4.grid(True, alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig4)
        plt.close(fig4)
    
    with col2:
        # По дням недели
        day_order = sorted(df['Day of Week'].unique())
        day_names = {1: 'Пн', 2: 'Вт', 3: 'Ср', 4: 'Чт', 
                     5: 'Пт', 6: 'Сб', 7: 'Вс'}
        day_counts = df['Day of Week'].value_counts().sort_index()
        fig5, ax5 = plt.subplots(figsize=(10, 6))
        x_labels = [day_names.get(d, str(d)) for d in day_counts.index]
        bars = ax5.bar(range(len(day_counts)), day_counts.values,
                      color=plt.cm.coolwarm(np.linspace(0, 1, len(day_counts))))
        ax5.set_xticks(range(len(day_counts)))
        ax5.set_xticklabels(x_labels)
        ax5.set_title('Распределение преступлений по дням недели', fontsize=14, fontweight='bold')
        ax5.set_xlabel('День недели')
        ax5.set_ylabel('Количество преступлений')
        # Добавляем значения
        for i, bar in enumerate(bars):
            height = bar.get_height()
            ax5.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height):,}', ha='center', va='bottom', fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig5)
        plt.close(fig5)
    
    st.markdown("---")

    # ========== ВОЗРАСТНЫЕ ГРУППЫ ==========
    st.header('👥 Анализ потерпевших')
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Возрастные группы
        age_cat_counts = df['Age Category'].value_counts()
        fig6, ax6 = plt.subplots(figsize=(8, 6))
        ax6.bar(range(len(age_cat_counts)), age_cat_counts.values,
               color=plt.cm.Pastel1(range(len(age_cat_counts))))
        ax6.set_xticks(range(len(age_cat_counts)))
        ax6.set_xticklabels(age_cat_counts.index, rotation=45, ha='right')
        ax6.set_title('Распределение по возрастным группам', fontsize=14, fontweight='bold')
        ax6.set_ylabel('Количество')
        for i, v in enumerate(age_cat_counts.values):
            ax6.text(i, v, f' {int(v):,}', va='bottom', fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig6)
        plt.close(fig6)
    
    with col2:
        # По полу
        sex_counts = df['Victim Sex'].value_counts()
        sex_names = {'M': 'Мужской', 'F': 'Женский', 'Other': 'Другое'}
        fig7, ax7 = plt.subplots(figsize=(8, 6))
        colors = ['#3498db', '#e74c3c', '#95a5a6']
        ax7.pie(sex_counts.values, labels=[sex_names.get(s, s) for s in sex_counts.index],
               autopct='%1.1f%%', colors=colors[:len(sex_counts)], startangle=90)
        ax7.set_title('Распределение по полу потерпевших', fontsize=14, fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig7)
        plt.close(fig7)
    
    st.markdown("---")

    # ========== КЛАСТЕРИЗАЦИЯ ==========
    st.header('🔬 Машинное обучение: Кластеризация')
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader('Метод локтя')
        st.markdown("""
        **Что это показывает?**  
        Этот график помогает определить оптимальное количество кластеров для группировки данных.
        Ищем "локоть" - точку, где уменьшение инерции замедляется.
        """)
        fig8, ax8 = plt.subplots(figsize=(8, 6))
        ax8.plot(range(1, 10), inertias, 'bo-', linewidth=2, markersize=8)
        ax8.axvline(x=optimal_clusters, color='r', linestyle='--', label=f'Оптимальное k={optimal_clusters}')
        ax8.set_xlabel('Количество кластеров (k)', fontsize=12)
        ax8.set_ylabel('Инерция (внутрикластерная сумма квадратов)', fontsize=12)
        ax8.set_title('Метод локтя для определения оптимального k', fontsize=14, fontweight='bold')
        ax8.grid(True, alpha=0.3)
        ax8.legend()
        plt.tight_layout()
        st.pyplot(fig8)
        plt.close(fig8)
    
    with col2:
        st.subheader('K-means кластеризация')
        st.markdown(f"""
        **Что это показывает?**  
        Данные сгруппированы в {optimal_clusters} кластеров на основе схожих характеристик преступлений.
        Каждый цвет представляет отдельный кластер.
        """)
        if 'PC1' in df_combined.columns and 'PC2' in df_combined.columns and 'Cluster' in df_combined.columns:
            fig9, ax9 = plt.subplots(figsize=(8, 6))
            scatter = ax9.scatter(df_combined['PC1'], df_combined['PC2'], 
                                 c=df_combined['Cluster'], cmap='viridis', alpha=0.6, s=20)
            ax9.set_xlabel('Главная компонента 1', fontsize=12)
            ax9.set_ylabel('Главная компонента 2', fontsize=12)
            ax9.set_title(f'K-means кластеризация ({optimal_clusters} кластеров)', fontsize=14, fontweight='bold')
            plt.colorbar(scatter, ax=ax9, label='Кластер')
            plt.tight_layout()
            st.pyplot(fig9)
            plt.close(fig9)
        else:
            st.warning("Данные для кластеризации недоступны")
    
    st.markdown("---")

    # ========== ПРОГНОЗИРОВАНИЕ ==========
    st.header('🔮 Прогнозирование уровня преступности')
    
    st.markdown("""
    **Как это работает?**  
    Используется модель Prophet от Facebook для прогнозирования временных рядов.
    Модель учитывает сезонность и тренды в данных.
    """)
    
    if len(crime_counts_pivot.columns) > 0:
        selected_area = st.selectbox('Выберите район для прогнозирования', 
                                    sorted(crime_counts_pivot.columns),
                                    help="Выберите район, для которого хотите получить прогноз")
        
        if st.button('📊 Сгенерировать прогноз', type='primary'):
            with st.spinner('Генерируем прогноз...'):
                forecast, model = forecast_area(selected_area, crime_counts_pivot)
                
                if forecast is not None and model is not None:
                    st.success(f'Прогноз успешно сгенерирован для {selected_area}!')
                    
                    fig10 = model.plot(forecast, figsize=(12, 6))
                    plt.title(f'Прогноз преступности для {selected_area} на следующий год', 
                             fontsize=14, fontweight='bold')
                    plt.xlabel('Дата', fontsize=12)
                    plt.ylabel('Количество преступлений', fontsize=12)
                    plt.tight_layout()
                    st.pyplot(fig10)
                    plt.close(fig10)
                    
                    st.subheader('Компоненты прогноза')
                    fig11 = model.plot_components(forecast, figsize=(12, 10))
                    plt.tight_layout()
                    st.pyplot(fig11)
                    plt.close(fig11)
                else:
                    st.error(f'Недостаточно данных для прогнозирования в районе {selected_area}')
    else:
        st.warning("Данные для прогнозирования недоступны")
    
    st.markdown("---")

    # ========== КАРТА ==========
    st.header('🗺️ Карта преступлений')
    
    st.markdown("""
    **Тепловая карта показывает концентрацию преступлений по географическим координатам.**
    Красные области указывают на районы с высокой частотой преступлений.
    """)
    
    df_map = df.copy()
    df_map['Latitude'] = pd.to_numeric(df_map['Latitude'], errors='coerce')
    df_map['Longitude'] = pd.to_numeric(df_map['Longitude'], errors='coerce')
    df_map = df_map.dropna(subset=['Latitude', 'Longitude'])
    
    if len(df_map) > 0:
        # Ограничиваем количество точек для производительности
        df_map_sample = df_map.sample(min(5000, len(df_map)))
        
        map_center = [df_map_sample['Latitude'].mean(), df_map_sample['Longitude'].mean()]
        crime_map = folium.Map(location=map_center, zoom_start=6, tiles='OpenStreetMap')
        
        heat_data = [[row['Latitude'], row['Longitude']] for index, row in df_map_sample.iterrows()]
        HeatMap(heat_data, radius=15, blur=10, max_zoom=1).add_to(crime_map)
        
        folium_static(crime_map, width=1200, height=600)
    else:
        st.warning("Географические данные недоступны")
    
    st.markdown("---")

    # ========== САЙДБАР ==========
    st.sidebar.header('ℹ️ О дашборде')
    st.sidebar.markdown("""
    Этот дашборд предоставляет комплексный анализ данных о преступлениях в Кыргызстане:
    
    - **Общая статистика**: Ключевые метрики и показатели
    - **Типы преступлений**: Распределение по категориям и тяжести
    - **География**: Анализ по районам и карта
    - **Временные тренды**: Динамика по месяцам и дням недели
    - **Потерпевшие**: Анализ по возрасту и полу
    - **ML-анализ**: Кластеризация и прогнозирование
    """)
    
    st.sidebar.header('📚 Методы анализа')
    st.sidebar.markdown("""
    - **K-means кластеризация**: Группировка схожих преступлений
    - **Prophet**: Прогнозирование временных рядов
    - **PCA**: Снижение размерности данных
    - **Визуализация**: Интерактивные графики и карты
    """)
    
    st.sidebar.header('💡 Советы')
    st.sidebar.markdown("""
    1. Используйте фильтры для детального анализа
    2. Наведите курсор на графики для значений
    3. Прогнозы основаны на исторических данных
    4. Карта интерактивна - можно увеличивать/уменьшать
    """)


if __name__ == '__main__':
    crime_dashboard()
