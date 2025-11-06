#!/usr/bin/env python
# coding: utf-8

# In[3]:


import kagglehub

# Download latest version
path = kagglehub.dataset_download("vivekkumarkamat/vendor-performance-analysis")

print("Path to dataset files:", path)


# In[2]:


get_ipython().system('pip install kagglehub')


# In[1]:


import pandas as pd
import os


# In[2]:


from sqlalchemy import create_engine

engine = create_engine('sqlite:///inventory.db')


# In[24]:


for file in os.listdir("C:/Users/Shashidhar/.cache/kagglehub/datasets/vivekkumarkamat/vendor-performance-analysis/versions/1"):
    if '.csv' in file:
        df=pd.read_csv("C:/Users/Shashidhar/.cache/kagglehub/datasets/vivekkumarkamat/vendor-performance-analysis/versions/1/"+file)
        print(df.shape)
        ingest_data(df,file[:-4],engine)


# In[3]:


def ingest_data(df,table_name,engine):
    df.to_sql(table_name,con=engine,if_exists='replace',index=False)


# In[4]:


import logging


# In[5]:


##eda


# In[6]:


import sqlite3


# In[7]:


conn=sqlite3.connect('inventory.db')


# In[8]:


tables=pd.read_sql_query('SELECT name FROM sqlite_master WHERE type="table"',conn)


# In[9]:


tables


# In[10]:


for table in tables['name']:
    print('-'*50,f'{table}','-'*50)
    print('count of records',pd.read_sql(f'select count(*) as count from "{table}"',conn)['count'].values[0])
    display(pd.read_sql(f'select * from "{table}" limit 5',conn))


# In[11]:


purchases=pd.read_sql_query("select * from 'purchases - Copy' where VendorNumber=388",conn)
purchases


# In[12]:


purchase_prices=pd.read_sql_query("select * from 'purchase_prices - Copy' where VendorNumber=388",conn)
purchase_prices


# In[13]:


invoice=pd.read_sql_query("select * from 'vendor_invoice - Copy' where VendorNumber=388",conn)
invoice


# In[14]:


sales=pd.read_sql_query("select * from 'sales - Copy' where VendorNo=388",conn)
sales


# In[15]:


purchases.groupby(['Brand','PurchasePrice'])[['Quantity','Dollars']].sum()


# In[16]:


invoice['PONumber'].nunique()


# In[17]:


sales.groupby('Brand')['SalesDollars','SalesPrice','SalesQuantity'].sum()


# In[18]:


freight_summary=pd.read_sql("""select VendorNumber,SUM(Freight) as FreightCost 
from 'vendor_invoice - Copy'
group by VendorNumber""",conn)
freight_summary


# In[19]:


pd.read_sql("""select
p.VendorNumber,
p.VendorName,
p.Brand,
p.PurchasePrice,
pp.Volume,
pp.Price as acctualprice,

sum(p.Quantity) as totalpurchase,
sum(p.Dollars) as totaldollars
from "purchases - Copy" p
join "purchase_prices - Copy" pp
on p.Brand=pp.Brand
where p.PurchasePrice >0
group by p.VendorName,p.VendorNumber,p.Brand
order by totaldollars""",conn)


# In[20]:


sales.columns


# In[21]:


pd.read_sql("""select
VendorNo,
Brand,
sum(SalesDollars) as totalsalesdollars,
sum(SalesPrice) as toatlsalesprice,
sum(SalesQuantity) as totalsalesquantity,
sum(ExciseTax) as totaltax
from 'sales - Copy' 
group by VendorNo,Brand
order by totalsalesdollars""",conn)


# In[ ]:


import time
start=time.time()
final=pd.read_sql("""select
pp.VendorNumber,
pp.Brand,
pp.Price as acctualprice,
pp.PurchasePrice,
sum(s.SalesQuantity) as totalsalesqunatity,
sum(s.SalesDollars) as totalsalesdollars,
sum(s.SalesPrice) as totalsalesprice,
sum(s.ExciseTax) as totaltax,
sum(vi.Quantity) as totalPurchasequantity,
sum(vi.Dollars) as totalpurchasedollars,
sum(vi.Freight) as totalfreightcost
from 'purchase_prices - Copy' pp
join 'sales - Copy' s
    on pp.VendorNumber=s.VendorNo
    and pp.Brand=s.Brand
join 'vendor_invoice - Copy'vi
    on pp.VendorNumber=vi.VendorNumber
group by pp.VendorNumber,pp.Brand,pp.Price,pp.PurchasePrice""",conn)
end=time.time()


