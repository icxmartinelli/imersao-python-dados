import streamlit as st
import pandas as pd
import plotly.express as px
import pycountry as pc

st.set_page_config (
    page_title = 'Data Science Salaries Dashboard'
    , page_icon = '🎲'
    , layout = 'wide'
)

df = pd.read_csv('https://raw.githubusercontent.com/guilhermeonrails/data-jobs/refs/heads/main/salaries.csv')

# from Google Colab classes
# df.head()
# df.info()
# df.describe() # estatísticas descritivas dos campos int64 e float64
# df.shape # (qtd linhas, colunas)
# df.columns
# df.rename(columns = {'salary_in_usd': 'usd_salary'}, inplace = True)
## o inplace é sobre se é pra ser nesse df ou em um novo
# df['experience_level'].value_counts()

df['experience_level'] = df['experience_level'].replace({
    'SE': 'Senior-level',
    'MI': 'Mid-level',
    'EN': 'Entry-leve',
    'EX': 'Executive'
})

# display(df['experience_level'].value_counts())

df['employment_type'] = df['employment_type'].replace({
    'FT': 'Full-time',
    'PT': 'Part-time',
    'FL': 'Freelancer',
    'CT': 'Contract'
})

df['company_size'] = df['company_size'].replace({
    'L': 'Large',
    'M': 'Medium',
    'S': 'Small'
})

df['remote_ratio'] = df['remote_ratio'].replace({
    0: 'In Person',
    50: 'Hibrid',
    100: 'Remote'
})

# df.head(100)
# df.describe(include = 'object') # estatísticas
st_comment = """
# count = contagem
# unique = quantos valores distintos
# top = valor mais frequente
# freq = quantidade do valor mais frequente

print(df.iloc[0])
print('-----------------------------------------------------------------------')
print('Qual o nível de experiência mais comum na base de dados?', df.iloc[0, 1])
print('Qual é o tipo de contrato mais frequente?', df.iloc[0, 2])
print('Qual o cargo mais frequente na amostra?', df.iloc[0, 3])
print('De qual país são a maioria dos profissionais da base?', df.iloc[0, 7])
print('Qual é o país onde mais empresas da amostra estão sediadas?', df.iloc[0, 9])
print('Qual o regime de trabalho mais comum?', df.iloc[0, 2])
print('Qual é o tamanho mais comum das empresas na amostra?', df.iloc[0, 10])
"""

# df.isnull()
# df.isnull().sum() # conta quantos registros nulos em cada campo
# df['work_year'].unique()
# df[df.isnull().any(axis = 1)] # qualquer registro com qualquer campo nulo
# inserir dado | excluir | comparar
# import numpy as np

nd_comment = """
df_salarios = pd.DataFrame({'nome': ['Nome', 'Nome', 'Nome', 'Isa']
                            , 'salario': [4000, np.nan, 6000, 10000]}) # dataframe pra teste rápido aqui
df_salarios['media'] = df_salarios['salario'].fillna(df_salarios['salario'].mean().round(2))
# aqui cria uma nova coluna substituindo os nulos com a média arredondada em 2 casas decimais
df_salarios['mediana'] = df_salarios['salario'].fillna(df_salarios['salario'].median())
# aqui cria com a mediana
df_salarios

df_temperatura = pd.DataFrame({'dia': ['segunda', 'terça', 'quarta', 'quinta', 'sexta']
                               , 'temperatura' : [30, np.nan, 30, 40, np.nan]})
df_temperatura['preenchido_ffill'] = df_temperatura['temperatura'].ffill()
# preenche com o valor da posição anterior, significa 'forward fill'
df_temperatura['preenchido_bfill'] = df_temperatura['temperatura'].bfill()
df_temperatura

df_cidades = pd.DataFrame({'nome': ['Nome', 'Nome', 'Nome', 'Nome', 'Nome']
                           , 'cidade': ['SP', 'MG', 'RJ', 'BH', np.nan]})
df_cidades['cidade_preenchida'] = df_cidades['cidade'].fillna('não informada')
df_cidades
"""

df = df.dropna() # drop not a number, cria um dataframe sem registros nulos

df = df.assign(work_year = df['work_year'].astype('int64')) # converte o tipo de dado para int64

st.sidebar.header('🔍 Filers')

available_years = sorted(df['work_year'].unique())
selected_years = st.sidebar.multiselect('Year', available_years, default = available_years)

