# 终端运行与排错记录

下面的命令都在 macOS 终端里运行，工作目录是仓库下的 `foundation/foundation1`。

## 1. 为什么直接执行脚本会找不到模块

把校园项目拆成包之后，入口使用了 `from .game import Game`。调试初版时执行 `python3 campus/main.py`，终端提示：

```text
ImportError: attempted relative import with no known parent package
```

这里的点代表当前包。直接执行文件时，Python 把它当成独立的主程序，缺少定位同级模块所需的包信息。把启动方式改成以下命令，解释器就能从项目根目录定位 campus 包。

```bash
python3 -m campus.main
```

修订后的脚本也兼容直接启动。它在直接运行时定位项目根目录，再用 `runpy.run_module` 进入包。正常从菜单启动时不会走这个分支。

## 2. 怎么确认终端和 PyCharm 使用同一套环境

```bash
pwd
ls
python3 --version
python3 -c "import sys; print(sys.executable)"
```

前两条命令用于确认目录和入口，后两条显示版本和解释器路径。即使版本号一致，两边的可执行文件路径也可能不同。四个程序都只依赖标准库，运行时不用安装第三方包。

如果想隔离检查工具，可以在项目根目录创建虚拟环境。激活后使用 `python -m pip`，能明确由哪个解释器管理依赖。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip --version
python -m unittest discover -v
deactivate
```

## 3. PyCharm 的绿色三角形做了什么

点击运行会使用当前运行配置。配置指定解释器、脚本路径或模块名、工作目录、参数和环境变量。选择项目根目录的 run.py 并把参数设为 2，效果相当于从该目录执行 `python3 run.py 2`，其中 python3 应换成配置中选定的解释器。选择模块运行时则相当于使用 `-m`。

## 4. 如何确认修复有效

分别用 `python3 campus/main.py` 和 `python3 -m campus.main` 启动。进入学姐线，送一次奶茶，再输入 3，应该显示好感度 20。此处旧代码把选项 3 误改成了项目目录名。能看到主菜单只能说明导入成功，真正输入 3 才能验证选项分支。

另一个例子来自类型检查。组队时要调用无参数构造函数。原先的 `type[Pokemon]` 让检查器按基类需要七个参数的构造方法检查调用。将候选项标成 `Callable[[], Pokemon]` 后，类型明确表达了“无参数调用并得到一名队员”的约定。