# In[21]:


sales_summary=pd.read_sql("""with freightsummary as (
select 
VendorNumber,
SUM(Freight) as FreightCost 
from 'vendor_invoice - Copy'
group by VendorNumber
),


PurchaseSummary as(select
p.VendorNumber,
p.VendorName,
p.Brand,
p.PurchasePrice,
p.Description,
pp.Volume,
pp.Price as acctualprice,

sum(p.Quantity) as totalpurchase,
sum(p.Dollars) as totaldollars
from "purchases - Copy" p
join "purchase_prices - Copy" pp
on p.Brand=pp.Brand
where p.PurchasePrice >0
group by p.VendorName,p.VendorNumber,p.Brand,p.Description,p.PurchasePrice,pp.Price,PP.Volume
order by totaldollars
),


SalesSummary as(select
VendorNo,
Brand,
sum(SalesDollars) as totalsalesdollars,
sum(SalesPrice) as toatlsalesprice,
sum(SalesQuantity) as totalsalesquantity,
sum(ExciseTax) as totaltax
from 'sales - Copy' 
group by VendorNo,Brand
)

select
ps.VendorName,
ps.VendorNumber,
ps.Brand,
ps.Description,
ps.PurchasePrice,
ps.Volume,
ps.totalpurchase,
ps.totaldollars,
ss.totalsalesdollars,
ss.toatlsalesprice,
ss.totalsalesquantity,
ss.totaltax,
fs.FreightCost


from PurchaseSummary as ps
left join SalesSummary  ss
on ps.VendorNumber=ss.VendorNo
and ps.Brand=ss.Brand
left join freightsummary fs
on ps.VendorNumber=fs.VendorNumber
order by ps.totaldollars desc
""",conn)


# In[22]:


sales_summary


# In[23]:


sales_summary.isnull().sum()


# In[24]:


sales_summary['VendorName'].unique()


# In[25]:


sales_summary['Volume']=sales_summary['Volume'].astype('float64')


# In[26]:


sales_summary.fillna(0,inplace=True)


# In[27]:


sales_summary['VendorName']=sales_summary['VendorName'].str.strip()


# In[28]:


sales_summary['VendorName'].unique()


# In[83]:


sales_summary['GrossProfit']=sales_summary['totalsalesdollars']-sales_summary['totaldollars']


# In[84]:


sales_summary['GrossProfit'].min()


# In[99]:


sales_summary['Profitmargin']=(sales_summary['GrossProfit']/sales_summary['totalsalesdollars'])*100


# In[100]:


sales_summary['StockTurnover']=sales_summary['totalsalesquantity']/sales_summary['totalpurchase']


# In[101]:


sales_summary['Salestopurchase']=sales_summary['totalsalesdollars']/sales_summary['totalpurchase']


# In[102]:


sales_summary.columns


# In[103]:


import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import sqlite3
from scipy.stats import ttest_ind
import scipy.stats as stats


# In[104]:


conn=sqlite3.connect('inventory.db')

df1=sales_summary


# In[105]:


df1.describe()


# In[106]:


num_cols=df1.select_dtypes(include=np.number).columns
plt.figure(figsize=(15,15))
for i,col in enumerate(num_cols):
    plt.subplot(4,4,i+1)
    sns.histplot(df1[col],kde=True,bins=30)
    plt.title(col)
plt.tight_layout()
plt.show()


# In[107]:


plt.figure(figsize=(15,15))
for i,col  in enumerate(num_cols):
    plt.subplot(4,4,i+1)
    sns.boxplot(y=df1[col])
    plt.title(col)
plt.tight_layout()
plt.show()


# In[108]:


df1.to_sql("df1", conn, if_exists="replace", index=False)


# SELECTING data where profit,gross>0

# In[109]:


df1=pd.read_sql("""select * 
from df1 
where 
GrossProfit>0
and Profitmargin>0
and totalsalesquantity>0
""",conn)
df1


# In[110]:


