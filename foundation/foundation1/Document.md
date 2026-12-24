# Python 语法与编程笔记

## 一、基础容器

### 1. List（列表）

列表是 Python 中最常用的**有序**且**可变**的容器。

- **创建与访问：**

  ```python
  my_list = [1, 'hello', 3.14]
  print(my_list[0]) # 第一个元素
  print(my_list[-1]) # 最后一个元素
  ```

- **常用技巧：**

  - **切片 (Slicing)：** 用于获取列表的子集，不修改原列表
  - **添加/修改/删除：**
    - `append()`: 末尾添加单个元素。
    - `extend()`: 末尾添加另一个可迭代对象（如另一个列表）。
    - `insert(index, element)`: 指定位置插入元素。
    - `del my_list[index]`: 删除指定位置的元素。
    - `pop(index)`: 删除并返回指定位置的元素（默认最后一个）。
    - `remove(value)`: 删除列表中找到的第一个匹配值。

### 2. Dict（字典）

字典是可变的映射，Python 3.7 起保证按插入顺序遍历，以 **键-值对 (Key-Value Pair)** 的形式存储数据。

- **创建与访问：**

  ```python
  my_dict = {'name': 'Alice', 'age': 30, 'city': 'New York'}
  # 访问：
  print(my_dict['name']) # Alice
  # 使用 .get() 访问，键不存在时不会报错，而是返回 None (或指定默认值)
  print(my_dict.get('country', 'Unknown')) # Unknown
  ```

- **常用技巧：**

  - **遍历/添加/修改：**

    ```python
    my_dict = {'name': 'Alice', 'age': 30, 'city': 'New York'}
    for key in my_dict:
        print(f"Key: {key}, Value: {my_dict[key]}")

    # 使用.items() 遍历键值对
    for key, value in my_dict.items():
        print(f"{key}: {value}")

    my_dict['age'] = 31 # 修改
    my_dict['job'] = 'Engineer' # 添加
    ```

------

## 二、函数

### 1. Lambda 匿名函数

- **定义：** 一种创建小型、**匿名**函数的简洁方式。

- **特点：** 只能包含一个**表达式**，且表达式的结果就是函数的返回值。

- **语法：** `lambda arguments: expression`

  ```python
  # 示例：计算两数之和
  add = lambda x, y: x + y
  print(add(5, 3)) # 8

  # 常见用途：作为高阶函数 (如 sorted(), map(), filter()) 的参数
  points = [{'x': 10, 'y': 2}, {'x': 5, 'y': 8}]
  # 按 'y' 键排序
  sorted_points = sorted(points, key=lambda p: p['y'])
  print(sorted_points)
  ```

### 2. Decorator 装饰器

- **定义：** 一种特殊的函数，用于**修改或增强**另一个函数或类的功能，而无需修改其源代码。

- **本质：** 接受一个函数作为输入，返回一个新函数作为输出。

- **语法：** 使用 `@` 符号放在要装饰的函数定义之前。

  ```python
  def timer_decorator(func):
      import time
      def wrapper(*args, **kwargs):
          start_time = time.time()
          result = func(*args, **kwargs)
          end_time = time.time()
          print(f"函数 {func.__name__} 执行耗时: {end_time - start_time:.4f} 秒")
          return result
      return wrapper

  @timer_decorator
  def slow_function(n):
      total = 0
      for i in range(n):
          total += i
      return total

  print(slow_function(1000000))
  # 输出：函数 slow_function 执行耗时: 0.xxx 秒
  ```

------

## 三、面向对象

### 1. Class 与 OOP

- **OOP 思想：** 核心在于将现实世界的事物抽象成 **对象**，对象包含 **属性**（数据/状态）和 **方法**（行为）

- **三大特性：**

  1. **封装 (Encapsulation)：** 将数据（属性）和操作数据的方法（行为）捆绑在一起，隐藏内部实现细节。在 Python 中通过约定（如前缀 `_` 或 `__`）实现对属性的访问控制。
  2. **继承 (Inheritance)：** 子类继承父类的属性和方法，实现代码复用。
  3. **多态 (Polymorphism)：** 允许不同类的对象对同一消息（方法调用）做出不同的响应。

