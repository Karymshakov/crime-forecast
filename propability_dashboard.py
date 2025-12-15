import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from prophet import Prophet
import pickle
import os

def replace_descent_codes(series):
    descent_code_to_name = {
        'K': 'Кыргыз', 'R': 'Русский', 'U': 'Узбек', 'T': 'Татар', 'O': 'Другое', 'X': 'Неизвестно'
    }
    return series.map(descent_code_to_name)

def replace_sex_codes(series):
    sex_code_to_name = {
        'M': 'Мужской', 'F': 'Женский'
    }
    return series.map(sex_code_to_name)


def get_max_prob_by_day(df, day_of_week):
    filtered_df = df[df['Day of Week'] == day_of_week]
    if filtered_df.empty:
        return None
    filtered_df['Victim Descent'] = replace_descent_codes(filtered_df['Victim Descent'])
    filtered_df['Victim Sex'] = replace_sex_codes(filtered_df['Victim Sex'])
    result = {}
    columns_to_analyze = ['Age Category', 'Victim Sex', 'Victim Descent', 'Area Name', 'Crime Severity', 'Crime Category']
    for col in columns_to_analyze:
        value_counts = filtered_df[col].value_counts(normalize=True)
        max_value = value_counts.idxmax()
        max_prob = value_counts.max()
        result[col] = (value_counts, max_value, max_prob)
    return result
def get_max_prob_by_month(df, month):
    filtered_df = df[df['Month'] == month]
    if filtered_df.empty:
        return None
    filtered_df['Victim Descent'] = replace_descent_codes(filtered_df['Victim Descent'])
    filtered_df['Victim Sex'] = replace_sex_codes(filtered_df['Victim Sex'])
    result = {}
    columns_to_analyze = ['Age Category', 'Victim Sex', 'Victim Descent', 'Area Name', 'Crime Severity', 'Crime Category']
    for col in columns_to_analyze:
        value_counts = filtered_df[col].value_counts(normalize=True)
        max_value = value_counts.idxmax()
        max_prob = value_counts.max()
        result[col] = (value_counts, max_value, max_prob)
    return result
def get_max_prob_by_area(df, area_name):
    filtered_df = df[df['Area Name'] == area_name]
    if filtered_df.empty:
        return None
    filtered_df['Victim Descent'] = replace_descent_codes(filtered_df['Victim Descent'])
    filtered_df['Victim Sex'] = replace_sex_codes(filtered_df['Victim Sex'])
    result = {}
    columns_to_analyze = ['Age Category', 'Victim Sex', 'Victim Descent', 'Month', 'Crime Severity', 'Crime Category']
    for col in columns_to_analyze:
        value_counts = filtered_df[col].value_counts(normalize=True)
        max_value = value_counts.idxmax()
        max_prob = value_counts.max()
        result[col] = (value_counts, max_value, max_prob)
    return result