num_cols=df1.select_dtypes(include=np.number).columns
plt.figure(figsize=(15,15))
for i,col in enumerate(num_cols):
    plt.subplot(4,4,i+1)
    sns.histplot(df1[col],kde=True,bins=30)
    plt.title(col)
plt.tight_layout()
plt.show()


# In[111]:


categorical_cols=['VendorName','Description']

plt.figure(figsize=(12,9))
for i,cols in enumerate(categorical_cols):
    plt.subplot(1,2,i+1)
    sns.countplot(y=df1[col],order=df1[col].value_counts().index[:10])
    plt.title(f"count plot of {col}")
plt.tight_layout()
plt.show()


# In[112]:


df1


# In[113]:


plt.figure(figsize=(12,10))
corr_matrix=df1[num_cols].corr()
sns.heatmap(corr_matrix,annot=True,fmt=".2f",cmap="coolwarm",linewidths=.6)
plt.title("correlation heatmap")
plt.show()


# The variable corresponding to the last row/column seems to have strong correlations with at least one other variable (0.50 and 0.55).
# 
# The variable corresponding to the second row/column has a strong positive correlation with the last variable (0.55) and a weak negative correlation with others (-0.02, -0.05, etc.).
# 

# In[114]:


performance=df1.groupby('Description').agg({
'totalsalesdollars':'sum',
'Profitmargin':'mean'}).reset_index()


# In[115]:


low_margin_threshold=performance['totalsalesdollars'].quantile(.15)
high_margin_threshold=performance['Profitmargin'].quantile(.85)


# In[116]:


low_margin_threshold


# In[117]:


high_margin_threshold


# In[118]:


target=performance[
    (performance['totalsalesdollars']<=low_margin_threshold)&
    (performance['Profitmargin']<=high_margin_threshold)
    
]
print("target brands :")
display(target.sort_values('totalsalesdollars'))


# In[119]:


plt.figure(figsize=(10,6))
sns.scatterplot(data=performance,x='totalsalesdollars',y='Profitmargin',color="blue",label="all brands",alpha=.2)
sns.scatterplot(data=target,x='totalsalesdollars',y='Profitmargin',color="red",label="target brands")

plt.axhline(high_margin_threshold,linestyle='--',color='black',label='high margin threshold')
plt.axvline(low_margin_threshold,linestyle='--',color='black',label='low margin threshold')

plt.xlabel("total sales $")
plt.ylabel("profit margin %")
plt.title("brands for adjustments")
plt.legend()
plt.grid(True)
plt.show()


# In[120]:


top_vendors=df1.groupby("VendorName")["totalsalesdollars"].sum().nlargest(10)
top_brands=df1.groupby("Description")["totalsalesdollars"].sum().nlargest(10)


# In[121]:


plt.figure(figsize=(15,12))
plt.subplot(1,2,1)
ax1=sns.barplot(y=top_vendors.index,x=top_vendors.values,palette="Blues_r")
plt.title("Top 10 vendors by sales")

for bar in ax1.patches:
    ax1.text(bar.get_width()+(bar.get_width()*.02),
        bar.get_y()+bar.get_height()/2,
        bar.get_width(),
        ha='left',va='center',fontsize=10,color='black')


plt.subplot(1,2,2)
ax2=sns.barplot(y=top_brands.index.astype(str),x=top_brands.values,palette="Reds_r")
plt.title("Top 10 brand by sales")

for bar in ax2.patches:
    ax1.text(bar.get_width()+(bar.get_width()*.02),
        bar.get_y()+bar.get_height()/2,
        bar.get_width(),
        ha='left',va='center',fontsize=10,color='black')
    
    
plt.tight_layout()
plt.show()
    


# In[122]:


vendor_performance=df1.groupby('VendorName').agg({
    'totalpurchase':'sum',
    'GrossProfit':'sum',
    'totalsalesdollars':'sum'
}).reset_index()
    
    


# In[123]:


vendor_performance['purchasecontribution']=vendor_performance['totalpurchase']/vendor_performance['totalpurchase'].sum()*100


# In[124]:


vendor_performance=round(vendor_performance.sort_values('purchasecontribution',ascending=False),2)


# In[125]:


top_vendors=vendor_performance.head(10).copy()


# In[126]:


top_vendors['purchasecontribution'].sum()
top_vendors['cumulativecontribution']=top_vendors['purchasecontribution'].cumsum()
top_vendors


