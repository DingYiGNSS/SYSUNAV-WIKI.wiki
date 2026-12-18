# 3 Git Extensions 分支合并与 KDiff3

[软件与开发](Software-and-Development) · [1 VS Code 调试 IonoLib 与 AI 辅助开发](Software-VS-Code) · [2 Visual Studio 里的 IonoLib 工程](Software-Visual-Studio) · **3 Git Extensions 分支合并与 KDiff3**

<a name="dev-git"></a>

## 章节目录

- [3.1 工作区、暂存区与提交](#dev-git-1)
- [3.2 master 与 origin/master](#dev-git-2)
- [3.3 A 和 B 修改同一行的复现](#dev-git-3)
- [3.4 KDiff3 的 A、B、C 与分支对应](#dev-git-4)
- [3.5 三种筛选条件的输出对照](#dev-git-5)
- [3.6 完成合并、回到主分支与推送](#dev-git-6)
- [3.7 合并错误的恢复](#dev-git-7)

我在旧笔记里把两份代码记成了 Version A 和 Version B。A 是当前正在用的版本，B 是这次要合进来的改动。后来回看，最容易误解的地方恰好有两个。第一，右键点了 B，最后到底哪个分支会往前走？第二，KDiff3 也有 A、B、C 三个窗口，窗口 A 是我说的 Version A 吗？

我用一个卫星筛选函数把这两件事走一遍。同一个目录既能在 VS Code 和 Visual Studio 中打开，也能在 Git Extensions 中打开。切换分支会改变这个工作目录里的文件。我先保存编辑器中尚未落盘的代码，避免切回去又把旧内容覆盖回来。

<a name="dev-git-1"></a>

## 3.1 工作区、暂存区与提交

Git Extensions 是 Git 的图形客户端。我在 Windows 上先安装 Git 和 Git Extensions，需要三方比较时再检查 KDiff3 是否可用。在设置中搜索 `Mergetool`，选 KDiff3 并核对可执行文件路径。用于看两份文件差别的 Diff tool 和用于写合并结果的 Merge tool 可以分别配置。

| 我在窗口里做的事 | 仓库发生的变化 | 命令行对照 |
|---|---|---|
| Clone repository | 首次取得代码和历史 | `git clone <URL>` |
| Open repository | 打开已有的本地仓库 | 在仓库目录运行 `git status` |
| Fetch | 更新本地记录的远端分支位置 | `git fetch origin` |
| Create branch / Checkout branch | 从选定提交新建分支或切换当前分支 | `git switch -c feature/filter` 或 `git switch master` |
| Commit 窗口中选文件或部分改动，Stage | 只把准备提交的部分放进暂存区 | `git add -p` |
| 检查 Staged，填写说明，Commit | 在本地当前分支生成提交 | `git commit` |
| Push | 把选定的本地分支更新到允许写入的远端 | `git push -u origin feature/filter` |

我在 Revision Graph 里看的是提交节点和贴在上面的分支名。点一下旧提交只是查看历史，真正切换要看当前分支标记。若 `git branch --show-current` 没有输出，常见情况是检出了某个提交，处在 detached HEAD。此时若已有需要保留的提交，我先用 `git switch -c rescue/hlf` 给当前提交建一个分支。

第一次提交时还需要作者信息。Git Extensions 的 Git 设置里可填写姓名、邮箱。只对当前仓库配置时，在该目录用 `git config user.name "自己的姓名"` 和 `git config user.email "自己的提交邮箱"`。这两项是提交署名，远端登录凭据另外处理。

<a name="dev-git-2"></a>

## 3.2 master 与 origin/master

原笔记里有一句「回到最近的 master」。我现在把这一步拆开。先问上次同步是什么时候，再看本地有没有自己的提交。

| 名称 | 它表示什么 |
|---|---|
| `master` | 可以检出、写入新提交的本地主分支。其他工程也可能叫 `main` |
| `origin` | 远端地址的本地别名，练习中指向一个文件 |
| `origin/master` | 上一次成功获取到的远端 master 位置，断网时也能看到 |
| `HEAD` | 当前检出的分支或提交。普通 merge 更新的是当前分支 |

以有权限访问的团队仓库为例，我点 **Fetch**，再看提交图上的两个标签。终端里能把这一步量化。

```bash
git status --short --branch
git fetch origin
git rev-list --left-right --count master...origin/master
```

| 输出 | 含义 | 我的处理 |
|---|---|---|
| `0 0` | 位置相同 | 可从任一位置建立新的工作分支 |
| `0 3` | 本地少 3 个提交 | 工作区干净时切到 master，执行 `git merge --ff-only origin/master` |
| `2 0` | 本地有 2 个独有提交 | 追一下这两个提交的用途，避免把无关改动一起带入 |
| `2 3` | 两边都有独有提交 | 查看双方历史，按团队约定合并或走 PR。`--ff-only` 在这里会拒绝 |

如果只想从刚获取的主线开工，可以直接 `git switch --no-track -c integration/new-run origin/master`。这样得到有名字的本地分支，无需先改变本地 master。Fetch 更新远端跟踪信息，Pull 还会按配置把改动整合进当前分支。我在处理多个版本时会把两步拆开。

<a name="dev-git-3"></a>

## 3.3 A 和 B 修改同一行的复现

[下载 IonoLab.bundle](https://raw.githubusercontent.com/wiki/DingYiGNSS/SYSUNAV-WIKI/Software-and-Development/practice/IonoLab.bundle) 提供三个分支、共同祖先和四条模拟观测。我在下载文件所在目录运行下面的命令，已有练习副本时可直接进入 IonoLab。

```bash
git clone -b master IonoLab.bundle IonoLab
cd IonoLab
git log --oneline --decorate --graph --all
```

我用 Git Extensions 的 **Open repository** 打开 IonoLab。初始 master 在共同祖先上。两个版本各自只改了 `src/GeneralUtilities/filter.cpp` 的同一行。

| 版本 | 返回条件 | 当时想解决的问题 |
|---|---|---|
| 共同祖先 | `return elevDeg >= 10.0;` | 最初固定 10° |
| `origin/version-A` | `return elevDeg >= cutoffDeg;` | 截止角随配置文件改变 |
| `origin/version-B` | `return healthy && elevDeg >= 10.0;` | 排除不健康卫星 |

为了保留 A 和 B，我从 A 的位置拉出一个本地分支 `integration/hlf`，接下来只改这个分支。这里是按旧笔记复现「先把 B 并进 A」。正式工程若主线已有其他更新，我通常从最新主线起一个集成分支，先后并入 A、B。

```mermaid
flowchart LR
  O["共同祖先"] --> A["A 配置截止角"]
  O --> B["B 检查健康状态"]
  A --> M["M 同时保留两个条件"]
  B --> M
```

*图 3-1　合并完成后的提交关系。合并前 integration/hlf 指向 A，合并后它指向 M。最后 master 若能快进，就从共同祖先直接移到 M。*

### Git Extensions 的合并入口

1. 在提交图中定位带 `origin/version-A` 标签的提交，右键 **Create new branch here** 或创建分支的同义选项。输入 `integration/hlf`，勾选创建后检出。若有跟踪选项，这个练习分支无需跟踪 A。
2. 看当前分支，确认它是 `integration/hlf`。再选带 `origin/version-B` 标签的提交，右键 **Merge into current branch**。也可以从 **Commands → Merge branches** 选来源分支。
3. 这一步只需要合并。若选成 Checkout，当前分支就变了。若选成 Rebase，提交历史和冲突处理流程也会变。练习保持普通 merge，暂时不选 Squash。
4. 两个版本修改同一行，Git 会停下来。在冲突提示中打开文件列表，选 `filter.cpp` 并启动合并工具。此时还没有生成最终合并提交。

以上四步也可以用下面两条命令重现。图形界面和命令行二选一，命令在仓库根目录执行。

```bash
git switch --no-track -c integration/hlf origin/version-A
git merge origin/version-B
```

第一次看到 `Automatic merge failed`，我先运行 `git status`。这个练习只应有一个未合并文件。若看到 `Already up to date`，我会核对当前分支、来源提交和之前是否已做过这次合并。

<a name="dev-git-4"></a>

## 3.4 KDiff3 的 A、B、C 与分支对应

在普通双头 merge 中，Git 给出共同祖先、当前版本和并入版本。Git 默认 KDiff3 调用按下面的顺序传入。Git Extensions 可以自定义外部工具的参数顺序，所以最后还是看窗口标题和实际代码。

| 常见窗格 | Git 身份 | 这次看见的关键内容 |
|---|---|---|
| A | BASE，共同祖先 | 固定 10° |
| B | LOCAL / Current / Ours | **笔记的版本 A**，使用 `cutoffDeg` |
| C | REMOTE / Incoming / Theirs | **笔记的版本 B**，多出 `healthy` |
| Output | MERGED，写回工作区 | 最终要编译的函数 |

所以我会暂时保留 BASE。把 B 和 BASE 一比，知道有人把常量换成了配置变量。把 C 和 BASE 一比，知道另一人只想增加健康检查。看完以后才知道两边可以同时保留。这里 REMOTE 的含义是「本次并入的一侧」，即使两个分支全在本地也成立。

如果窗格标题看不清，Git 在文件仍处于冲突状态时还保留着下面三份内容。暂存为已解决后，这三个阶段就会被正常的暂存版本取代。

```bash
git show :1:src/GeneralUtilities/filter.cpp
git show :2:src/GeneralUtilities/filter.cpp
git show :3:src/GeneralUtilities/filter.cpp
```

工作区里默认的冲突标记是这样。

  ```cpp
  <<<<<<< HEAD
      return elevDeg >= cutoffDeg;
  =======
      return healthy && elevDeg >= 10.0;
  >>>>>>> origin/version-B
  ```

我在 KDiff3 中跳到未解决的差异块，先选含 `cutoffDeg` 的行作为起点，再在输出区补上健康判断。保存的是合并输出文件，不能只保留两条 return。最终内容如下。

```cpp
#include "filter.h"

bool keep(double elevDeg, bool healthy, double cutoffDeg)
{
    return healthy && elevDeg >= cutoffDeg;
}
```

保存并关闭 KDiff3，回到 Git Extensions 后查看文件状态。有的工具会自动暂存，有的需要选择「标记已解决」或 Stage。即使界面上的冲突提示消失，我还会打开最终差异。未使用外部工具时，也能直接在编辑器写出上面的函数，再手动暂存。

<a name="dev-git-5"></a>

## 3.5 三种筛选条件的输出对照

配置为 15°。我把两个分支各自的筛选结果写在同一行，就很容易判断哪一项改动丢了。

| PRN | 高度角 | 健康 | 共同祖先 | 只有 A | 只有 B | 合并结果 |
|---|---:|---|---|---|---|---|
| G01 | 12° | 是 | 留 | 去 | 留 | 去 |
| G02 | 20° | 否 | 留 | 留 | 去 | 去 |
| E03 | 15° | 是 | 留 | 留 | 留 | 留 |
| E04 | 30° | 是 | 留 | 留 | 留 | 留 |
| 总数 | | | 4 | 3 | 3 | 2 |

只选 A 会把不健康的 G02 带进来。只选 B 会留下低于配置角的 G01。若我把 `>=` 误改成 `>`，恰好等于 15° 的 E03 会被丢掉。最后把配置改回 10°，G01 应该重新出现，这又能查出有没有人把 15° 写死在代码里。

**Windows 开发者 PowerShell** 中，我从工程根目录运行下面的对照。生成失败就停下，避免运行上次留下的 EXE。

```powershell
MSBuild.exe .\IonoLib.sln /t:Rebuild /p:Configuration=Debug /p:Platform=x64
if ($LASTEXITCODE -ne 0) { throw "build failed" }
Push-Location .\configs
try {
    & ..\x64\Debug\Iono.exe -input:cfg config_HLF_20241011.txt
    if ($LASTEXITCODE -ne 0) { throw "15 deg failed" }
    & ..\x64\Debug\Iono.exe -input:cfg cutoff10.txt
    if ($LASTEXITCODE -ne 0) { throw "10 deg failed" }
} finally {
    Pop-Location
}
```

**Linux 或 WSL** 中，运行下面的命令。练习程序每行打印一颗卫星，两个配置应分别输出 `E03 E04` 和 `G01 E03 E04`。退出码是 0 只表示读入并完成运行，还要比对具体 PRN。

```bash
make && (
  cd configs &&
  ../build/Iono -input:cfg config_HLF_20241011.txt &&
  ../build/Iono -input:cfg cutoff10.txt
)
```

这组检查只验证一个筛选条件。在实际 PPP 工程中，我会固定观测文件、轨道钟差、配置和时间区间，再比对各历元接受的 PRN、剔除原因、有效历元数和定位误差。这样能分清改动是从观测入口起作用，还是在滤波阶段才产生差异。

<a name="dev-git-6"></a>

## 3.6 完成合并、回到主分支与推送

回到 Git Extensions 的 Commit 窗口，检查最终暂存列表。我只需要 `filter.cpp`，不需要把 `.orig`、本机的 `.user` 或编译产物一起交进去。

```bash
git add src/GeneralUtilities/filter.cpp
git diff --name-only --diff-filter=U
git diff --cached --check
git diff --cached
git status
```

第二条正常时没有文件名，第三条检查新引入的冲突标记和空白问题。第四条给出相对于当前 HEAD 的差异，所以这里通常只看到在 A 的判断上增加了 `healthy`。若 Git 仍提示正在合并，我在图形界面点 Commit，或在终端执行下面的提交命令。两者只做一次。

```bash
git commit -m "Merge B into A: apply health check and configured elevation cutoff"
git log --oneline --graph --decorate -5
```

### 本地练习到这里收尾

切回本地 master，在集成分支上选择 Merge into current branch，或使用下面的快进命令。若无法快进就停下来检查分叉，不强行重置。

```bash
git switch master
git merge --ff-only integration/hlf
git status --short --branch
git log --oneline --graph --decorate -5
```

第一次 A、B 已经分叉，所以需要一个双亲提交。第二次 master 仍是其祖先，移动标签就够了。这里不会多出一个新的合并提交。`origin/master` 仍在练习包里的旧位置，本地显示领先属于正常现象。**这份 bundle 没有可写的远端，不进行 Push。**

### 真实团队仓库中的两种收尾方式

| 情况 | 我在 Git Extensions 中的操作 | 对应命令 |
|---|---|---|
| 主分支受保护 | 仍在集成分支时先 Fetch，检查最新主线，测试通过后 Push 到同名远端分支，在托管平台创建目标为 master 的 PR | `git push -u origin integration/hlf` |
| 项目允许直接更新主线 | Fetch 后更新本地 master，将验证过的集成分支并进来，重新测试，再核对 Push 窗口的本地和远端分支名称 | `git switch master`，`git merge --ff-only origin/master`，`git merge integration/hlf`，验证后 `git push origin master` |

若远端主线在测试期间又有了提交，我把最新的 `origin/master` 合入集成分支后重新验证。单独测试过 A、B，并不能保证它们和新主线一起工作。多人提交时每合一份就留一次可回到的提交，并记录对应测试结果。

<a name="dev-git-7"></a>

## 3.7 合并错误的恢复

| 当前状态 | 我会怎么处理 |
|---|---|
| 合并仍在进行，刚发现方向反了 | 先备份需要保留的手工修改，再选 Abort merge 或执行 `git merge --abort`。合并前已有的未提交改动不一定能完整恢复 |
| Git 已经自动快进，找不到 Abort | 用 `git reflog` 找到合并前的位置，先从该提交建一个恢复分支核对。此时已经没有进行中的 merge |
| 合并提交已经推送 | 先在修复分支查看 `git show --no-patch --pretty=raw <合并提交>`。仅当第一父提交确实是要保留的一侧时，才考虑 `git revert -m 1 <合并提交>`，再验证和评审 |
| Git 没报冲突，运行结果变了 | 对照配置默认值、函数签名、单位和输入路径。两边改在不同文件时，Git 可能完全自动完成文本合并 |

我最后记录的是合并前后两个提交号和两份配置对应的输出。过一段时间再查，就能知道当时验证过哪些行为。

## 相关资料

[Git Extensions 分支操作](https://git-extensions-documentation.readthedocs.io/en/main/branches.html) · [外部合并工具设置](https://git-extensions-documentation.readthedocs.io/en/main/settings.html) · [Git merge](https://git-scm.com/docs/git-merge) · [Git mergetool](https://git-scm.com/docs/git-mergetool) · [Git 对 KDiff3 的参数顺序](https://github.com/git/git/blob/master/mergetools/kdiff3) · [Git bundle](https://git-scm.com/docs/git-bundle)


---

[返回软件与开发](Software-and-Development) · [上一篇 2 Visual Studio 里的 IonoLib 工程](Software-Visual-Studio)
