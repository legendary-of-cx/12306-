import random

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
import time
from selenium.webdriver.support import expected_conditions as EC
import os
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains


class Train():
    def __init__(self):
        # 配置参数
        self.username = "18815241399"  # 测试账户
        self.password = "123498cx"  # 测试账号密码
        self.last_fournumber = "4671"  # 输入后四位
        options = webdriver.ChromeOptions()

        # 隐藏"Chrome正在受到自动软件的控制"通知
        options.add_experimental_option('useAutomationExtension', False)
        options.add_experimental_option('excludeSwitches', ['enable-automation'])

        # 初始化浏览器驱动
        self.browser = webdriver.Chrome(options=options)
        self.browser.maximize_window()
        # 绕过WebDriver检测
        self.browser.execute_script('Object.defineProperty(navigator,"webdriver",{get:() => false,});')
        self.login_url = 'https://www.12306.cn/index/index.html'  # 登陆前页面
        self.home_url = 'https://kyfw.12306.cn/otn/view/index.html'  # 登录后首页
        self.wait = WebDriverWait(self.browser, 30)

    def test_login(self):
        self.browser.get(self.login_url)
        WebDriverWait(self.browser, 10).until(
            lambda d: d.execute_script('return document.readyState') == 'complete'
        )
        time.sleep(3)

        # 点击登录
        login_click = self.browser.find_element(By.XPATH, '//*[@id="J-btn-login"]')
        login_click.click()

    def login(self, timeout=60):
        # 点击扫码
        login_user = self.browser.find_element(By.XPATH, '//*[@id="toolbar_Div"]/div[2]/div[2]/ul/li[2]/a')
        login_user.click()
        time.sleep(5)

        start_time = time.time()
        # 等待用户扫码，进入购票页面 之后才运行 buy_check 函数的代码
        # 等待登录成功（检测用户头像或登录成功后的元素）
        while time.time() - start_time < timeout:
            # 方式1：检测URL是否跳转到登录后首页
            if self.home_url in self.browser.current_url:
                print("检测到URL跳转，登录成功！")
                return True

    def buy_check(self):
        # 点击首页
        uer_map = self.browser.find_element(By.XPATH, '//*[@id="J-index"]/a')
        uer_map.click()

        # 出发地
        from_city = self.browser.find_element(By.XPATH, '//*[@id="fromStationText"]')
        from_city.click()
        from_city.send_keys('台州')
        from_city.send_keys(Keys.RETURN)

        # 目的地
        to_city = self.browser.find_element(By.XPATH, '//*[@id="toStationText"]')
        to_city.send_keys('温州')
        to_city.send_keys(Keys.RETURN)

        time.sleep(2)

        # 出发时间
        start_time = self.browser.find_element(By.XPATH, '//*[@id="train_date"]')
        start_time.click()
        start_time.clear()
        start_time.send_keys('2025-10-11')
        start_time.send_keys(Keys.TAB)

        # 高铁/动车票
        train_type = self.browser.find_element(By.XPATH, '//*[@id="isHighDan"]')
        train_type.click()

        # 查询车票
        search_train = self.browser.find_element(By.XPATH, '//*[@id="search_one"]')
        search_train.click()

        time.sleep(5)


    def buy(self):
        # 1. 确保页面已加载
        self.wait.until(
            EC.presence_of_element_located((By.XPATH, '//ul[@id="seat_type_new_ul"]'))
        )

        # 点击二等座
        train_type = self.browser.find_element(By.XPATH, '//ul[@id="seat_type_new_ul"]/li[4]/label')
        train_type.click()
        time.sleep(1)

        # 3. 动态选择车次（示例：选择第一个可预订车次）
        train_list = self.wait.until(
            EC.presence_of_all_elements_located((By.XPATH, '//tbody[@id="queryLeftTable"]/tr[contains(@id,"ticket_")]'))
        )
        if not train_list:
            raise Exception("未找到可预订车次")

        # 点击乘车人
        train_ticket = self.browser.find_element(By.XPATH, '//*[@id="normal_passenger_id"]/li[2]/label')
        train_ticket.click()


        # 点击提交订单
        submit_order = self.browser.find_element(By.XPATH, '//*[@id="submitOrder_id"]')
        submit_order.click()

        # 点击选择车位
        seat = self.browser.find_element(By.XPATH, '//*[@id="erdeng1"]/ul[2]/li[1]')
        seat.click()

        # 点击确认
        confirm = self.browser.find_element(By.XPATH, '//*[@id="qr_submit_id"]')
        confirm.click()

        # 等待处理完成
        time.sleep(10)

    def main(self):
        self.test_login()
        if self.login():
            self.buy_check()
        self.buy()


if __name__ == '__main__':
    demo = Train()
    demo.main()
