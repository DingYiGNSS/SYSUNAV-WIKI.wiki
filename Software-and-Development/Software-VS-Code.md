# 1 VS Code 调试 IonoLib 与 AI 辅助开发

[软件与开发](Software-and-Development) · **1 VS Code 调试 IonoLib 与 AI 辅助开发** · [2 Visual Studio 里的 IonoLib 工程](Software-Visual-Studio) · [3 Git Extensions 分支合并与 KDiff3](Software-Git-Extensions)

<a name="dev-code"></a>

## 章节目录

- [1.1 IonoLib 启动命令与工作目录](#dev-code-1)
- [1.2 工程与编译环境](#dev-code-2)
- [1.3 构建任务与调试配置](#dev-code-3)
- [1.4 从 main 到卫星筛选](#dev-code-4)
- [1.5 Linux 与远程调试](#dev-code-5)
- [1.6 VS Code 中的 Codex 与 ChatGPT](#dev-code-6)
- [1.7 Source Control 分支合并](#dev-code-7)

我把 IonoLib 从 Visual Studio 换到 VS Code 时，最想保留的是按下 F5 以后发生的事。程序仍然读 `config_HLF_20241011.txt`，我还能在读取第一条观测值之前停下来。只把工程里的 `.cpp` 拖进编辑器，这两件事都不会自动发生。

<a name="dev-code-1"></a>

## 1.1 IonoLib 启动命令与工作目录

原来在 Visual Studio 里，我把下面三项填在 **Iono 项目 → 属性 → 调试**。以后换电脑或换编辑器，我就从这三项开始核对。

![原工程的启动命令、两个参数和工作目录](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/assets/software/launch.png)

*图 1-1　原笔记中的 Iono 调试属性。蓝色这一行决定程序到哪里找配置文件。*

| 要还原的内容 | 原工程 | 在 VS Code 里对应的字段 |
|---|---|---|
| 哪个程序 | `$(TargetPath)` | `program` 指向这次刚生成的 Iono.exe |
| 传了什么 | `-input:cfg config_HLF_20241011.txt` | `args` 数组中有两个元素 |
| 从哪里运行 | `$(SolutionDir)configs` | `cwd` 取 `${workspaceFolder}/configs` |

我在 Windows 上先用 PowerShell 验证。假定当前目录放着解决方案，已经生成 x64 Debug 版本。

```powershell
Push-Location .\configs
try {
    & ..\x64\Debug\Iono.exe -input:cfg config_HLF_20241011.txt
    $LASTEXITCODE
} finally {
    Pop-Location
}
```

这里有两个路径。Windows 先沿 `..\x64\Debug` 找到程序。程序启动后，`std::ifstream cfg(argv[2]);` 在进程的当前目录里找文件。即使我把 EXE 写成绝对路径，只要当前目录还是工程根目录，后一步照样可能失败。

同一份输入在两套程序里也可能写得不同。早先 Linux 笔记记的是 `./build/main -input:configFile ...`。参数名由各自的解析代码决定。我在入口函数搜索 `-input:cfg` 和 `-input:configFile`，看当前分支究竟接受哪一种。练习工程只接受前一种。

<a name="dev-code-2"></a>

## 1.2 工程与编译环境

我用同一份模拟工程复现三个章节。[下载 IonoLab.bundle](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/practice/IonoLab.bundle) 后，在下载文件所在目录运行下面的命令，后面各章可复用这份克隆。

```powershell
git clone -b master IonoLab.bundle IonoLab
cd IonoLab
git branch -a
```

本地有 `master`，远端跟踪分支中能看到 `origin/version-A` 和 `origin/version-B`。这里的 origin 指向本地练习包，只用于读取历史。要重新做一次合并，换一个空目录再克隆即可。只读 Wiki 时也可以直接用自己的工程，替换解决方案名、EXE 和配置文件。

我在 Visual Studio Installer 中为 VS 2022 或 Build Tools 2022 安装「使用 C++ 的桌面开发」，确认有 v143 和 Windows SDK。在 VS Code 里装 Microsoft 的 **C/C++** 扩展。接着从 **Developer PowerShell for VS 2022** 进入工程根目录，检查工具，再启动编辑器。

```powershell
Get-Command MSBuild.exe
Get-Command git
code .
```

如果 `code` 已经在普通桌面环境中运行，我会先退出已有实例再从开发者终端打开，最后在集成终端再查一次 `Get-Command MSBuild.exe`。有时开发者终端能找到工具，普通窗口却继承了另一套环境。也可以在本机任务中填写实际 MSBuild 路径。

| 根目录里看到的文件 | 我从哪里开始 |
|---|---|
| `IonoLib.sln` 和多个 `.vcxproj` | 由 MSBuild 构建整个解决方案，沿用项目间引用 |
| `CMakeLists.txt` | 用 CMake Tools 选择预设或工具链，配置后构建目标，核对真实输出目录 |
| `Makefile` | 在对应的 Linux、WSL 或远程环境运行 `make`，以文件里的目标为准 |
| 只有一个独立的 `.cpp` | 可用「生成活动文件」验证一个小函数。多项目工程用该命令往往会漏掉库 |

<a name="dev-code-3"></a>

## 1.3 构建任务与调试配置

第一次调试我把「生成」和「启动」分开试，先确认新的 EXE 确实出来了，再把它接到 F5 前面。

**第一步，生成解决方案。** 在根目录建立 `.vscode/tasks.json`。练习工程已放好这份配置。

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "build Iono x64 Debug",
      "type": "process",
      "command": "MSBuild.exe",
      "args": [
        "${workspaceFolder}/IonoLib.sln",
        "/m",
        "/t:Build",
        "/p:Configuration=Debug",
        "/p:Platform=x64"
      ],
      "options": {
        "cwd": "${workspaceFolder}"
      },
      "problemMatcher": "$msCompile",
      "group": {
        "kind": "build",
        "isDefault": true
      }
    }
  ]
}
```

按 `Ctrl+Shift+B` 执行默认生成任务。能在输出中找到 `GeneralUtilities.lib` 和 `Iono.exe`，才说明两个项目都进了这次构建。单独出现 IntelliSense 的补全提示，只能说明编辑器找到了部分声明。

**第二步，指定启动参数。** 同目录的 `launch.json` 如下。

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Iono | x64 Debug",
      "type": "cppvsdbg",
      "request": "launch",
      "program": "${workspaceFolder}/x64/Debug/Iono.exe",
      "args": [
        "-input:cfg",
        "config_HLF_20241011.txt"
      ],
      "cwd": "${workspaceFolder}/configs",
      "stopAtEntry": false,
      "externalConsole": false,
      "preLaunchTask": "build Iono x64 Debug"
    }
  ]
}
```

我在「运行和调试」的配置下拉框选择 `Iono | x64 Debug`，按 F5。`preLaunchTask` 通过名字找上一份文件的 `label`。写了 `"build"` 却没有同名任务，程序会在启动前就停下来。若单纯调试已生成的 EXE，可以先去掉这项，代价是改完代码要自己重新生成。

原笔记指向 `H:\IonoLib1\x64\Release\Iono.exe`。为了跟踪变量，我在练习里把生成任务和启动路径一起改成 Debug。切回 Release 时，两处要一起改。`${workspaceFolder}` 取当前打开的文件夹。若只打开 `src`，任务就会到 `src` 里面找解决方案。

<a name="dev-code-4"></a>

## 1.4 从 main 到卫星筛选

我在 `src/Iono/main.cpp` 的 `std::ifstream` 那一行按 F9，按 F5 启动。这里已经通过了参数个数的检查。要专门查参数错误，就把断点往前放在第一个 `if` 上。

| 停下的位置 | Watch / Locals 中的值 | 能排除的问题 |
|---|---|---|
| 第一个 `if` | `argc == 3`，`argv[1]` 为 `-input:cfg`，`argv[2]` 为配置文件名 | 两个参数被误拼成一个，或少传了文件名 |
| 读完配置，进入循环 | `cutoffDeg == 15` | 路径错误、文件为空、读到了另一份配置 |
| 游标落在 `keep(...)`，按 F11 | `G01` 的高度角为 12°，健康标志为真 | 当前调用的库版本是否正确 |
| `filter.cpp` 的返回行 | 看最终条件有没有使用 `cutoffDeg` | 配置读对了，算法仍可能使用写死的 10° |

`F10` 越过调用，`F11` 进入函数，`Shift+F11` 返回调用点。处理几万历元时，我右键断点设置条件。练习里在 `keep` 内写 `!healthy` 会停在 G02。按 F12 找函数定义，`Shift+F12` 找全部引用，回到调用处就能看见参数顺序。

原始 `master` 读取了 15，最后却输出 G01、G02、E03、E04。原因是初版 `keep` 里写着 `return elevDeg >= 10.0;`。这个现象也给后面的合并留下了一个很有用的检查点。

<a name="dev-code-5"></a>

## 1.5 Linux 与远程调试

在 Remote - SSH 中连接服务器后，我在远程窗口打开服务器上的工程目录，按提示在远端启用 C/C++ 扩展。在集成终端检查 `pwd`、`which g++` 和 `which gdb`，再编译。练习工程的 Linux 入口如下。

```bash
make
(cd configs && ../build/Iono -input:cfg config_HLF_20241011.txt)
```

如果用 GDB 调试，我在远程窗口的 `launch.json` 中给 `configurations` 另加一个对象。先手动 `make`，这份配置不会执行 Windows 的 MSBuild 任务。

```json
{
  "name": "Iono | Linux GDB",
  "type": "cppdbg",
  "request": "launch",
  "program": "${workspaceFolder}/build/Iono",
  "args": ["-input:cfg", "config_HLF_20241011.txt"],
  "cwd": "${workspaceFolder}/configs",
  "MIMode": "gdb",
  "stopAtEntry": false,
  "externalConsole": false
}
```

这里的 Makefile 已加 `-g -O0`。如果我在本机改了一份，服务器上编译的是另一份，断点位置看起来就会很奇怪。两边各查一次 `git rev-parse --short HEAD` 和 `git status --short`，能把版本差异和未提交修改分开。

<a name="dev-code-6"></a>

## 1.6 VS Code 中的 Codex 与 ChatGPT

同一个问题，我通常分两次处理。第一次想弄清楚「为什么配置已经是 15，G01 还在」。第二次才准备在工程里改代码、编译和验证。

| 用法 | 我交给它什么 | 结果在哪里核对 |
|---|---|---|
| ChatGPT 对话 | 粘贴脱敏后的 `keep`、四条输入、两段日志或上传选定文件，分析预期输出 | 对话中的推导和测试表，与本地断点比对 |
| VS Code 中的 Codex | 当前工程、选区、指定文件与范围，在已授权的环境里查调用关系、修改和运行测试 | Codex 的变更视图、终端日志、Source Control 的差异 |
| Mac 上 ChatGPT Classic 的 Work with Apps | 兼容的桌面客户端、VS Code 扩展与授权后的编辑器上下文 | 发送前查看应用关联提示和实际共享范围，编辑后查差异 |

### 安装和登录

在扩展市场搜索 `@id:openai.chatgpt`，从 [OpenAI 官方扩展页面](https://marketplace.visualstudio.com/items?itemName=openai.chatgpt)核对发布者后安装。点击活动栏的 Codex 图标，或用 `Ctrl+Shift+P` 搜索 `Codex: Open Codex Sidebar`。按提示使用 ChatGPT 账号登录，完成浏览器授权后回到编辑器。具体可用功能取决于账户和工作区策略。

我把 `main.cpp` 和 `filter.cpp` 打开，选中调用 `keep` 的几行，在 Codex 输入区检查所附文件或选区，必要时手动添加。第一次先让它读代码。日常 Windows 工程用这条路径就可以，不需要 Mac 的 Work with Apps。

### 一次可复查的修改

**先用 ChatGPT 推预期结果。** 把前面那一行原始判断及以下输入一起发到对话中。普通网页对话只按我实际提供或明确连接的上下文工作。登录同一个账号，并不能证明它已经看到了本机工程。

> 我在做 GNSS 观测筛选。G01 为 12° 且健康，G02 为 20° 且不健康，E03 为 15° 且健康，E04 为 30° 且健康。规则是健康且高度角大于等于配置值。分别列出 15° 和 10° 下保留的 PRN，说明哪一条能检验边界，暂时不写代码。

**再用 Codex 找实际执行路径。**

> 只读检查 src/Iono/main.cpp、src/GeneralUtilities/filter.cpp 和 .vscode。跟踪 argv[2] 到 cutoffDeg 再到 keep 的调用。列出读取成功却仍按 10° 筛选的原因，给出文件和函数名。暂时不要修改文件或执行 Git 写操作。

**最后隔离修改。** 为了保留第三章的原始冲突，我在另一份副本或独立分支 `try/codex-filter` 上做这次尝试。工作区原有修改先单独保存。

> 仅改 filter.cpp 的返回条件，保留函数签名和现有配置格式。分别用 15°、10° 两份配置构建并运行，给我实际执行的命令、退出码和 PRN 列表。环境没有编译器时说明没跑哪些步骤。不要提交、推送或更改项目属性。

我检查变更视图，确认没有把配置文件直接改成 10，也没有写死卫星号。再看 `git diff`、`git diff --cached` 和 `git status --short`。实际输出应该是 15° 留 E03、E04，10° 多出 G01。只有回答里写着「已通过」，没有执行记录，我就把这一项记成待验证。

用 Mac 上的 ChatGPT Classic 时，可以按 [Work with Apps 说明](https://help.openai.com/en/articles/10119604-work-with-apps-on-macos)配置编辑器联动。关联的编辑器可能传入选区周围的内容。我会先关闭无关文件，移除账号、访问令牌、测站私有路径和未公开数据。新版桌面应用与 Classic 的入口有差异，以当前客户端为准。

<a name="dev-code-7"></a>

## 1.7 Source Control 分支合并

我在干净的练习副本里，从 `origin/version-A` 新建 `integration/hlf`。可以用命令面板的 `Git: Create Branch From...` 选择起点，或直接在终端执行 `git switch --no-track -c integration/hlf origin/version-A`。以下操作与第二、三章是同一次合并的不同入口，做一遍即可。

1. 看左下角，当前分支为 `integration/hlf`。按 `Ctrl+Shift+P` 执行 `Git: Merge...`，选择 `origin/version-B`。若界面只列本地分支，终端执行 `git merge origin/version-B`。
2. 按 `Ctrl+Shift+G`，在 Merge Changes 下打开 `filter.cpp`，选择 **Resolve in Merge Editor**。Current 是 A 的可配置阈值，Incoming 是 B 的健康检查。
3. 在 Result 区写成 `return healthy && elevDeg >= cutoffDeg;`。只保留两条 `return` 会让第二条永远走不到。查看最终文件，选择 **Complete Merge**。
4. 该动作只暂存当前文件。回到 Source Control，核对 Staged Changes，重建并运行两份配置。`git status` 显示仍处于合并中时再提交。练习在本地结束；真实协作仓库的推送见第三章。

平时只改一个函数时，我先点文件看差异，再点文件旁的 `+` 暂存，需要拆分时只暂存所选行。Commit 写进本地历史，Push 才更新远端。在还没有看过远端变化时，我习惯单独 Fetch，避免一次 Sync 同时引入和发送提交。

## 相关资料

[MSVC 与 VS Code](https://code.visualstudio.com/docs/cpp/config-msvc) · [C++ 调试字段](https://code.visualstudio.com/docs/cpp/launch-json-reference) · [Remote - SSH](https://code.visualstudio.com/docs/remote/ssh) · [分支与合并](https://code.visualstudio.com/docs/sourcecontrol/branches-worktrees) · [三方合并编辑器](https://code.visualstudio.com/docs/sourcecontrol/merge-conflicts) · [Codex IDE](https://learn.chatgpt.com/docs/codex/ide) · [使用 ChatGPT 账号登录 Codex](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan)


---

[返回软件与开发](Software-and-Development) · [下一篇 2 Visual Studio 里的 IonoLib 工程](Software-Visual-Studio)
