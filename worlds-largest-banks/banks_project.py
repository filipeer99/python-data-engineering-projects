# Code for ETL operations on Largest Banks data

# Importing the required libraries
import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import sqlite3
from datetime import datetime


def log_progress(message):
    ''' This function logs the mentioned message of a given stage of the
    code execution to a log file. Function returns nothing'''

    timestamp_format = '%Y-%h-%d-%H:%M:%S'  # Year-Monthname-Day-Hour:Minute:Second
    now = datetime.now()
    timestamp = now.strftime(timestamp_format)
    with open(log_file, 'a') as f:
        f.write(timestamp + ' : ' + message + '\n')


def extract(url, table_attribs):
    ''' This function aims to extract the required
    information from the website and save it to a data frame. The
    function returns the data frame for further processing. '''

    page = requests.get(url).text
    data = BeautifulSoup(page, 'lxml')

    # Primeira tabela da página = "By market capitalization"
    tables = data.find_all('tbody')
    rows = tables[0].find_all('tr')

    records = []
    for row in rows:
        col = row.find_all('td')
        if len(col) != 0:  # a linha de cabeçalho só tem <th>, então é ignorada
            bank_name = col[1].get_text(strip=True)
            market_cap = float(col[2].contents[0][:-1])  # remove o '\n' do final
            records.append({table_attribs[0]: bank_name,
                            table_attribs[1]: market_cap})

    df = pd.DataFrame(records, columns=table_attribs)
    return df


def transform(df, csv_path):
    ''' This function accesses the CSV file for exchange rate
    information, and adds three columns to the data frame, each
    containing the transformed version of Market Cap column to
    respective currencies'''

    # Lê o CSV de câmbio e transforma em dicionário {moeda: taxa}
    exchange_df = pd.read_csv(csv_path)
    exchange_rate = exchange_df.set_index('Currency').to_dict()['Rate']

    # Garante que cada taxa é float
    gbp_rate = float(exchange_rate['GBP'])
    eur_rate = float(exchange_rate['EUR'])
    inr_rate = float(exchange_rate['INR'])

    # Converte o valor em USD para cada moeda, com 2 casas decimais
    df['MC_GBP_Billion'] = [np.round(x * gbp_rate, 2) for x in df['MC_USD_Billion']]
    df['MC_EUR_Billion'] = [np.round(x * eur_rate, 2) for x in df['MC_USD_Billion']]
    df['MC_INR_Billion'] = [np.round(x * inr_rate, 2) for x in df['MC_USD_Billion']]

    return df


def load_to_csv(df, output_path):
    ''' This function saves the final data frame as a CSV file in
    the provided path. Function returns nothing.'''

    df.to_csv(output_path)


def load_to_db(df, sql_connection, table_name):
    ''' This function saves the final data frame to a database
    table with the provided name. Function returns nothing.'''

    df.to_sql(table_name, sql_connection, if_exists='replace', index=False)


def run_query(query_statement, sql_connection):
    ''' This function runs the query on the database table and
    prints the output on the terminal. Function returns nothing. '''

    print(query_statement)
    query_output = pd.read_sql(query_statement, sql_connection)
    print(query_output)

# Declaring known values
url = 'https://web.archive.org/web/20230908091635/https://en.wikipedia.org/wiki/List_of_largest_banks'
table_attribs = ['Name', 'MC_USD_Billion']
final_table_attribs = ['Name', 'MC_USD_Billion', 'MC_GBP_Billion', 'MC_EUR_Billion', 'MC_INR_Billion']
exchange_rate_csv = './exchange_rate.csv'
output_csv_path = './Largest_banks_data.csv'
db_name = 'Banks.db'
table_name = 'Largest_banks'
log_file = 'code_log.txt'

log_progress('Preliminaries complete. Initiating ETL process')

df = extract(url, table_attribs)
# print(df)
log_progress('Data extraction complete. Initiating Transformation process')

df = transform(df, exchange_rate_csv)
print(df)
print(df['MC_EUR_Billion'][4])  # quiz: 5º maior banco em bilhões de EUR
log_progress('Data transformation complete. Initiating Loading process')

load_to_csv(df, output_csv_path)
log_progress('Data saved to CSV file')

sql_connection = sqlite3.connect(db_name)
log_progress('SQL Connection initiated')

load_to_db(df, sql_connection, table_name)
log_progress('Data loaded to Database as a table, Executing queries')

# 1. Conteúdo da tabela inteira
query_statement = f"SELECT * FROM {table_name}"
run_query(query_statement, sql_connection)

# 2. Média do market cap em bilhões de GBP
query_statement = f"SELECT AVG(MC_GBP_Billion) FROM {table_name}"
run_query(query_statement, sql_connection)

# 3. Nomes dos 5 primeiros bancos
query_statement = f"SELECT Name FROM {table_name} LIMIT 5"
run_query(query_statement, sql_connection)

log_progress('Process Complete')

sql_connection.close()
log_progress('Server Connection closed')
