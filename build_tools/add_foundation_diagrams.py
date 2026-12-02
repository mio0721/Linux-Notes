"""Maintain the stage 0-2 explanatory diagrams in lesson and command pages.

Run with Python + beautifulsoup4. Does not execute lesson commands or use Git.
"""
from pathlib import Path
from html import escape as e
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
def node(title,note='',key=False,result=False):
    cls='diagram-node'+(' is-key' if key else '')+(' is-result' if result else '')
    return f'<div class="{cls}"><strong>{title}</strong>'+('<small>'+note+'</small>' if note else '')+'</div>'
def flow(items,vertical=False):
    return '<ol class="diagram-flow'+(' is-vertical' if vertical else '')+'" role="list">'+''.join('<li><div class="diagram-node'+'"><span class="diagram-index">'+str(i+1).zfill(2)+'</span><strong>'+a+'</strong><small>'+b+'</small></div></li>' for i,(a,b) in enumerate(items))+'</ol>'
def lanes(items):return '<div class="diagram-lanes">'+''.join('<div class="diagram-lane"><span class="diagram-lane-label">'+title+'</span>'+content+'</div>' for title,content in items)+'</div>'
def branch(title,note='',children=None):return (title,note,children or [])
def tree(root):
    def render(t,top=False):
        title,note,children=t
        return '<li'+(' class="diagram-tree-root"' if top else '')+'>'+node(title,note,key=top)+('<ul>'+''.join(render(c) for c in children)+'</ul>' if children else '')+'</li>'
    return '<ul class="diagram-tree" role="list">'+render(root,True)+'</ul>'
