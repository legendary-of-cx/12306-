import requests
import re
import openpyxl


headers = {
    "sec-ch-ua-platform": "\"Windows\"",
    "Referer": "https://kyfw.12306.cn/otn/leftTicket/init?linktypeid=dc&fs=%E5%8F%B0%E5%B7%9E,TEU&ts=%E6%B8%A9%E5%B7%9E,RZH&date=2025-09-28&flag=N,N,Y",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36 Edg/140.0.0.0",
    "sec-ch-ua": "\"Chromium\";v=\"140\", \"Not=A?Brand\";v=\"24\", \"Microsoft Edge\";v=\"140\"",
    "sec-ch-ua-mobile": "?0"
}
url = "https://kyfw.12306.cn/otn/resources/js/framework/station_name.js"
params = {
    "station_version": "1.9352"
}
response = requests.get(url, headers=headers, params=params)
response.encoding='utf-8'

stations=re.findall('([\u4e00-\u9fa5]+)\|([A-Z]+)', response.text)
# print(stations)

# print(response.text)

wb=openpyxl.Workbook()
ws=wb.active
for item in list(stations):
    ws.append(item)
wb.save('车站代码.xlsx')