available_experiences = sorted(df['experience_level'].unique())
selected_experiences = st.sidebar.multiselect('Experience', available_experiences, default = available_experiences)

available_types = sorted(df['employment_type'].unique())
selected_types = st.sidebar.multiselect('Employment Type', available_types, default = available_types)

available_company_sizes = sorted(df['company_size'].unique())
selected_company_sizes = st.sidebar.multiselect('Company Size', available_company_sizes, default = available_company_sizes)

filtered_df = df[
    (df['work_year'].isin(selected_years)) &
    (df['experience_level'].isin(selected_experiences)) &
    (df['employment_type'].isin(selected_types)) &
    (df['company_size'].isin(selected_company_sizes))
]

st.title('🎲 Data Science Salaries Dashboard')
st.markdown('Explore the salaries in Data Science for the last years. Use the filters on your left.')
st.subheader("Important KPIs (Annual USD Salary)")

if not filtered_df.empty:
    average_salary = filtered_df['salary_in_usd'].mean()
    max_salary = filtered_df['salary_in_usd'].max()
    total_lines = filtered_df.shape[0]
    top_job_title = filtered_df['job_title'].mode()[0]
else:
    average_salary, median_salary, max_salary, total_lines, top_job_title = 0, 0, 0, ""

col1, col2, col3, col4 = st.columns(4)
col1.metric('Average Salary', f"${average_salary:,.0f}")
col2.metric('Max Salary', f"${max_salary:,.0f}")
col3.metric('Total', f"{total_lines:,}")
col4.metric('Most Frequent Job Title', top_job_title)

st.markdown("---")
st.subheader('Graphs')

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    if not filtered_df.empty:
        job_graph = px.bar(
            filtered_df.groupby('job_title')['salary_in_usd'].mean().nlargest(10).sort_values(ascending = True).reset_index(),
            x = 'salary_in_usd',
            y = 'job_title',
            orientation = 'h',
            title = 'Top 10 job titles / average salary',
            labels = {'salary_in_usd': 'Average Annual Salary (USD)', 'job_title': ''}
        )
        job_graph.update_layout(title_x = 0.1, yaxis = {'categoryorder':'total ascending'})
        st.plotly_chart(job_graph, use_container_width = True)
    else:
        st.warning('No data where found to show in this graph.')

with col_graf2:
    if not filtered_df.empty:
        hist_graph = px.histogram(
            filtered_df,
            x = 'salary_in_usd',
            nbins = 30,
            title = 'Distribution of annual salaries',
            labels = {'salary_in_usd': 'Salary Range: (USD)', 'count': ''}
        )
        hist_graph.update_layout(title_x = 0.1)
        st.plotly_chart(hist_graph, use_container_width = True)
    else:
        st.warning('No data where found to show in this graph.')

col_graf3, col_graf4 = st.columns(2)

with col_graf3:
    if not filtered_df.empty:
        remote_count = filtered_df['remote_ratio'].value_counts().reset_index()
        remote_count.columns = ['remote_ratio', 'count']
        remote_graph = px.pie(
            remote_count,
            names = 'remote_ratio',
            values = 'count',
            title = 'Proportion of job types',
            hole = 0.5  
        )
        remote_graph.update_traces(textinfo = 'percent+label')
        remote_graph.update_layout(title_x = 0.1)
        st.plotly_chart(remote_graph, use_container_width = True)
    else:
        st.warning('No data where found to show in this graph.')

def iso2_to_iso3(code):
    try:
        return pc.countries.get(alpha_2 = code).alpha_3
    except:
        return None

filtered_df['iso3_residence'] = filtered_df['employee_residence'].apply(iso2_to_iso3)

with col_graf4:
    if not filtered_df.empty:
        df_ds = filtered_df[filtered_df['job_title'] == 'Data Scientist']
        countries_ds_average = df_ds.groupby('iso3_residence')['salary_in_usd'].mean().reset_index()
        countries_graph = px.choropleth(countries_ds_average,
            locations = 'iso3_residence',
            color = 'salary_in_usd',
            color_continuous_scale = 'rdylgn',
            title = 'Average Salary for a Data Scientist for country',
            labels = {'salary_in_usd': 'Average Salary (USD)', 'iso3_residence': 'Country'})
        countries_graph.update_layout(title_x = 0.1)
        st.plotly_chart(countries_graph, use_container_width = True)
    else:
        st.warning('No data where found to show in this graph.')

st.subheader('Detailed Data')
st.dataframe(filtered_df)