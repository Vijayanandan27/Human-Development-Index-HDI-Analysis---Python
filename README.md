🌍 Human Development Index (HDI) Analysis

This project explores the Human Development Index (HDI) dataset to analyze global development trends, inequality gaps, and the key drivers of human progress.
The dataset was provided by Maven Analytics, offering a real-world perspective on how education, health, and income interact to shape human development.

📊 Objectives

Understand the relationship between HDI and its sub-components

Identify key drivers of HDI

Explore inequality in development using IHDI

Cluster countries by development stages

Detect outliers (wealthy but low HDI, or low GDP but high HDI nations)

Build a regression model to explain HDI variation

🔎 Analysis & Insights
1. Correlation & Drivers of HDI

Strongest correlations observed with education index and life expectancy

GNI per capita matters, but less than social indicators

2. Clustering Countries

Applied KMeans clustering on standardized GDP & HDI values

Segmented countries into:

Developed

Developing

Lagging

3. Inequality-Adjusted HDI (IHDI) Gap

Calculated loss in development due to inequality

Top 10 countries with highest inequality gaps visualized in bar chart

4. Regional Convergence

Compared HDI trends across world regions

Identified regions catching up faster despite lower incomes

5. Regression Analysis

Built a linear regression model with predictors:

GDP per capita

Education Index

Life Expectancy

Found that education and life expectancy explain more HDI variation than income alone

6. Outlier Detection

High GDP, low HDI → wealth not translating into human progress

Low GDP, high HDI → strong investments in health & education

📈 Visualizations

Correlation heatmaps (HDI & sub-components)

Cluster scatterplots (GDP vs HDI)

Bar charts (inequality-adjusted gaps)

Regional line plots (HDI trends)

⚙️ Tech Stack

Python

Pandas, NumPy (data manipulation)

Matplotlib, Seaborn (visualizations)

Scikit-learn (clustering, regression)
