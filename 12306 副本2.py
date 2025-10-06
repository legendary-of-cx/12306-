import time

import openpyxl
from selenium import webdriver
from selenium.common import NoSuchElementException,ElementNotVisibleException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import Select
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def driver():
    service = Service(executable_path=r'"D:\develop\python\chromedriver.exe"')
    browser = webdriver.Chrome(service=service)
    browser.maximize_window()
    browser.get('https://www.ctrip.com/')
    yield browser
    browser.quit()


class Train:
    login_url = 'https://kyfw.12306.cn/otn/resources/login.html'
    home_url = 'https://kyfw.12306.cn/otn/view/index.html'
    left_url = 'https://kyfw.12306.cn/otn/leftTicket/init?linktypeid=dc'
    confirm_url = 'https://kyfw.12306.cn/otn/confirmPassenger/initDc'

    def __init__(self, from_station, to_station, train_date, trains, passenger_name_lst):
        self.from_station = from_station
        self.to_station = to_station
        self.train_date = train_date
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.station_codes = self.load_station_codes()  # 加载车站代码
        self.trains = trains
        self.passenger_name_lst = passenger_name_lst
        self.selected_no = None
        self.select_seat = None

    def __del__(self):
        if hasattr(self, 'driver'):
            self.driver.quit()

    def login(self):
        self.driver.get(self.login_url)
        WebDriverWait(self.driver, 1000).until(
            EC.url_to_be(self.home_url)
        )
        # # 使用二维码登录
        # login_type=self.driver.find_element(By.XPATH, '//*[@id="toolbar_Div"]/div[2]/div[2]/ul/li[2]/a')
        # login_type.click()

        logging.info("登录成功！")

    def run(self):
        # 登录
        self.login()
        # 查询
        self.search_ticket()
        # 确认乘车人
        self.confirm()

    def load_station_codes(self):
        try:
            wb = openpyxl.load_workbook('车站代码.xlsx')
            ws = wb.active
            station_dict = {}
            for row in ws.rows:
                if len(row) >= 2:
                    station_name = row[0].value
                    station_code = row[1].value
                    station_dict[station_name] = station_code
            return station_dict
        except Exception as e:
            logging.error(f"加载车站代码失败: {e}")
            return {}

    def search_ticket(self):
        try:
            self.driver.get(self.left_url)

            # 等待元素加载
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, 'fromStation'))
            )
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, 'toStation'))
            )
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, 'train_date'))
            )

            from_station_input = self.driver.find_element(By.ID, 'fromStation')
            to_station_input = self.driver.find_element(By.ID, 'toStation')
            train_date_input = self.driver.find_element(By.ID, 'train_date')

            from_station_code = self.station_codes.get(self.from_station)
            to_station_code = self.station_codes.get(self.to_station)

            if not from_station_code or not to_station_code:
                logging.error("车站代码未找到！")
                return

            self.driver.execute_script('arguments[0].value="%s"' % from_station_code, from_station_input)
            self.driver.execute_script('arguments[0].value="%s"' % to_station_code, to_station_input)
            self.driver.execute_script('arguments[0].value="%s"' % self.train_date, train_date_input)

            # time.sleep(20)

            #  点击查询
            search_btn = self.driver.find_element(By.ID, 'query_ticket')
            search_btn.click()

            # time.sleep(20)
            # 解析车次信息 显示tbody等待
            WebDriverWait(self.driver, 1000).until(
                EC.presence_of_element_located((By.XPATH, '//tbody[@id="queryLeftTable"]/tr'))
            )
            # 筛选出有余票的车次（tr） 去掉属性为datatrans的tr
            trains = self.driver.find_elements(By.XPATH, '//tbody[@id="queryLeftTable"]/tr[not(@datatran)]')
            is_flag = False  # 标记是否有余票 ，没有余票为False，有余票为True
            # 分别去遍历每个车次
            for train in trains:
                # print(train.text)
                infos = train.text.replace('\n', ' ').split(' ')
                train_no = infos[0]  # 列表中索引为的为车次编号
                if train_no in self.trains:
                    # 根据key 获取值 席别是一个列表
                    seat_types = self.trains[train_no]
                    for seat_type in seat_types:
                        if seat_type == 'O':
                            count = infos[10]
                            if count.isdigit() or count == '有':
                                is_flag = True
                                break

                        elif seat_type == 'M':
                            count = infos[9]
                            if count.isdigit() or count == '有':
                                is_flag = True
                                break
                    if is_flag:
                        self.selected_no = train_no
                        # 有票就可以点击预定
                        order_btn = train.find_element(By.XPATH, '//*[@id="ticket_5l000G754960_08_10"]/td[13]/a')
                        order_btn.click()
                        break

            logging.info("余票查询信息已填写！")
        except Exception as e:
            logging.error(f"查询余票失败: {e}")

    def confirm(self):
        # 等待元素加载
        WebDriverWait(self.driver, 1000).until(
            EC.url_to_be(self.confirm_url)
        )
        # 等待乘车人标签显示
        WebDriverWait(self.driver, 1000).until(
            EC.presence_of_element_located((By.XPATH, '//ul[@id="normal_passenger_id"]/li/label'))
        )
        # 获取所有的乘车人
        passenger = self.driver.find_elements(By.XPATH, '//ul[@id="normal_passenger_id"]/li/label')
        for passenger_name in passenger:
            name = passenger_name.text
            # print(name)
            if name in self.passenger_name_lst:
                passenger_name.click()

        #确认席位
        seat_select = Select(self.driver.find_element(By.ID, 'seatType_1'))
        seat_types = self.trains[self.selected_no]  #根据键获取值
        for seat_type in seat_types:
            try:
                seat_select.select_by_value(seat_type)
                self.select_seat = seat_type #记录有余票的席位

            except NoSuchElementException:
                continue
            else:
                break
        WebDriverWait(self.driver, 1000).until(
            EC.element_to_be_clickable((By.ID, 'submitOrder_id'))
            )

        # 点击提交订单
        submit_btn = self.driver.find_element(By.ID, 'submitOrder_id')
        submit_btn.click()
        time.sleep(10)

        #显示等待 等待模式对话框出现
        WebDriverWait(self.driver, 1000).until(
            EC.presence_of_element_located((By.XPATH,'//*[@id="body_id"]/div[5]/div/div[5]/div[1]'))
        )
        # 等待按钮可以点击
        WebDriverWait(self.driver, 1000).until(
            EC.element_to_be_clickable((By.ID, 'qr_submit_id'))
            )
        # 点击确认
        confirm_btn = self.driver.find_element(By.ID, 'qr_submit_id')
        while confirm_btn:
            try:
                confirm_btn.click()
                confirm_btn = self.driver.find_element(By.ID, 'qr_submit_id')
            except ElementNotVisibleException:
                break
        print(f'恭喜你，{self.selected_no}{self.select_seat}抢票成功！')



def start():
    train = Train('台州', '温州', '2025-10-11', {'G7549': ['O', 'M']}, ['陈鑫(学生)'])
    train.run()


if __name__ == '__main__':
    start()
