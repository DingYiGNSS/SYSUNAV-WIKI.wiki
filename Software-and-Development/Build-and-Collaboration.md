# 工程构建与协作

[返回软件与开发](Software-and-Development)

构建说明应让实验室成员在干净目录重现同一个二进制。OneNote 记录了 CMake、VS Code、Visual Studio、Linux、库链接和 SourceTree 工作流。

## 构建清单

保存仓库 commit/子模块、操作系统、编译器与版本、CMake、生成器、目标架构、Debug/Release、第三方库版本、编译选项和构建产物 hash。

| 环境 | 流程 |
| --- | --- |
| CMake / VS Code | 选择 Kit 和架构，configure、build，设置 debug launch 参数 |
| Visual Studio | 选择 solution/configuration/platform，检查 Windows SDK、include/lib 和预处理宏 |
| Linux / gdb | 安装项目依赖，构建目标，使用 launch 参数运行 PEA/其他程序 |

更新 Windows SDK 后找不到 UCRT/UM 头文件时，选择当前 SDK 组件；不复制旧机器中的绝对目录。第三方库的头文件和库文件架构需匹配。

## Git 协作

提交前检查分支、diff 和忽略文件，排除观测数据、产品文件、缓存、日志、凭据及大型中间结果。合并后确认冲突修改和回归结果，再推送目标分支。SourceTree 与命令行应看到同一工作区和 commit。

## 区分编译、链接和运行故障

头文件未找到先核对 SDK 和 include；未解析外部符号检查链接目标、库版本和架构；程序启动后找不到 DLL 则检查运行环境和依赖位置。不要用随意复制头文件或 DLL 掩盖项目配置问题。用相同架构构建库和可执行文件，再以最小输入运行验证。

SourceTree 记录区分 GitHub 与 Bitbucket 仓库入口。合并前获取远端并核对源与目标分支；解决冲突后重看有效的观测码映射、产品读取和配置默认值这些易改变结果的部分。使用前、后两个版本在同一短数据上比较日志，经验证后再更新实验记录。

## OneNote 来源

- **Software.docx** → 「SourceTree-github」「SourceTree-bitbucket」「Linux」「VS studio」「Lib and dll」「Create a soln」「Cmake」「Exe and Lib」「VS CODE」「Code merge」