- **Class（类）：** 是创建对象的**蓝图**或**模板**。

  ```python
  class Dog:
      # 类属性：所有实例共享
      species = "Canis familiaris"

      # 构造方法：用于创建实例时初始化属性
      def __init__(self, name, age):
          self.name = name  # 实例属性
          self.age = age

      # 实例方法：描述对象的行为
      def bark(self):
          return f"{self.name} 汪汪叫！"

  # 创建对象 (实例)
  my_dog = Dog("旺财", 5)
  print(my_dog.bark()) # 旺财 汪汪叫！
  ```

### 2. Magic Methods

- **定义：** 以双下划线开头和结尾的方法（例如 `__init__`, `__str__`）。它们不是直接被调用的，而是由 Python 在特定情况下**自动调用**。
- **作用：** 允许你的对象实现或模拟内置类型（如列表、字典）的行为，从而实现**运算符重载**和**自定义行为**。

------

## 四、文本处理

### re 正则表达式

- **定义：** 一种描述**字符串匹配模式**的强大工具，用于在文本中查找、替换符合特定模式的子字符串。

- **Python 模块：** 使用内置的 `re` 模块。

  ```python
  import re
  text = "联系电话是 138-0000-1234 和 13912345678"
  # 匹配手机号码的简单模式
  pattern = r'\d{3}[-]?\d{4}[-]?\d{4}'
  phones = re.findall(pattern, text)
  print(phones) # ['138-0000-1234', '13912345678']
  ```

------

## 五、代码格式

### 1. 列表推导式 (List Comprehension)

- **定义：** 一种简洁地创建新列表的方法，通常比使用 `for` 循环和 `append()` 更快、更“Pythonic”。

- **语法：** `[expression for item in iterable if condition]`

  ```python
  # 传统 for 循环
  squares = []
  for x in range(10):
      if x % 2 == 0:
          squares.append(x * x)

  # 列表推导式
  squares_comp = [x * x for x in range(10) if x % 2 == 0]
  print(squares_comp) # [0, 4, 16, 36, 64]
  ```

- **变体：** 字典推导式 (`{k: v for ...}`) 和集合推导式 (`{item for ...}`)。

### 2. Type Hint（类型注释/类型提示）

- **定义：** 在代码中添加关于变量、函数参数和返回值的**预期类型**的注释。

- **作用：** **不是强制**类型检查（Python 仍是动态类型语言），而是：

  1. **提高代码可读性：** 开发者能快速理解函数预期接收和返回的数据类型。
  2. **增强工具支持：** 方便 IDE (如 VS Code, PyCharm) 进行更智能的代码补全和静态类型检查（如 Mypy 工具）。

  ```python
  def greet(name: str) -> str:
      """函数参数 name 预期是字符串，返回值预期是字符串"""
      return f"Hello, {name}!"

  def calculate_sum(a: int, b: int) -> int:
      return a + b

  # Python 3.9 及以上也可以直接写 list[dict[str, int]]
  from typing import List, Dict

  def process_data(data: List[Dict[str, int]]) -> None:
      for row in data:
          print(sum(row.values()))
  ```

------

## 六、进阶技巧

### 1. Generator（生成器）

- **定义：** 一种特殊的迭代器，它不会一次性把所有数据加载到内存中，而是**按需**在迭代过程中**生成**数据。
- **优点：**
  - **内存高效：** 特别适合处理大型数据集，因为它们只在需要时存储当前状态。
  - **惰性计算：** 只有在被请求时才计算下一个值。
- **创建方式：** 包含 `yield` 关键字的函数就是一个生成器函数。

### 2. `yield` 关键字

- **作用：**

  1. `yield` 产出一个值，同时会**暂停**函数执行，并**保存**当前所有局部状态。
  2. 当下一次调用生成器的 `next()` 方法（或在 `for` 循环中）时，函数会从**上次暂停的地方**继续执行。遇到 `return` 或执行到末尾时，迭代结束。

  ```python
  # 生成器函数示例：斐波那契数列
  def fibonacci_generator(n):
      a, b = 0, 1
      count = 0
      while count < n:
          yield a  # 暂停并返回 a，保存 a, b, count 的状态
          a, b = b, a + b
          count += 1

  # 使用生成器
  for num in fibonacci_generator(5):
      print(num)
  # 输出: 0, 1, 1, 2, 3
  ```
