# -*- coding: utf-8 -*-
"""
Created on Sat Aug 23 18:26:46 2025

@author: admin
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re
from scipy.stats import zscore

# load data set

hdi1 = pd.read_csv(r"C:\Users\admin\Desktop\Python Practice\Project 4 (World Economic Indicators)\HDI 1.csv")
hdi2 = pd.read_csv(r"C:\Users\admin\Desktop\Python Practice\Project 4 (World Economic Indicators)\HDI 2.csv")
WB = pd.read_excel(r"C:\Users\admin\Desktop\Python Practice\Project 4 (World Economic Indicators)\WorldBank.xlsx", 'Development Indicators')

hdi1.info()
hdi1.describe()
hdi2.info()
hdi2.describe()


# Meging the Dataset

hdi = pd.merge(hdi1, hdi2, on='iso3', how='inner')
hdi.info()
hdi2.describe()

print(hdi.columns.tolist())
 # reshaping HDI dataset (Melt the Dataset)
    
id_cols = ['iso3', 'country_x', 'hdicode_x','region_x']

hdi_long = hdi.melt(id_vars=id_cols, var_name = 'indicator year' , value_name ='value')

hdi_long[['indicator', 'year']] = hdi_long['indicator year'].str.rsplit('_', n=1, expand=True)

hdi_long.drop(columns=['indicator year'], inplace=True)

hdi_long.info()

hdi_long=hdi_long[['iso3', 'country_x', 'region_x', 'year', 'indicator', 'value']]

hdi_wide = hdi_long.pivot(index = ['iso3', 'country_x', 'region_x', 'year'], 
 columns = 'indicator',values='value').reset_index()

hdi_wide.info()

hdi_wide.head(10)

# Merge hdi with WB data

hdi_wide = hdi_wide.rename(columns={'iso3' : 'Country Code', 'year' : 'Year'})

WB['Year'] = WB['Year'].astype(int)
hdi_wide['Year']=pd.to_numeric(hdi_wide['Year'], errors='coerce')
hdi_wide=hdi_wide.dropna(subset=['Year'])
hdi_wide.loc[:,'Year'] = hdi_wide['Year'].astype(int)

wci = WB.merge(hdi_wide, on=['Country Code', 'Year'], how='left')

wci.isnull().sum()

wci = wci.drop(columns=['country_x', 'region_x', 'country'])

wci.info()
WB.info()

# Converting object data type into float

id_cols = ['Country Name', 'Country Code', 'Region', 'IncomeGroup', 'Year']
num_cols = [col for col in wci.columns if col not in id_cols]

for col in num_cols:
    wci[col] = pd.to_numeric(wci[col], errors ='coerce')
    
wci = wci.dropna(axis = 1, how = 'all')

#wci = wci.fillna(axis =1 , how ='mean')

#3. Exploratory Data Analysis (EDA) Tasks

wci.describe()  #summary statistics

wci['Country Name'].unique()

Unique_countries = wci['Country Name'].nunique() ## Count unique countries

Min_Year = wci['Year'].min() #Min year
Max_Year = wci['Year'].max() #Max year

print(f"No. of Unique countries:", Unique_countries) 

print(f"Year Range: {Min_Year} - {Max_Year}") 

#Check missing values after merge (heatmap or table).

missing_table = wci.isnull().sum().reset_index() # count the missing values

missing_table.columns = ['Columns', 'Missing values'] #assignimng column name

missing_table['% missing values'] = (missing_table['Missing values'] / len(wci)) * 100 #adding new column missing %

missing_table.sort_values(by='% missing values', ascending = False, inplace = True) #sort the missing table

missing_table.head(20) # show the top 20

plt.figure(figsize=12,10)) #Careting heatmap
sns.heatmap(wci.isnull(), cbar=True, cmap='viridis')
plt.title('Missing values', fontsize = 16)
plt.show()

#Task 2: Global Trends

avg_HDI_peryear = (wci.groupby('Year')['hdi'].mean()) * 100

avg_GDPpercapita = wci.groupby('Year')['GDP per capita (USD)'].mean()

global_trends=wci.groupby('Year').agg({'hdi' : 'mean', 'GDP per capita (USD)' : 'mean' }).reset_index()

global_trends.rename(columns={'hdi':'Avg HDI', 'GDP per capita (USD)':'Avg GDP per capita (USD)'}, inplace=True)


print(global_trends.head())

#visualization

plt.figure(figsize=(10,6))
plt.plot(global_trends['Year'], global_trends['Avg HDI'], label='Avergae HDI', marker='o')
plt.plot(global_trends['Year'], global_trends['Avg GDP per capita (USD)'], label='Avg GDP per capita (USD)', marker='o')
plt.title('Global Trends: HDI vs GDP per Capita')
plt.xlabel('Year')
plt.ylabel('Value')
plt.legend()
plt.show()

#Task 3: Regional Analysis

latest_year = wci['Year'].max()

regional_HDI = (wci[wci['Year'] == latest_year].groupby('Region')[['hdi']].mean()*100).reset_index() #covert series into DF

regional_HDI.columns=['Region', 'Avergae Regional HDI'] #rename columns

Top_3 = regional_HDI.sort_values(by='Avergae Regional HDI', ascending=False).head(3)

Bottom_3 = regional_HDI.sort_values(by='Avergae Regional HDI', ascending=False).tail(3)

print(f'Top five regions by avergae HDI:\n', Top_3)

print(f'Bottom five regions by avergae HDI:\n', Bottom_3)


# Highlight Top 3 (green), Bottom 3 (red), Others (blue)

regional_HDI['Color']= 'blue'
regional_HDI.loc[regional_HDI['Region'].isin(Top_3['Region']),'Color'] = 'green'
regional_HDI.loc[regional_HDI['Region'].isin(Bottom_3['Region']), 'Color'] ='red'

#Creating chart 
 # matplot
plt.figure(figsize=(16,10))
plt.bar(regional_HDI['Region'], regional_HDI['Avergae Regional HDI'], color=regional_HDI['Color'])
plt.xlabel('Region')
plt.ylabel('Average regional HDI')
plt.title(f'Avergae regional HDI by Region({latest_year})')
plt.xticks(rotation=45)
plt.show()

#sns
plt.figure(figsize=(16,10))
sns.barplot(data=regional_HDI, x='Region', y='Avergae Regional HDI', palette=regional_HDI['Color'])
plt.title(f'Mean HDI by Region in {latest_year}')
plt.ylabel('Mean HDI')
plt.xlabel('Region')
plt.show()


wci.info()

#Task 4: Correlation Analysis

# Select subset of data

indicators = wci[['hdi', 'GDP per capita (USD)', 'Birth rate, crude (per 1,000 people)', 'Death rate, crude (per 1,000 people)']].copy()

corr_matrix= indicators.corr()

print(corr_matrix)

plt.figure(figsize=(10,8))
sns.heatmap(corr_matrix, annot = True, cmap='coolwarm', vmin=-1, vmax=1)
plt.title("Correlation between HDI and Key Indicators")
plt.show()

#Task 5: Country-level Trends
    #Step 1: Filter the 5 countries
        Countries = ['India', 'China', 'United States', 'Brazil', 'Nigeria']
        country_data = wci[wci['Country Name'].isin(Countries)]
        
    #Step 2: HDI Trend over Time (Line Chart)
        plt.figure(figsize=(16,12))
        sns.lineplot(country_data, x='Year', y='hdi', hue='Country Name', markers='o')
        plt.title("HDI Trend Over Time (India, China, USA, Brazil, Nigeria")
        plt.xlabel('Year')
        plt.ylabel('HDI')
        plt.legend(title='Country')
        plt.show()
        
    #Step 3: GDP vs HDI Scatter Plot
        plt.figure(figsize=(16,12))
        sns.scatterplot(
            country_data, 
            x='GDP per capita (USD)', 
            y='hdi', 
            hue='Country Name', style='Country Name', s=100)
        plt.title("GDP vs HDI (India, China, USA, Brazil, Nigeria)")
        plt.xlabel("GDP per capita (USD)")
        plt.ylabel("HDI")
        plt.legend(title="Country")
        plt.show()
        
# Phase 4: Key Insights & KPIs      

       #Task 1: Top & Bottom 10 Countries by HDI (Latest Year)
       
       latest_year = wci['Year'].max()
       Country_HDI = wci[wci['Year']==latest_year].groupby('Country Name')['hdi'].mean().reset_index().sort_values(by='hdi', ascending=False)
       
       Top_10 = Country_HDI.head(10)
       Bot_10 = Country_HDI.tail(10)
       
       print(f"Top 10 countries by avergae hdi({latest_year}) \n", Top_10)
       print(f"Bottom 10 countries by avergae hdi({latest_year}) \n", Bot_10)

       #Task 2: Countries with Largest HDI Growth (20 Years)
       
       Current_Year=wci['Year'].max()
       Start_year= Current_Year - 20
       
       Current_Year_HDI = wci[wci['Year']==latest_year].groupby(['Country Name', 'Year'])['hdi'].mean().reset_index().sort_values(by='Country Name', ascending=True)
       Start_Year_HDI = wci[wci['Year']==Start_year].groupby(['Country Name', 'Year'])['hdi'].mean().reset_index().sort_values(by='Country Name', ascending=True)
       Current_Year_HDI['']
       
       HDI_growth = pd.merge(Start_Year_HDI, Current_Year_HDI, on='Country Name', how='inner')
       HDI_growth.columns=['Country Name', 'Start year', 'HDI_StartYear', 'Current Year','HDI_Currentyear']
       HDI_growth['Growth(%)'] = ((HDI_growth['HDI_Currentyear'] - HDI_growth['HDI_StartYear']) / HDI_growth['HDI_StartYear']) * 100
       HDI_growth.sort_values('Growth(%)', ascending=False, inplace=True)
       
       # Task 3: HDI Distribution by Region / Income Group
       HDI_reg_Income = wci.groupby(['IncomeGroup', 'Region'])['hdi'].mean().reset_index()
       HDI_reg_Income['hdi']=HDI_reg_Income['hdi'] * 100
       HDI_Pivot= HDI_reg_Income.pivot(index=['IncomeGroup'], columns='Region', values='hdi')
       income_order=["Low income", "Lower middle income", "Upper middle income", "High income"]
       HDI_Pivot= HDI_Pivot.reindex(income_order)
       
       # Heatmap
       plt.figure(figsize=(16,12))
       sns.heatmap(HDI_Pivot, annot=True, fmt=".2g", linewidth=0.5, cmap='RdYlGn')
       plt.title('HDI Distribution by Region / Income Group')
       plt.show()
       
       # Task 4: Outliers → High GDP vs Low HDI
       
       latest_year= wci['Year'].max()
       latest_data = wci[wci['Year']==latest_year][['Country Name', 'GDP per capita (USD)', 'hdi']] #Step 1: Select latest year data

       # Step 2: Scatter Plot (GDP vs HDI)
       plt.figure(figsize=(16,12))
       sns.scatterplot(latest_data, x='GDP per capita (USD)', y='hdi')
       plt.title(f"High GDP vs Low HDI- {latest_year}")
       plt.xlabel('GDP per capita (USD)')
       plt.ylabel('hdi')
       plt.xscale('log')
       plt.show()
       
       #Step 3: Detect Outliers
       latest_data=latest_data.dropna(subset=['GDP per capita (USD)','hdi'])
       
       latest_data['GDP_z'] = zscore(latest_data['GDP per capita (USD)'])
       latest_data['hdi_z'] = zscore(latest_data['hdi'])
       
       
       highgdp_lowhdi = latest_data[(latest_data['GDP_z'] > 1.5) & (latest_data['hdi_z']<-1)]
       lowgdp_highhdi = latest_data[(latest_data['GDP_z'] < -1) & (latest_data['hdi_z'] >1)]
  
 # Phase 5: Advanced Analysis    

  # Task 1. Clustering Countries by HDI & GDP
  
  from sklearn.preprocessing import StandardScaler
  from sklearn.cluster import KMeans
  
  cluster_data = latest_data[['Country Name', 'GDP per capita (USD)','hdi']].dropna()
  scaler = StandardScaler()
   scaled = scaler.fit_transform(cluster_date[['hdi','GDP per capita (USD)' ]])  
   
   kmeans=KMeans(n_clusters = 3, random_state=42, n_init=10)
   cluster_data['Cluster']= kmeans.fit_predict(scaled)   
   cluster_labels = {0 : "Developed", 1: "Developing", 2 : "Lagging"}
   cluster_data['Cluster'] = cluster_data['Cluster'].map(cluster_labels)
   
   print(cluster_data.groupby('Cluster')[['hdi', 'GDP per capita (USD)']].mean())
   
   plt.figure(figsize=(16,16))
  sns.scatterplot(cluster_data, x='hdi', y='GDP per capita (USD)', hue='Cluster', palette='Set1', s=100, alpha=0.8)
    
  plt.show()


#Task 4. Regional Convergence

regional_hdi = wci.groupby(['Region', 'Year'])['hdi'].mean().reset_index()

plt.figure(figsize=(16,10))
sns.lineplot(regional_hdi, x='Year', y='hdi', hue='Region', marker = 'o')
plt.show()      

hdi_spread = wci.groupby(['Region', 'Year'])['hdi'].std().reset_index()

  plt.figure(figsize=(16,10))
  sns.lineplot(hdi_spread, x='Year', y='hdi', hue='Region', marker = 'o')
  plt.show() 
    
#Task 5: Regression Analysis
import statsmodels.api as sm
reg_data = wci[['hdi', 'GDP per capita (USD)', 'Life expectancy at birth (years)', 'ineq_edu']].dropna()

x = reg_data[['GDP per capita (USD)', 'Life expectancy at birth (years)', 'ineq_edu']]
y = reg_data ['hdi']

x = sm.add_constant(x)

model = sm.OLS(y, x).fit()
    
print(model.summary()) 

reg_data['predicated_x'] = model.predict(x)
    
 plt.figure(figsize=(16,10))
 sns.scatterplot(reg_data, x= 'hdi', y='predicated_x', s=50, alpha=0.5)
 plt.show()
  
    
  
    
  
    
  
    
  
    
  