def bands(items):return '<div class="diagram-bands">'+''.join('<div class="diagram-band"><span class="diagram-band-label">'+label+'</span>'+node(title,note)+'</div>' for label,title,note in items)+'</div>'
def grid(headers,rows):return '<div class="diagram-table-wrap"><table class="diagram-table"><thead><tr>'+''.join('<th scope="col">'+h+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+c+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def code(s):return '<code>'+e(s)+'</code>'
def fig(title,kind,body,reading,question,answer):return dict(title=title,kind=kind,body=body,reading=reading,question=question,answer=answer)

G={}
G['0-1']=[
fig('一台 Linux 设备可以怎样分层','结构图 · 从上到下表示依赖层次',bands([
 ('用户空间','Shell、采集应用、系统服务','应用决定采样与记录策略，Shell 接收你的命令；PID 1 管理用户空间启动。'),
 ('系统接口','系统调用与库','应用经库或直接通过系统调用请求内核服务。'),
 ('内核空间','进程、内存、文件系统、驱动','Linux 内核管理资源，驱动与具体设备交互。'),
 ('硬件','CPU、RAM、SD 卡、网卡、GPIO','树莓派上的实际计算、存储与输入输出部件。')]),
 'uname -sr 主要回答内核是什么；cat /etc/os-release 读取发行版信息；ps -p 1 -o pid,comm 观察用户空间的 PID 1。三条命令看的是不同层，所以内核版本和 Ubuntu 版本不需要长得一样。',
 '“装了 Linux 内核”是否意味着根文件系统里自动就有 Bash、SSH 和采集程序？','不意味着。内核与用户空间各有职责，程序、库、配置还要由根文件系统提供。'),
fig('从上电到可以输入命令','流程图 · 箭头表示本课程简化的启动顺序',flow([
 ('固件 / 加载代码','装入内核与必要的启动信息。'),('Linux 内核','初始化内存、驱动并准备根环境。'),('PID 1 与服务','启动用户空间、终端或其他服务。'),('登录与 Shell','身份验证后提供交互环境。')]),
 '这里是帮助建立整体顺序的简图，具体启动加载代码随平台变化。Shell 出现前，内核和 PID 1 已经参与工作；Shell 也不是内核本身。后续阶段 3、6 会把内核、根文件系统与树莓派固件逐层展开。',
 '终端能输入命令，只能证明系统走到了哪一层？','说明至少已有可交互的用户空间路径，不能据此证明网卡、GPIO 或全部应用都已正常。')]

G['0-2']=[fig('四种实验环境的系统边界','对照结构图 · 每列从上到下查看',lanes([
 ('VMware 虚拟机（以 Windows 宿主为例）',bands([('应用','Ubuntu 应用','在虚拟机的 Linux 用户空间执行。'),('内核','虚拟机自己的 Linux 内核','与宿主 Windows 内核分开。'),('底层','虚拟硬件 + 宿主','VMware 提供虚拟化环境。')])),
 ('WSL2',bands([('应用','Ubuntu 用户空间','发行版提供命令和软件包。'),('内核','WSL2 Linux 内核','运行在受管理的轻量虚拟机中。'),('底层','Windows + 虚拟化','WSL2 不是只把命令翻译成 Windows 调用。')])),
 ('QEMU 系统模拟',bands([('应用','目标系统应用','运行你生成的目标用户空间。'),('内核','你启动的目标 Linux','例如阶段 4 的 AArch64 内核。'),('底层','模拟 CPU 与设备','机器模型和设备由 QEMU 参数决定。')])),
 ('树莓派 4B 实机',bands([('应用','板上根文件系统与应用','实际部署的采集程序。'),('内核','板上启动的 Linux','必须支持这块板子的设备。'),('底层','真实 SoC、内存和外设','实际供电、接线、介质也会影响结果。')]))]),
 '相同的 Ubuntu 命令可以出现在不同环境，系统边界却不同。uname -r 看当前 Linux 内核，systemd-detect-virt 提供环境线索，不能只凭主机名判断。此图的 QEMU 专指系统模拟；阶段 2.7 的 qemu-aarch64 用户态模拟另有一张图。',
 'WSL2 中能运行 ARM 程序，能直接证明树莓派的 SD 启动驱动正常吗？','不能。用户程序执行、内核启动与实体驱动分别需要对应环境的验证。')]

G['0-3']=[
fig('把输入、生成物和证据分开','目录树 · 连线表示目录包含关系',tree(branch('~/linux-lab','~ 是家目录，本课先在这里建立工作区。',[
 branch('src/','source：手写或下载的源码，属于构建输入。'),branch('build/','构建中间文件和程序，可以按保存输入重新生成。'),branch('logs/','命令、错误和验收记录，用来解释当时发生什么。')
 ])),
 'mkdir -p ~/linux-lab/{src,build,logs} 中的大括号先由 Bash 展开成三个目录路径。ls -d */ 查看当前目录下匹配到的子目录；后续阶段会建立更细的 stage-2 等目录，但输入、生成物、证据的分工仍然成立。',
 'build/ 比 src/ 大很多，就能说明你的手写代码也很多吗？','不能。构建目录可能包括工具链、中间文件和软件包展开内容，大小与手写代码量不是一回事。'),
fig('相对路径从当前位置继续查找','路径流程图 · 箭头表示逐级解析',flow([
 ('当前位置','例如 /home/ubuntu/linux-lab，由 pwd 查看。'),('查找 src','src/main.c 没有以 / 开头，从当前位置找。'),('查找 main.c','在 src 目录中查找这个名字。'),('取得文件','找到对应元数据与内容，仍需通过权限检查。')]),
 '如果先 cd 到 build，再使用同样的 src/main.c，起点就变了。绝对路径 /etc/os-release 则从根目录开始。df -h . 用当前目录这个路径找到承载它的文件系统，并不是统计该目录全部文件的总大小。',
 'cd 是否会把磁盘上的文件搬到另一个地方？','不会。它改变当前 Shell 的工作目录，影响后续相对路径的起点。')]

G['0-4']=[
fig('文字输出与退出状态是不同通道','通道图 · 箭头表示消息或状态的去向',grid(['来自命令的内容','本课安排','你在哪里看到'],[
 ('标准输出 fd 1','未另行重定向','通常在终端看到正常文字。'),('标准错误 fd 2',code('2> "$lab/error.log"')+' → 普通文件','终端可能安静，错误文字在 error.log。'),('退出状态','命令结束 → Shell 保存 → '+code('$?'),'紧接着用 printf 读到数值；不是 fd 1 或 fd 2 的文字流。')]),
 'ls "$lab/sample" 失败时，错误文字因 2> 进入文件，但退出状态仍是失败。先立即打印 $?，再 cat 日志；否则 $? 会被后来命令覆盖。一个命令没有屏幕输出，既可能是正常的赋值，也可能是消息已被重定向。',
 '把 stderr 放入 error.log，会自动把失败状态变成 0 吗？','不会。消息的去向和命令是否成功是两件事。'),
fig('lab=$(mktemp -d) 怎样得到一个路径','执行流程图 · 箭头表示输出被接收后继续使用',flow([
 ('执行 mktemp -d','创建一个临时目录。'),('捕获标准输出','例如 /tmp/tmp.example，末尾换行被命令替换去掉。'),('赋给 lab','lab 保存路径字符串；赋值本身通常不打印路径。'),('拼接后续路径',code('"$lab/sample"')+' 展开成这个目录里的 sample。')]),
 '图中 /tmp/tmp.example 是示意值，每次创建名称通常不同。普通 Shell 变量属于当前执行环境。若换了终端或没有设置 lab，"$lab/sample" 可能变成 /sample，所以要在同一终端准备并核对变量。',
 '变量里保存的是目录本身，还是目录路径文字？','保存的是路径文字。真正的目录由 mktemp 创建；变量赋值不会把整个目录复制进 Shell。')]

G['1-1']=[
fig('相同目录树可以接入不同来源','目录结构图 · 连线表示路径包含',tree(branch('/','统一路径入口，下面并非都来自普通磁盘文件。',[
 branch('/etc','系统配置，例如 os-release。'),branch('/dev','设备节点，例如字符设备 null。'),branch('/proc','进程和内核运行信息，例如 uptime。'),branch('/sys','内核对象与设备关系，例如 class/net。')
 ])),
 'cat /proc/uptime 读取时由内核提供运行信息，不能因为 ls 显示文件大小为 0 就判断没有内容。/dev/null 是设备接口，不是把“空内容”放在磁盘上的普通文件。树中箭头表示路径包含，不表示这些目录来自同一个介质。',
 '同样能用 cat 读取，是否意味着背后一定是 ext4 上的普通文件？','不是。统一文件接口可以访问普通文件、虚拟文件系统和设备等不同对象。'),
fig('相对符号链接按链接所在目录解析','路径流程图 · 箭头表示链接目标的解析',flow([
 (code('/etc/os-release'),'这是链接本身所在的位置。'),(code('../usr/lib/os-release'),'链接保存的目标文字；从 /etc 出发。'),(code('/usr/lib/os-release'),'.. 先回到 /，再进入 usr/lib。')]),
 'ls -l 的箭头展示链接保存的目标路径。这个相对路径以链接所在目录为起点，而不是以你运行 ls 时的工作目录为起点。链接目标文字的字节数也不是目标文件的大小。',
 '在 /home/ubuntu 执行 ls，会让这个 ../ 变成 /home 吗？','不会。链接里的相对目标仍按链接所在的 /etc 解析。')]

G['1-2']=[
fig('把类型位与三组权限逐段对应','权限结构图 · 从左向右读字符位置',bands([
 ('类型位',code('-'),'普通文件；d 是目录，l 是符号链接，c 是字符设备。'),
 ('所有者',code('rwx')+' → 7','read=4、write=2、execute=1，4+2+1=7。'),
 ('所属组',code('r-x')+' → 5','4+0+1=5。'),
 ('其他用户',code('r--')+' → 4','4+0+0=4。')]),
 '合起来是 -rwxr-xr--，数值权限 754。数值权限的三位不包括最前面的文件类型位。本课 chmod 644 hello 先给 rw-r--r--，再 chmod u+x hello 只增加所有者的执行位，结果为 744。',
 'chmod u+x 会同时给所属组与其他用户增加 x 吗？','不会。u 指文件所有者，g 指组，o 指其他用户。'),
fig('普通用户访问文件时先匹配身份类别','判断流程图 · 本图简化普通自主访问检查',flow([
 ('请求访问','内核取得进程身份、路径与请求的操作。'),('选对应类别','所有者优先，否则匹配组，否则用其他用户位；不逐组累加。'),('检查所需权限','路径中的目录通常需搜索 x，目标对象需本次操作的权限。'),('允许或拒绝','还可能受 ACL、挂载选项与其他安全机制影响。')]),
 '目录的 r 帮助列出名称，x 帮助通过该目录访问条目，w 涉及创建删除目录项。图针对普通权限理解，不把 root、能力、ACL 等复杂规则画成“无条件总是如此”。同样的 rwx，在目录和普通文件上的具体操作含义不同。',
 '文件本身可读，但上级目录不能进入，是否仍一定能用路径读到它？','不能。逐级路径查找中的目录权限也会影响访问。')]

G['1-3']=[
fig('后台 sleep 仍是 Shell 的子进程','进程关系树 · 连线表示父子关系',tree(branch('Bash（示例 PID 12000）','等待交互输入，同时管理自己的作业。',[
 branch('sleep 300（示例 PID 12345）','PPID=12000；后台运行，Shell 不必等它结束才提示下一条命令。'),
 branch('观察命令','ps 是用于观察的另一个进程，PID 不是固定的。')
 ])),
 '$! 在启动后台作业后取得该次后台进程号，本课立即保存到 lab_pid。jobs 的 [1] 是当前 Shell 的作业号，与全系统的 PID 不同；PPID 表示父进程编号。图中 PID 都是讲解值。',
 '新开一个终端，jobs 必须看到旧终端的 [1] 吗？','不必。jobs 观察当前 Shell 的作业表，不是列出系统所有进程。'),
fig('从启动到回收的时序','时间流程图 · 箭头表示先后',flow([
 (code('sleep 300 &'),'Shell 启动后台子进程。'),(code('ps ...'),'观察 PID、PPID、S 状态与名称。'),(code('kill -TERM ...'),'发送终止请求，进程处理或按默认行为退出。'),(code('wait ...'),'父 Shell 等待并取得状态，回收子进程信息。')]),
 'kill 的含义是发信号，不保证立即结束；TERM 与 KILL 的行为也不同。进程已经结束时，第二次 ps 可能找不到它。wait 处理本 Shell 的子进程关系，不能随便等待任何系统 PID。',
 'kill 命令返回成功，能单独证明目标的全部清理工作已完成吗？','不能。它主要说明信号发送操作的结果，还要观察退出与资源收尾。')]

G['1-4']=[fig('服务当前状态与开机配置是两个维度','对照结构图 · 两列分别回答不同问题',lanes([
 ('现在是否运行',flow([('systemctl status','查看当前状态、进程与最近日志。'),('active / inactive / failed','描述本次运行状态，failed 需要读失败原因。')],True)),
 ('是否配置自动启动',flow([('systemctl is-enabled','查询单元启用关系。'),('enabled / disabled / static 等','描述启用方式，不直接等于当前进程状态。')],True))]),
 '一个服务可以 disabled 但被手动启动为 active；也可以 enabled 却因配置问题启动失败。static 单元还可能由依赖触发。本课先 ps 看 PID 1，只有确认环境运行 systemd 后，才按 systemctl 的服务模型解释结果。',
 'is-enabled 输出 enabled，能直接跳过 status 和日志吗？','不能。启用关系不是健康检查，当前运行状态和错误仍要分别确认。')]

G['1-5']=[
fig('软件包安装先检查依赖关系','依赖关系图 · 从目标包读向它需要的包',tree(branch('tree（本课要安装的包）','apt-cache depends tree 用来查看依赖声明。',[
 branch('libc6（依赖示例）','需要匹配的系统运行库；具体约束按本机软件源显示。'),
 branch('包元数据与版本约束','依赖、冲突、架构和版本一起参与求解，不只是比文件名。')
 ])),
 '目录树工具 tree 不是只有一个可执行文件就能脱离系统运行。APT 根据包元数据计算可行安装方案；dpkg-query -S /usr/bin/ls 则反向查询已有文件属于哪个包，两种查询方向不同。',
 'apt-cache depends 输出的每项都会在这次安装时重新下载吗？','不一定。已安装且满足条件的依赖可能无需重新下载，方案以模拟结果为准。'),
fig('模拟安装停在真正改系统之前','流程图 · 箭头表示规划顺序',flow([
 ('读取软件源元数据','确定候选包和版本。'),('求依赖方案','可能新增、升级或移除相关包。'),(code('apt-get -s install tree'),'显示将采取的动作。'),('检查计划','-s 不执行实际安装，先核对影响。')]),
 '模拟安装帮助你读懂安装计划，不代表磁盘已经出现 tree。构建最小系统时，依赖关系也会影响体积，后面不能只按“我没手动运行它”就删除共享库。',
 '模拟输出提到安装成功的计划，就能马上假定 tree 命令存在吗？','不能。-s 只模拟，实际是否存在要另用 command -v 等核对。')]

G['1-6']=[
fig('从块设备接到路径树','分层结构图 · 箭头表示“提供给下一层”',flow([
 ('整块设备','例如 /dev/sda，容纳分区表和分区。'),('分区','例如 /dev/sda2，是设备中的一个范围。'),('文件系统','例如 ext4，组织目录、名字与文件内容。'),('挂载点','把文件系统接入 / 等路径位置。')]),
 'lsblk 主要帮助看设备层与文件系统信息，findmnt -T /tmp 查承载这个路径的实际挂载，df 显示相应文件系统用量。并非所有文件系统都由普通磁盘分区提供，例如 proc 和 tmpfs。',
 '每出现一个新目录，都意味着多了一个磁盘分区吗？','不是。多数目录是同一文件系统中的目录项，只有挂载关系才把其他文件系统接进来。'),
fig('一棵目录树可以接入多个文件系统','挂载示意树 · 节点注释标明来源',tree(branch('/','示例由一个 ext4 根文件系统承载。',[
 branch('/home','若没有额外挂载，仍可能属于根文件系统。'),branch('/proc','挂载 proc：内核运行接口。'),branch('/sys','挂载 sysfs：内核对象接口。'),branch('/tmp','可能属于根，也可能是独立 tmpfs；用 findmnt 核对。')
 ])),
 '看到 /tmp 名称不能断定它一定在内存中，也不能断定一定持久。以本机 findmnt -T /tmp 的结果判断。在某目录挂载新文件系统后，原目录已有内容通常被遮住，并不是自动复制进新文件系统。',
 '对 /tmp 执行 df 与对 / 执行 df，为什么有时显示同一来源？','因为两个路径可能仍由同一个文件系统承载，目录不同不代表挂载来源不同。')]

G['1-7']=[
fig('管道默认只接标准输出','数据流图 · 箭头表示字节流',flow([
 (code('cat "$lab/boot.log"'),'读取文件，把文本写到 stdout fd 1。'),('内核管道','连接左侧 fd 1 与右侧 fd 0，存在有限缓冲。'),(code('grep WARN'),'从 stdin fd 0 读取，筛选匹配行后输出。')]),
 'stderr fd 2 不会仅因为写了 | 就自动进入管道。左右两侧可以并发运行，不是必须先把左侧全部结果保存完才启动右侧。对单个文件也可以直接 grep WARN 文件；这里保留管道以学习数据流。',
 '左侧命令失败，而 grep 没报错，就能证明整个采集或构建流程成功吗？','不能。还要理解管道退出状态与 pipefail 等设置，不能只看最后一个工具。'),
fig('从错误文字走向第一处原因','排错流程图 · 箭头表示检查顺序',flow([
 ('保存原始日志','保留 INFO、WARN 和 ERROR 的上下文。'),(code('grep -n -C 1 ERROR ...'),'找行号，并显示前后各一行。'),('检查最早失效处','后面的失败可能是前一处原因带来的。'),('修改后重测','保留修改和新旧结果，确认原因是否成立。')]),
 '本课的 ERROR config missing 后面还有 WARN retry，不能只看到最后一行就把重试当成最早原因。wc -c 比较 out 与 err 的字节数，则用来证明消息究竟进入了哪一路。',
 'grep 找到 ERROR，是否已经自动修复了配置？','没有。它只帮助筛选证据，仍需理解上下文并验证修复。')]

G['1-8']=[fig('SSH 登录需要多层条件都成立','网络流程图 · 箭头表示依赖检查顺序',flow([
 ('网络接口','ip -br link 看设备与链路。'),('地址与路由','ip -br addr、ip route 看本机配置和去向。'),('服务监听','目标机器的 SSH 服务需监听可到达的地址端口。'),('身份验证','建立连接后再核对主机身份与用户认证。')]),
 'ssh -V 只打印本机客户端版本，不能证明对方正在监听。ss -ltn 观察执行它的那台机器的 TCP 监听，不会自动替你检查远端。接口 UP、拿到地址、服务监听、认证通过分别属于不同层。',
 '本机 ssh -V 正常，就能判断树莓派网络没问题吗？','不能。还需检查目标地址、实际连通路径、远端监听和认证。')]

G['1-9']=[
fig('一行 Shell 输入怎样走到执行','执行流程图 · 箭头表示本例的概念顺序',flow([
 ('识别语法','区分命令、引号、重定向与管道。'),('进行适用展开','变量、命令替换、分词与文件名匹配受引用规则控制。'),('安排输入输出','按顺序应用重定向，连接管道。'),('执行并取状态','执行内建、函数或外部程序，再取得状态。')]),
 '这是便于本课理解的概念图，并不是宣称所有 Bash 语法都只有这四个机械步骤。普通变量内容里的分号不会自动变成新的命令分隔语法。cd、emit 函数和外部程序的执行环境也有区别。',
 '变量里有一段看起来像命令的文字，普通变量展开会把它重新按整行代码解释吗？','不会。数据展开与重新解析命令代码是不同过程。'),
fig('双引号影响的是参数边界','参数结构图 · 方框表示传给 printf 的参数',lanes([
 (code('name="blue sky"; printf "<%s>\\n" $name'),flow([('参数 blue','未引用展开，在本例默认分词设置下分开。'),('参数 sky','两个独立参数会分别被格式处理。')],True)),
 (code('printf "<%s>\\n" "$name"'),node('一个参数 '+code('blue sky'),'双引号内允许变量展开，同时保留展开结果的参数边界。',key=True))]),
 '左侧示意结果为 &lt;blue&gt; 与 &lt;sky&gt;，右侧为 &lt;blue sky&gt;。这解释了路径里可能有空格时，为何常写 "$lab/sample"。单引号则通常保留内部文字本身，不进行这个变量替换。',
 '双引号是否会阻止 $name 展开？','不会。它允许变量展开，但保护结果不受普通分词与文件名展开拆分。'),
fig('重定向从左到右改变关联','前后状态图 · 1/2 是描述符编号',grid(['命令','第一步','第二步与最终去向'],[
 (code('emit > first.log 2>&1'),'1 → first.log','2 复制此时的 1 → 两路都到 first.log。'),
 (code('emit 2>&1 > second.log'),'2 复制原来的 1 → 终端','随后 1 → second.log；2 仍去终端。')]),
 '2>&1 是在那个时刻复制 1 的打开关联，并不是建立一个“以后 1 改去哪，2 永远跟着去哪”的动态规则。所以本课第二种写法仍会在终端看到 bad。',
 '交换两个重定向片段的顺序，最终结果一定相同吗？','不一定。要逐步画出每个时刻 1 和 2 指向哪里。')]

G['1-10']=[
fig('虚拟地址空间与物理页不是一一独占','内存映射示意 · 页名与地址均为概念标签',grid(['哪个进程','虚拟页示例','可映射到的物理页'],[
 ('进程 A','地址范围 A1','物理页 P：A 的某份数据。'),('进程 B','相同数值的地址范围 A1','物理页 Q：不同进程可映射不同数据。'),('进程 A / B','各自的库映射地址','物理页 R：条件满足时可共享只读库页。')]),
 '地址属于进程各自的虚拟空间，相同数值不意味着相同物理内容。VmSize 表示虚拟空间规模，VmRSS 表示驻留统计，可能包含共享页。图没有固定栈堆顺序、比例或实测地址，不能把它读成真实物理内存布局。',
 '两个进程 RSS 相加，必然等于它们独占的物理内存吗？','不必然，共享页面可能被分别计入，还要理解测量口径。'),
fig('描述符 3 关闭后，文件仍可以再打开','引用关系图 · 箭头表示当前打开关联',flow([
 (code('exec 3> session.log'),'Shell 打开文件，描述符 3 指向内核打开对象。'),(code('printf ... >&3'),'本条命令 fd 1 复制 3 的去向，内容进入文件。'),(code('exec 3>&-'),'关闭当前 Shell 的这份引用。'),(code('cat session.log'),'通过仍存在的路径重新打开读取。')]),
 '本课实际路径是 "$lab/session.log"，图省去目录前缀。fd 编号只在进程的描述符表里有意义，不是全系统唯一文件身份。关闭打开引用与删除目录里的文件名是不同操作。',
 '关闭 3 会自动删除 session.log 吗？','不会。路径与数据的生命周期不能仅由一个描述符编号决定。')]

G['2-1']=[fig('构建程序与运行程序分成两个阶段','对照流程图 · 左列生成文件，右列执行文件',lanes([
 ('构建阶段',flow([(code('hello.c'),'人编写的 C 文本。'),(code('gcc ... -o hello'),'编译、汇编、链接等步骤。'),(code('hello'),'生成可执行 ELF 文件。')],True)),
 ('运行阶段',flow([(code('./hello'),'Shell 请求执行当前目录的产物。'),('内核与加载环境','建立运行环境；动态程序还要找到解释器与库。'),('main 与输出','程序逻辑执行，结束后交回退出状态。')],True))]),
 'gcc 成功时可能只生成文件而不打印文字，不代表程序已经运行。./hello 才是另一次执行请求。编译器警告、链接错误、运行输出和退出状态处在不同阶段，应分别读。',
 '修改 hello.c 后只执行旧 ./hello，能保证看到改动吗？','不能。要重新构建并确认运行的是更新的产物。')]

G['2-2']=[fig('四步生成 hello','编译流水线 · 箭头表示输入经哪一步成为下一种文件',flow([
 (code('hello.c'),'源码；gcc -E 预处理。'),(code('hello.i'),'展开后的 C；gcc -S 编译为汇编。'),(code('hello.s'),'汇编文本；gcc -c 汇编为对象。'),(code('hello.o'),'目标文件；gcc hello.o -o hello 链接。'),(code('hello'),'可执行文件；./hello 才运行。')]),
 '后缀帮助 GCC 判断输入处在哪个阶段。-E、-S、-c 让处理停在不同位置；-o 指定输出文件名。hello.o 虽含机器码，仍通常缺少最终链接与装载所需的完整安排，不能把“出现机器码”当成“已经可执行”。',
 'gcc -S 后得到 hello.s，能直接用 ./hello.s 运行吗？','不能。它是汇编文本，还需汇编与链接。')]

G['2-3']=[fig('静态归档参与链接，共享库参与运行加载','对照结构图 · 两列跟踪 add 函数代码的去向',lanes([
 ('本课静态归档路线',flow([(code('mathdemo.o → libmathdemo.a'),'ar rcs 把目标文件放进归档。'),(code('main.c + libmathdemo.a'),'链接器按需要抽取相关目标代码。'),(code('app_archive'),'包含本课 add 实现，但仍可能依赖动态 libc。')],True)),
 ('本课共享库路线',flow([(code('mathdemo.c → libmathdemo.so'),'使用 -fPIC -shared 生成共享对象。'),(code('main.c → app_shared'),'链接记录共享库依赖及相应信息。'),('运行时加载器','定位 libmathdemo.so 等依赖，再解析与执行。')],True))]),
 '“使用一个 .a”不等于“整个程序完全静态链接”。本课 app_archive 仍可动态依赖系统 libc。app_shared 的 $ORIGIN 是运行时加载规则中的程序所在目录，Bash 命令中用单引号保护它；不是让 Shell 提前展开成自己的变量。',
 '把 libmathdemo.so 删除后，app_shared 一定仍然能启动吗？','不能这样假定。加载器需要找到满足记录依赖的共享库。')]

G['2-4']=[
fig('Makefile 是依赖图的文字表达','依赖树 · 从 app 向下读“构建它需要什么”',tree(branch('app','链接动作需要 main.o 与 mathdemo.o。',[
 branch('main.o','按 Makefile 配方编译 main.c。',[branch('main.c','本翻译单元的源码。'),branch('mathdemo.h','头文件接口声明。')]),
 branch('mathdemo.o','按 Makefile 配方编译 mathdemo.c。',[branch('mathdemo.c','add 的实现。'),branch('mathdemo.h','同一头文件在图里重复出现，表示两条依赖。')])
 ])),
 '依赖树在这里把同一个 mathdemo.h 画了两次，实际是同一个文件，所以本质是可以共享节点的依赖图。Make 根据声明与文件时间判断哪些目标需要更新，不是每次都把所有命令机械重跑。',
 'main.o 的规则没写头文件依赖，make 会自动完整理解所有 #include 吗？','本例不会。依赖需要明确声明，或由专门的自动依赖生成机制补充。'),
fig('不同改动触发不同重建范围','影响对照图 · 每条路线从改动读到结果',lanes([
 ('touch mathdemo.c',flow([(code('mathdemo.c 更新'),'main.c 和头文件未变。'),(code('mathdemo.o 重编译'),'相关对象比源文件旧。'),(code('app 重新链接'),'main.o 可复用。')],True)),
 ('touch mathdemo.h',flow([(code('mathdemo.h 更新'),'两个对象都声明依赖它。'),('两个 .o 重编译','main.o 与 mathdemo.o 均受影响。'),(code('app 重新链接'),'使用更新后的对象。')],True))]),
 '这里用 touch 改变时间而不改正文，帮助看清依赖触发。没有输入变化时，再次 make 可以报告无需操作；这不是忽略了你的项目。',
 '只看 app 最终输出仍为 5，就能知道本次重编译了哪些文件吗？','不能。要看 make 的实际命令与依赖关系，输出相同不代表构建过程相同。')]

G['2-5']=[fig('ELF 的 section 与 segment 看同一个文件的两种视角','文件结构对照 · 行位置为概念分组，不是实际文件偏移',lanes([
 ('readelf -S：section 视角',bands([('代码',code('.text'),'通常保存机器指令。'),('只读数据',code('.rodata'),'例如只读常量。'),('其他节','符号、重定位、调试等','并非每个节都需要运行时装入。')])),
 ('readelf -l：program header 视角',bands([('LOAD','可装入的范围','描述内存地址、权限、文件大小与内存大小。'),('INTERP','动态解释器路径','动态 ELF 可能用它指定加载器。'),('其他项','运行相关描述','不是每个项都是一个普通源代码段。')]))]),
 'section 主要帮助理解链接与文件内容组织，program header 面向装载视角。它们不是一节严格对应一个 segment。readelf -h 的 Class 和 Machine 再回答位宽类别与架构，不能仅凭文件名 hello 判断可在哪台机器执行。',
 '调试信息节存在，就一定全部占用程序运行时的驻留内存吗？','不能这样推断。要看装载安排与实际运行统计，文件大小和 RSS 不等价。')]

G['2-6']=[fig('工具在哪运行，与它生成什么架构分开看','跨环境流程图 · 箭头表示构建产物被交给目标环境',flow([
 ('宿主 Ubuntu','本例以 x86-64 PC 为例，运行编译工具。'),(code('aarch64-linux-gnu-gcc'),'工具自身在宿主执行，生成 AArch64 代码。'),(code('hello-arm64'),'目标 ELF，file/readelf 用来检查它。'),('AArch64 执行环境','还需要匹配的内核接口、加载器和运行库。')]),
 'gcc -dumpmachine 和交叉 GCC -dumpmachine 显示各自的目标配置，不是测量编译器文件在哪个 CPU 上运行。aarch64 是目标架构；工具链前缀还编码 ABI 与系统约定。目标架构匹配仍不是所有运行依赖都已满足。',
 '编译器叫 aarch64-linux-gnu-gcc，就意味着要把它装到树莓派上才能使用吗？','不是。本课它作为交叉编译器在宿主运行，输出才给 AArch64 环境。')]

G['2-7']=[fig('用户态模拟与整机模拟的边界','对照结构图 · 逐层查看谁提供内核',lanes([
 ('本课 qemu-aarch64 用户态模拟',bands([('目标程序',code('hello-arm64'),'AArch64 用户程序及其目标动态库。'),('模拟层',code('qemu-aarch64 -L ...'),'执行目标指令并转换相关系统调用。'),('内核','宿主 Linux 内核','本课没有启动另一份目标 Linux Image。')])),
 ('阶段 4 qemu-system-aarch64',bands([('用户空间','目标根文件系统与应用','启动后有目标系统自己的用户空间。'),('目标内核','你提供的 Linux Image','驱动面向模拟机器与设备。'),('机器模型','CPU 与设备模拟','QEMU 提供整机执行环境。')]))]),
 '-L /usr/aarch64-linux-gnu 给用户态模拟设置目标 ELF 解释器等路径的前缀，帮助找到匹配的目标加载器和库。它不等于启动了一块有 SD、网卡、GPIO 的树莓派。能打印 hello 只证明这一条用户程序执行路径。',
 'qemu-aarch64 能运行 hello-arm64，能证明 Image 能在树莓派启动吗？','不能。整机启动与真实硬件验证需要后面的对应课程。')]

G['2-8']=[
fig('三个源文件如何分工','源码关系图 · 箭头表示声明被使用或实现',lanes([
 ('接口声明',node(code('stats.h'),'声明 average_samples 的参数与返回类型，并有头文件保护。',key=True)),
 ('两个翻译单元',tree(branch('共同包含 stats.h','预处理时各自读取声明。',[
 branch('main.c','准备数组、调用函数、格式化输出与决定进程退出码。'),branch('stats.c','定义函数，检查参数，计算平均值并通过指针写回。')])))]),
 '头文件声明让编译器知道调用接口，stats.c 的函数定义提供代码，链接器把跨文件引用接起来。把声明放进头文件，不等于已经有一份可执行的函数体。',
 '只有 stats.h 的声明，没有 stats.c 的定义，链接一定成功吗？','不一定。缺少被调用函数的实现通常会在链接时出现未定义引用。'),
fig('输入指针与输出指针指向调用者的对象','对象关系图 · 箭头表示本次调用的指向',grid(['main 中的对象','传给函数的内容','函数中的使用'],[
 (code('samples = {20,22,24}'),code('values → samples[0]')+'，另传 count=3',code('values[i]')+' 读取元素；指针自身不携带数组总长度。'),
 (code('average = 0.0'),code('result = &average'),code('*result = total / count')+' 将 22.0 写回 main 的对象。'),
 (code('message[64]'),'main 里独立的输出缓冲区',code('snprintf')+' 限制写入字节数，检查返回长度是否装得下。')]),
 '这里的对象在 main 执行期间有效，图没有声称编译器必须把每个对象放到固定栈地址。sizeof(samples)/sizeof(samples[0]) 在数组本身可见的 main 中得到 3；函数里的 values 已是指针，不能照搬同样公式求原数组长度。',
 'result 指向 average，会把 average 的值复制到函数里才修改吗？','不是。result 接收地址，*result 写入这个地址所指的调用者对象。'),
fig('正常样本与 empty 参数走不同分支','分支对照图 · 两列从输入读到退出状态',lanes([
 ('正常执行 ./sampler',flow([('count=3','20+22+24=66。'),('计算平均值','通过输出参数得到 22.0。'),('输出后 return 0','本课输出 count=3 average=22.0。')],True)),
 ('执行 ./sampler empty',flow([('count 被设为 0','数组仍存在，但本次声明没有有效输入。'),('函数返回 -1','拒绝零长度，避免继续求平均。'),('main 报错并 return 2','stderr 文字与进程退出码分别观察。')],True))]),
 'average_samples 的返回值是函数成功标志，main 的 return 2 才会变成本例进程退出状态。平均值本身通过指针传出，所以合法数值 0.0 不必被拿来假装错误标志。',
 '函数返回 -1 与 Shell 读到 status=2 是否矛盾？','不矛盾。main 收到函数失败后自行选择了进程退出码 2。')]

def render(cid,figures):
    section=f'<section class="lesson-diagrams" aria-labelledby="diagram-heading-{cid}"><h2 id="diagram-heading-{cid}">用图理解本课</h2><p class="diagram-intro">先对照刚学过的命令，再沿图中的结构或箭头读。图是概念示意，不表示实测地址、大小或运行结果。</p>'
    for i,f in enumerate(figures,1):
        fid=f'diagram-{cid}-{i}';label=cid.replace('-','.')
        section+=f'<figure class="linux-diagram" aria-labelledby="{fid}"><figcaption id="{fid}"><span class="diagram-type">{f["kind"]}</span><strong>图 {label}-{i} · {f["title"]}</strong></figcaption><div class="diagram-body">{f["body"]}</div><div class="diagram-reading"><strong>对照命令读图</strong><p>{f["reading"]}</p></div><details class="diagram-question"><summary>{f["question"]}</summary><p>{f["answer"]}</p></details></figure>'
    return section+'</section>'

def update_pages(diagrams):
    count=0
    for cid,figures in diagrams.items():
        stage=cid.split('-')[0]
        for kind in ('lessons','codes'):
            path=ROOT/kind/f'stage-{stage}'/f'{cid}.html'
            soup=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
            for old in soup.select('main > .lesson-diagrams'):old.decompose()
            if not soup.select('link[href="../../assets/diagrams.css"]'):
                link=soup.new_tag('link',rel='stylesheet',href='../../assets/diagrams.css');soup.head.append(link)
            anchor=soup.select_one('main > .system-principles') or soup.select_one('main > .next')
            content=BeautifulSoup(render(cid,figures),'html.parser')
            if anchor is not None:anchor.insert_before(content)
            else:soup.select_one('main').append(content)
            with path.open('w',encoding='utf-8',newline='\n') as f:f.write(str(soup))
            count+=1
    print(f'Updated {count} pages; {len(diagrams)} lessons; {sum(map(len,diagrams.values()))} unique diagrams.')

def main():
    update_pages(G)

if __name__=='__main__':main()