# In[127]:


fig,ax1=plt.subplots(figsize=(10,6))
sns.barplot(x=top_vendors['VendorName'],y=top_vendors['purchasecontribution'],palette='mako',ax=ax1)
for i,value in enumerate(top_vendors['purchasecontribution']):
    ax1.text(i,value-1,f"{value}%",ha='center',fontsize=10,color='white')
    
ax2=ax1.twinx()
ax2.plot(top_vendors['VendorName'],top_vendors['cumulativecontribution'],color='Red',marker='o',linestyle='dashed',label='Cumulativecontribution')

ax1.set_xticklabels(top_vendors['VendorName'],rotation=90)
ax1.set_ylabel('Purchasecontribution',color='blue')
ax2.set_ylabel('cumulativecontribution',color='red')
ax1.set_xlabel('Vendors')
ax1.set_title('paetro chart:vendor contribution')

ax2.axhline(y=100,color='grey',linestyle='dashed',alpha=.7)
ax2.legend(loc='upper right')

plt.tight_layout()
plt.show


# In[128]:


df1['unitpurchaseprice']=df1['totaldollars']/df1['totalpurchase']


# In[129]:


df1['ordersize']=pd.qcut(df1['totalpurchase'],q=3,labels={"Small","Medium","Large"})


# In[130]:


df1.groupby('ordersize')[['unitpurchaseprice']].mean()


# In[131]:


plt.figure(figsize=(10,8))
sns.boxplot(data=df1,x='ordersize',y="unitpurchaseprice",palette='Set2')
plt.title("Impact of bulk purchase")
plt.xlabel("Order size")
plt.ylabel("avg unit purchase price")
plt.tight_layout()
plt.show()


# purchasing in bulk-->less per unit price

# In[132]:


df1[df1['StockTurnover']<1].groupby('VendorName')[['StockTurnover']].mean().sort_values('StockTurnover',ascending=True).head(10)


# In[133]:


df1['Unsoldinventoryval']=df1['totalpurchase']-df1['totalsalesquantity']*df1['PurchasePrice']


# In[134]:


top_threshold=df1['totalsalesdollars'].quantile(.75)
low_threshold=df1['totalsalesdollars'].quantile(.25)


# In[135]:


top_vendors=df1[df1['totalsalesdollars']>=top_threshold]['Profitmargin'].dropna()
low_vendors=df1[df1['totalsalesdollars']<=low_threshold]['Profitmargin'].dropna()


# In[136]:


top_vendors


# In[137]:


def confidence_interval(data,confidence=.95):
    mean_val=np.mean(data)
    std_err=np.std(data,ddof=1)/np.sqrt(len(data))
    t_critical=stats.t.ppf((1+confidence)/2,df=len(data)-1)
    margin_of_error=t_critical*std_err
    return mean_val,mean_val-margin_of_error,mean_val+margin_of_error


# In[138]:


top_mean,top_lower,top_upper=confidence_interval(top_vendors)
low_mean,low_lower,low_upper=confidence_interval(low_vendors)

plt.figure(figsize=(12,8))
sns.histplot(top_vendors,kde=True,color='Blue',bins=30,alpha=.5,label='top_vendors')
plt.axvline(top_lower,color='blue',linestyle='--',label=f"top lower:{top_lower:.2f}")
plt.axvline(top_mean,color='blue',linestyle='--',label=f"top mean:{top_mean:.2f}")
plt.axvline(top_upper,color='blue',linestyle='--',label=f"top upper:{top_upper:.2f}")

sns.histplot(low_vendors,kde=True,color='Red',bins=30,alpha=.5,label='low_vendors')
plt.axvline(low_lower,color='Red',linestyle='--',label=f"low lower:{low_lower:.2f}")
plt.axvline(low_mean,color='Red',linestyle='--',label=f"low mean:{low_mean:.2f}")
plt.axvline(low_upper,color='Red',linestyle='--',label=f"low upper:{low_upper:.2f}")

plt.title("confidence interval comparison:low v top vendors")
plt.xlabel("Profit margin(%)")
plt.ylabel("frequency")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()


# In[140]:


df1.to_csv('finalsalessummarydata.csv', index=False)


# In[141]:


df1


# In[ ]:





# In[ ]:




