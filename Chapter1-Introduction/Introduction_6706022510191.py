#!/usr/bin/env python
# coding: utf-8

# In[3]:


# !python -m pip install pandas numpy matplotlib

# In[4]:


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
df = pd.read_csv("dataset/employee_data.csv")
print(f"Shape: {df.shape}") # (600, 15)
print(df.isnull().sum()) # All zeros — no missing values
print(df.duplicated().sum()) # 0 duplicate rows

# In[14]:


# 1. Parse hire dates and compute tenure
df["HireDate"] = pd.to_datetime(df["HireDate"])
df["TenureYears"] = (pd.Timestamp("2024-01-01") - df["HireDate"]).dt.days / 365.25
# 2. Clip salary outliers using IQR
Q1, Q3 = df["Salary"].quantile([0.25, 0.75])
IQR = Q3 - Q1
df["Salary"] = df["Salary"].clip(Q1 - 1.5*IQR, Q3 + 1.5*IQR)
# 3. Ordinal encode Education
edu_order = {"High School":1, "Associate":2, "Bachelor":3,"Master":4, "PhD":5}
df["EducationLevel"] = df["Education"].map(edu_order)


# In[17]:


# Average salary by department
dept_salary = df.groupby("Department")["Salary"].mean().sort_values(ascending=False)
# Performance by education
edu_perf = df.groupby("Education")["PerformanceScore"].mean()
# Correlation matrix
corr = df[["Age","Salary","PerformanceScore","YearsExperience","TrainingHours"]].corr()
status_dist = df["Status"].value_counts()  # Replace "Status" with the exact column name

# In[20]:


fig, axes = plt.subplots(2, 2, figsize=(14, 8))

# Average salary by department
axes[0,0].barh(dept_salary.index, dept_salary.values)
axes[0, 0].set_title("Average Salary by Department")
axes[0, 0].set_xlabel("Salary (USD)")
axes[0, 0].set_ylabel("")

# Performance score distribution
axes[0, 1].hist(
    df["PerformanceScore"], bins=15, color="coral", edgecolor="black"
)
axes[0, 1].set_title("Distribution of Performance Scores")
axes[0, 1].set_xlabel("Performance Score")
axes[0, 1].set_ylabel("Frequency")

# Salary vs. years of experience
axes[1, 0].scatter(
    df["YearsExperience"], df["Salary"], alpha=0.5, color="seagreen"
)
axes[1, 0].set_title("Salary vs Years of Experience")
axes[1, 0].set_xlabel("Years of Experience")
axes[1, 0].set_ylabel("Salary (USD)")

# Employee status distribution
status_dist.plot(
    kind="pie",
    ax=axes[1, 1],
    autopct="%1.1f%%",
    startangle=0,
    colors=["#4CAF50", "#F44336", "#2196F3"],
)
axes[1, 1].set_title("Employee Status Distribution")
axes[1, 1].set_ylabel("")

fig.suptitle("Lab 1 — Employee Data Analytics Dashboard", fontweight="bold")
fig.tight_layout()
plt.show()