def plot_probabilities(value_counts, title, chart_type='bar'):
    fig, ax = plt.subplots()
    colors = plt.cm.Paired(range(len(value_counts)))
    if chart_type == 'pie':
        value_counts.plot(kind='pie', autopct='%1.1f%%', colors=colors, ax=ax)
        ax.set_ylabel('')
    else:
        value_counts.plot(kind='bar', color=colors, ax=ax)
        ax.set_ylabel('Probability')
    ax.set_title(title, fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def probability_dashboard():
    current_dir = os.path.dirname(os.path.abspath(__file__))

    preprocessed_data_path = os.path.join(current_dir, "pickle_files/preprocessed_data.pkl")
    crime_counts_pivot_path = os.path.join(current_dir, "pickle_files/crime_counts_pivot.pkl")

    df = pd.read_pickle(preprocessed_data_path)
    crime_counts_pivot = pd.read_pickle(crime_counts_pivot_path)  # FIXME: Do you need this?

    days_of_week = {1: 'Понедельник', 2: 'Вторник', 3: 'Среда', 4: 'Четверг', 5: 'Пятница', 6: 'Суббота', 7: 'Воскресенье'}
    months = {1: 'Январь', 2: 'Февраль', 3: 'Март', 4: 'Апрель', 5: 'Май', 6: 'Июнь', 7: 'Июль', 8: 'Август', 9: 'Сентябрь', 10: 'Октябрь', 11: 'Ноябрь', 12: 'Декабрь'}
    st.title('Дашборд вероятности преступлений в Кыргызстане')


    analysis_type = st.radio('Выберите тип анализа', ['День недели', 'Месяц', 'Район'])
    if analysis_type == 'День недели':
    
        day_of_week_number = st.selectbox('Выберите день недели', list(days_of_week.keys()), format_func=lambda x: days_of_week[x])
    
    
        max_probabilities = get_max_prob_by_day(df, day_of_week_number)
    
    
        if max_probabilities:
            st.subheader(f'Максимальные вероятности для {days_of_week[day_of_week_number]}')
            # Словарь для перевода названий колонок
            column_names = {
                'Area Name': 'Район',
                'Victim Descent': 'Этническая принадлежность',
                'Victim Sex': 'Пол потерпевшего',
                'Age Category': 'Возрастная категория',
                'Crime Severity': 'Тяжесть преступления',
                'Crime Category': 'Категория преступления'
            }
            for key, (value_counts, max_value, max_prob) in max_probabilities.items():
                col_name = column_names.get(key, key)
                st.markdown(f"**{col_name}**: **{max_value}** с вероятностью **{max_prob * 100:.2f}%**")
                chart_title = f'Распределение {col_name} для {days_of_week[day_of_week_number]}'
                if key in ['Victim Sex', 'Crime Severity']:
                    plot_probabilities(value_counts, chart_title, chart_type='pie')
                else:
                    plot_probabilities(value_counts, chart_title)
        else:
            st.write(f"Нет данных для {days_of_week[day_of_week_number]}")
    elif analysis_type == 'Месяц':
    
        month_number = st.selectbox('Выберите месяц', list(months.keys()), format_func=lambda x: months[x])
    
    
        max_probabilities = get_max_prob_by_month(df, month_number)
    
    
        if max_probabilities:
            st.subheader(f'Максимальные вероятности для {months[month_number]}')
            column_names = {
                'Area Name': 'Район',
                'Victim Descent': 'Этническая принадлежность',
                'Victim Sex': 'Пол потерпевшего',
                'Age Category': 'Возрастная категория',
                'Crime Severity': 'Тяжесть преступления',
                'Crime Category': 'Категория преступления'
            }
            for key, (value_counts, max_value, max_prob) in max_probabilities.items():
                col_name = column_names.get(key, key)
                st.markdown(f"**{col_name}**: **{max_value}** с вероятностью **{max_prob * 100:.2f}%**")
                chart_title = f'Распределение {col_name} для {months[month_number]}'
                if key in ['Victim Sex', 'Crime Severity']:
                    plot_probabilities(value_counts, chart_title, chart_type='pie')
                else:
                    plot_probabilities(value_counts, chart_title)
        else:
            st.write(f"Нет данных для {months[month_number]}")
    elif analysis_type == 'Район':
    
        area_name = st.selectbox('Выберите район', df['Area Name'].unique())
    
    
        max_probabilities = get_max_prob_by_area(df, area_name)
    
   
        if max_probabilities:
            st.subheader(f'Максимальные вероятности для {area_name}')
            column_names = {
                'Month': 'Месяц',
                'Victim Descent': 'Этническая принадлежность',
                'Victim Sex': 'Пол потерпевшего',
                'Age Category': 'Возрастная категория',
                'Crime Severity': 'Тяжесть преступления',
                'Crime Category': 'Категория преступления'
            }
            for key, (value_counts, max_value, max_prob) in max_probabilities.items():
                col_name = column_names.get(key, key)
                if key == 'Month':
                    st.markdown(f"**{col_name}**: **{months[max_value]}** с вероятностью **{max_prob * 100:.2f}%**")
                else:
                    st.markdown(f"**{col_name}**: **{max_value}** с вероятностью **{max_prob * 100:.2f}%**")
                chart_title = f'Распределение {col_name} для {area_name}'
                if key in ['Victim Sex', 'Crime Severity']:
                    plot_probabilities(value_counts, chart_title, chart_type='pie')
                else:
                    plot_probabilities(value_counts, chart_title)
        else:
            st.write(f"Нет данных для {area_name}")

if __name__ == '__main__':
    probability_dashboard()