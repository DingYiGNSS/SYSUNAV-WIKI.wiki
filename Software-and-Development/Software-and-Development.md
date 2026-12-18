# 软件与开发

[Wiki 首页](Home)

<a name="dev-index"></a>

我从 IonoLib 里同一条卫星筛选条件出发。原来按固定的 10° 处理，一处改动把截止角换成配置值，另一处加入卫星健康检查。两个分支分别保留三颗卫星，合并后的结果还取决于两个条件是否都保留。

我先在 VS Code 里追踪配置如何进入程序，再回到 Visual Studio 核对它依赖的库，最后用 Git Extensions 合并两个版本。三个工具都可以进入合并界面，同一份练习克隆只需要执行一次合并。

## 主题目录

1. <a name="dev-code"></a>[VS Code 调试 IonoLib 与 AI 辅助开发](Software-VS-Code)
2. <a name="dev-vs"></a>[Visual Studio 里的 IonoLib 工程](Software-Visual-Studio)
3. <a name="dev-git"></a>[Git Extensions 分支合并与 KDiff3](Software-Git-Extensions)

## 三套工具的操作对照

| 我想做的事 | VS Code | Visual Studio 2022 | Git Extensions |
|---|---|---|---|
| 打开工程 | 打开包含 `.sln` 的文件夹 | 打开 `.sln` | 打开包含 `.git` 的仓库 |
| 改算法、看调用链 | F12、查找引用、Codex 选区分析 | 转到定义、调用层次结构、调试器 | 查看某行在哪次提交中改变 |
| 构建与调试 | 任务调用 MSBuild，启动配置传参 | 属性页、配置管理器、启动项目 | 版本切换后回编辑器重新生成 |
| 合并来源分支 | `Git: Merge...` | Git Repository → Merge … into … | Merge into current branch |
| 检查合并结果 | Merge Editor 的 Result | 合并编辑器与 Git Changes | KDiff3 输出区、暂存差异和提交图 |

## 离线练习

配套练习包可离线克隆，包含示例源代码、四条模拟观测、截止角配置和三个 Git 分支。[下载 IonoLab.bundle](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/practice/IonoLab.bundle)

合并前后的程序输出沿用原稿在 Linux 上用 G++、Make 和 Git 核对的结果。Windows 部分根据原笔记和 Visual Studio 2022 的项目格式整理，并静态核对了 VS Code 配置、工程 XML 与引用路径。

<a name="software-existing-notes"></a>

## 已有工程与数据处理笔记

- <a name="topic-positioning-engine-configuration"></a>[YorkUPPP、Jaqen 与 SYSUNav 配置和排错](Positioning-Engine-Configuration)
- <a name="topic-gnss-processing-tools"></a>[Ginan、NET_DIFF、Inertial Explorer 与 RTKLIB](GNSS-Processing-Tools)
- <a name="topic-ionolib"></a>[IonoLib 代码结构与开发记录](IonoLib-Architecture)
- <a name="topic-build-and-collaboration"></a>[工程构建与协作](Build-and-Collaboration)
- <a name="topic-batch-processing-and-evaluation"></a>[批处理、坐标转换与结果评估](Batch-Processing-and-Evaluation)
