# Retail Sales Analysis, 2025 (synthetic data)

## Questions
1. Which categories drive revenue and profit?
2. How do sales vary by month and region?
3. Do discounts hurt profitability?

## Cleaning
Removed 50 duplicate rows and labelled 100 missing regions as "Unknown".

## Results
Total revenue: ₹37,338,247. Total profit: ₹6,594,312.
Peak month: 10. Lowest month: 4.

### Category
```
                revenue     profit  margin_%
category                                    
Clothing      6150705.1  2089703.4      34.0
Electronics  22641825.9  2692092.4      11.9
Grocery       1646098.5   157885.2       9.6
Home          6899617.1  1654630.9      24.0
```

### Region
```
           revenue     profit  margin_%
region                                 
East     9135827.5  1640347.2      18.0
North    8600086.4  1512714.4      17.6
South    9129941.4  1617182.1      17.7
Unknown   732419.0   125823.7      17.2
West     9739972.2  1698244.6      17.4
```

### Discount
```
             revenue     profit  margin_%
discount                                 
0.0       20261401.5  4779772.6      23.6
0.1        8821426.1  1389817.6      15.8
0.2        5641770.7   398561.9       7.1
0.3        2613648.2    26159.9       1.0
```

## Conclusions
1. Electronics drives the most revenue and profit, but Clothing has the highest margin (34.0%).
2. Sales peak in October and are lowest in April. West leads on revenue, though the four regions are close.
3. Yes. Margin falls from 23.6% with no discount to 1.0% at 30%, so discounts above 20% should be limited.
