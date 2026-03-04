## 框架概述
> 本框架主要基于 Python + pytest + allure + logger + excel/yaml + uiautomation 实现的桌面应用端UI自动化。
> 框架设计思想：
> - 利用PO模式将测试代码与具体实现分离，提高测试代码的可维护性和可读性；
> - 利用多层次分离（元素定位、业务定位、场景定位）实现降低代码冗余和耦合度；
> - 利用数据驱动将测试数据与业务逻辑分离，提高testcase的复用性；
> - 利用datastore结构转存testcase产生数据，降低testcase的关联性；
>
> 元素定位思想：
> - 利用配置文件提供全局等待时长，在指定的时间内循环定位目标元素，直至等待元素存在、启用、屏幕内可见、存在可点击点时停止等待；
> - 支持主动设置元素定位是否启用全局等待时长，如未启用则等待delay * 2的时间；
> - 支持操作元素时是否添加allure.attach.step信息，包含图像、文本控制；


## 依赖清单
> **详情见`requirement.txt`文件**


## 依赖安装

> 单个安装依赖
```shell script
pip install --no-index --find-links=./output/site/package 目标依赖库名称

```
> 批量安装依赖（按照requirement.txt文件安装）
```shell script
pip install --no-index --find-links=./output/site/package -r requirement.txt
pip install --no-index --find-links=E:\PythonSitePackage -r requirement.txt
```

## 目录说明
> **1.common(公用组件)**
> - decorator
>   - BlockUtils.py —— 状态锁装饰器
>   - ListenUtils.py —— 监听装饰器
> - AssertUtils.py —— 自定义响应信息断言
> - ConfigparserUtils.py —— 配置文件处理
> - DateTimeUtils.py —— 自定义时间
> - DecoratorUtils.py —— 自定义装饰器
> - ExceptionUtils.py —— 自定义异常
> - FileUtils.py —— 系统文件处理
> - LoggerUtils.py —— 日志收集
> - MysqlConnPoolUtils.py —— 数据库连接池
> - MysqlOpsUtils.py —— 数据库操作
> - OpenpyxlUtils.py —— excel文件处理
> - PandasUtils.py —— excel文件处理
> - RequestsUtils.py —— HTTP请求处理
> - ShellUtils.py —— Shell Script执行
> - YamlUtils.py —— 配置文件处理
>
> **2.config(私有配置)**
> - Configure.py —— 项目路径配置
> - setting.yaml —— 外部资源配置
>
> **3.output(产出和帮助文档)**
> - docs —— 帮助文档
> - imgs —— 步骤截图
> - logs —— 日志存储
> - reports
>   - html —— Allure报告
>   - temp —— Allure临时数据（生成报告后可删除）
> - site —— 依赖库
> - tool —— 依赖工具
>
> **4.services(业务定制)**
> - ast —— 业务数据断言
> - ops —— 业务UI元素操作基类
> - pages —— 业务UI页面对象
> - store —— 自定义业务转存数据结构
> - utils —— 业务私有组件
>
> **5.testcase(测试案例)**
> - 公用页面
>   - test_login.py
>   - test_xxxxx.py
> - 20102-自贸区活期账户开户
>   - test_page_20102.py
> - XXXXX-XXXXXXXXXXXXXXX
>   - test_xxxxxx.py