# Spreadsheet for drop times
Date: 2026-01-19

User: I keep a sheet of planned vs actual arrival per delivery drop. want to see which customers make drivers wait. formulas pls
Assistant: If arrival is in C and departure in D, put =(D2-C2)*1440 in E for minutes on site. Then make a pivot table with customer as rows and average and count of E as values.
User: some drivers cross midnight so I get negative numbers
Assistant: Use =MOD(D2-C2,1)*1440 instead. That handles the wrap.
User: works. one supermarket averages 74 minutes, everyone else under 30. sending the figures to our account person, she meets them next week
