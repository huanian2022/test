import datetime
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options     #建议使用谷歌浏览器
import time
import pymysql
import traceback

def get_data():
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    #使不使用headless版本，也许你想感受一下浏览器自动打开，自动点击的快感，也不一定
    browser = webdriver.Chrome(chrome_options=chrome_options,executable_path = 'D:\Programdata\Python\Python39/chromedriver.exe')
    # chromedriver下载下来之后复制到chrome.exe同文件夹下即可
    print(">>>>>打开网页中")
    browser.get("http://106.37.208.243:8068/GJZ/Business/Publish/Main.html")
    print(">>>>>网页响应中")
    wait = WebDriverWait(browser,20)#毕竟代码运行的速度和浏览器打开的速度不再一个量级，一个闪电侠，一个奥特曼
    wait.until(EC.frame_to_be_available_and_switch_to_it((By.ID,"MF")))#这一步很关键
    browser.find_element_by_id('ddm_Area').click()#模拟点击“区域”
    browser.find_element_by_xpath("/html/body/div[1]/div[1]/div/ul/li[1]").click()#模拟点击“所有区域”
    wait.until(EC.presence_of_element_located((By.CLASS_NAME,"panel")))#定位到数据
    print(">>>>>获取网页数据中")
    time.sleep(10)
    soup = BeautifulSoup(browser.page_source,"html.parser")
    browser.close()
    # data_head = soup.select(".panel-heading")[0]
    grid_data = soup.select(".panel")[0]
    # data_colhead = data_head.findAll("td")
    data_rows = grid_data.findAll("tr")[1:]
    all_data = []
    for data_row in data_rows:
        update_time = datetime.datetime.now().strftime('%Y-%m-%d')#获取时间戳
        row_dat = [r.text for r in data_row]
        all_data.append([update_time,row_dat[0],row_dat[1],row_dat[2],row_dat[3],row_dat[4],row_dat[5],row_dat[6],
                         row_dat[7],row_dat[8],row_dat[9],row_dat[10],row_dat[11],row_dat[12],
                         row_dat[13],row_dat[14],row_dat[15],row_dat[16]])
    return all_data
    # print(all_data)

def get_conn():
    # 建立连接
    conn = pymysql.connect(host="localhost", user="root", password="123456", db="natwatqua", charset="utf8")
    # c创建游标
    cursor = conn.cursor()
    return conn, cursor


def close_conn(conn, cursor):
    if cursor:
        cursor.close()
    if conn:
        conn.close()

# 定义更新细节函数
def update_data():
    cursor = None
    conn = None
    try:
        new_data = get_data()#代表最新数据
        conn,cursor = get_conn()
        sql = "insert into waterquality(时间,省份,流域,断面名称,监测时间,水质类别,水温摄氏度,pH无量纲,溶解氧mgL,电导率μScm,浊度NTU,高锰酸盐指数mgL,氨氮mgL,总磷mgL,总氮mgL,叶绿素αmgL,藻密度cellsL,站点情况)  values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"
        sql_query = "select %s=(select 时间 from waterquality  limit 1)"#order by id desc
        # 对比当前最大时间戳
        cursor.execute(sql_query,new_data[0][0])
        if not cursor.fetchone()[0]:
            print(f"{time.asctime()}开始更新数据")
            for item in new_data:
                cursor.execute(sql,item)
            conn.commit()
            print(f"{time.asctime()}更新到最新数据")
        else:
            print(f"{time.asctime()}已是最新数据！")
    except:
        traceback.print_exc()
    finally:
        close_conn(conn,cursor)
if __name__ == '__main__':
    update_data()